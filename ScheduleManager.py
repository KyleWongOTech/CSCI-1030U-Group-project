import json
import socket
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def _minutes(value):
    hour, minute = map(int, value.strip().split(":"))
    return hour * 60 + minute
def merge_sort_sections(sections):
   #merge sort by weekday, then start time: O(n log n).
    day_order = {
        "Monday": 0, "Tuesday": 1, "Wednesday": 2,
        "Thursday": 3, "Friday": 4, "Saturday": 5, "Sunday": 6
    }
    def key(section):
        day = section["day"].strip().title()
        return (day_order.get(day, 99), _minutes(section["start"]))
    def merge(left, right):
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            if key(left[i]) <= key(right[j]):
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        result.extend(left[i:])
        result.extend(right[j:])
        return result
    def divide(items):
        if len(items) <= 1:
            return items
        middle = len(items) // 2
        return merge(divide(items[:middle]), divide(items[middle:]))
    return divide(list(sections))
def find_schedule_conflicts(sections):
    #Return overlapping pairs from sorted course-section records.
    ordered = merge_sort_sections(sections)
    conflicts = []
    for index, first in enumerate(ordered):
        first_start = _minutes(first["start"])
        first_end = _minutes(first["end"])
        for second in ordered[index + 1:]:
            if second["day"].strip().title() != first["day"].strip().title():
                # Sorted by weekday, so no later day can overlap.
                break
            second_start = _minutes(second["start"])
            if second_start >= first_end:
                break
            second_end = _minutes(second["end"])
            if first_start < second_end and second_start < first_end:
                conflicts.append((first, second))
    return conflicts
def calendar_to_sections(calendar):
    if not calendar or len(calendar) < 2:
        return []
    days = [cell.strip() for cell in calendar[0][1:]]
    row_times = []
    for row in calendar[1:]:
        try:
            row_times.append(_minutes(row[0]))
        except (ValueError, IndexError):
            row_times.append(None)
    sections = []
    for col, day in enumerate(days, start=1):
        row = 1
        while row < len(calendar):
            value = calendar[row][col].strip()
            if not value or value.lower().endswith(" - study"):
                row += 1
                continue
            course = value
            start_index = row
            while row + 1 < len(calendar):
                next_value = calendar[row + 1][col].strip()
                if next_value != course:
                    break
                row += 1
            start_minutes = row_times[start_index - 1]
            end_row_index = row  # index in row_times for the next row
            if end_row_index < len(row_times) and row_times[end_row_index] is not None:
                end_minutes = row_times[end_row_index]
            elif row_times[row - 1] is not None:
                end_minutes = row_times[row - 1] + 10
            else:
                row += 1
                continue
            if start_minutes is not None and end_minutes > start_minutes:
                sections.append({
                    "day": day,
                    "start": f"{start_minutes // 60:02d}:{start_minutes % 60:02d}",
                    "end": f"{end_minutes // 60:02d}:{end_minutes % 60:02d}",
                    "course": course
                })
            row += 1
    return sections
class LocalScheduleServer:
    #local TCP server that checks a calendar sent by the GUI client.
    def __init__(self, host="127.0.0.1", port=65433):
        self.host = host
        self.port = port
        self._thread = None
        self._stop_event = threading.Event()
        self._ready = threading.Event()
        self.start_error = None
    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._ready.clear()
        self.start_error = None
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()
        if not self._ready.wait(timeout=2):
            raise RuntimeError("The local schedule socket server did not start.")
        if self.start_error:
            raise RuntimeError(f"Could not start local socket server: {self.start_error}")
    def _serve(self):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
                server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                server.bind((self.host, self.port))
                server.listen()
                server.settimeout(0.25)
                self._ready.set()
                while not self._stop_event.is_set():
                    try:
                        connection, _address = server.accept()
                    except socket.timeout:
                        continue
                    except OSError:
                        break
                    with connection:
                        try:
                            chunks = []
                            while True:
                                chunk = connection.recv(4096)
                                if not chunk:
                                    break
                                chunks.append(chunk)
                            request = json.loads(b"".join(chunks).decode("utf-8"))
                            if request.get("action") != "CHECK_CALENDAR":
                                response = {"success": False, "error": "Unknown action"}
                            else:
                                conflicts = find_schedule_conflicts(
                                    request.get("sections", [])
                                )
                                response = {
                                    "success": True,
                                    "conflict_count": len(conflicts),
                                    "conflicts": [
                                        [first, second] for first, second in conflicts
                                    ]
                                }
                        except (ValueError, TypeError, KeyError) as error:
                            response = {"success": False, "error": str(error)}
                        connection.sendall(json.dumps(response).encode("utf-8"))
        except OSError as error:
            self.start_error = error
            self._ready.set()
    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=1)
def check_calendar_through_socket(sections, host="127.0.0.1", port=65433):
    """Socket client: send the real calendar's class blocks to the local server."""
    request = {"action": "CHECK_CALENDAR", "sections": sections}
    with socket.create_connection((host, port), timeout=4) as client:
        client.sendall(json.dumps(request).encode("utf-8"))
        client.shutdown(socket.SHUT_WR)
        chunks = []
        while True:
            chunk = client.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
    return json.loads(b"".join(chunks).decode("utf-8"))
class ScheduleHistory:
    #Two LIFO stacks for schedule Undo and Redo.
    @staticmethod
    def copy(calendar):
        return [row[:] for row in calendar]
    def __init__(self):
        self.undo_stack = []
        self.redo_stack = []
    def record_change(self, calendar):
        self.undo_stack.append(self.copy(calendar))
        self.redo_stack.clear()
    def undo(self, current_calendar):
        if not self.undo_stack:
            return None
        self.redo_stack.append(self.copy(current_calendar))
        return self.undo_stack.pop()
    def redo(self, current_calendar):
        if not self.redo_stack:
            return None
        self.undo_stack.append(self.copy(current_calendar))
        return self.redo_stack.pop()
class ScheduleManager:
    #Per-student manager for the calendar currently open in the GUI.
    _json_lock = threading.Lock()
    def __init__(self, student_id, filename="saved_schedules.json"):
        self.student_id = str(student_id or "guest")
        self.filename = Path(filename)
        self.history = ScheduleHistory()
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.socket_server = LocalScheduleServer()
        self.socket_server.start()
    def save_schedule(self, calendar):
        with self._json_lock:
            saved = {}
            if self.filename.exists():
                try:
                    saved = json.loads(self.filename.read_text(encoding="utf-8"))
                except (json.JSONDecodeError, OSError):
                    saved = {}
            saved[self.student_id] = calendar
            self.filename.write_text(
                json.dumps(saved, indent=4), encoding="utf-8"
            )
        return True
    def load_schedule(self):
        with self._json_lock:
            if not self.filename.exists():
                return None
            saved = json.loads(self.filename.read_text(encoding="utf-8"))
            return saved.get(self.student_id)
    def save_schedule_async(self, calendar):
        snapshot = ScheduleHistory.copy(calendar)
        return self.executor.submit(self.save_schedule, snapshot)
    def load_schedule_async(self):
        return self.executor.submit(self.load_schedule)
    def check_calendar_async(self, calendar):
        sections = calendar_to_sections(calendar)
        return self.executor.submit(check_calendar_through_socket, sections)
    def close(self):
        self.socket_server.stop()
        self.executor.shutdown(wait=False)
