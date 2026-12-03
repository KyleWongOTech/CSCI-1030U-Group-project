import json
import tkinter as tk
import asyncio
from concurrent.futures import ThreadPoolExecutor
from collections import deque
from tkinter import simpledialog

# CONCURRENCY A small pool of background threads for the client
CLIENT_POOL = ThreadPoolExecutor(max_workers=2)


def mins(t):            # "08:10" -> 490
    h, m = t.strip().split(":")
    return int(h) * 60 + int(m)


def clock(m):           # 490 -> "08:10"
    return f"{m // 60:02d}:{m % 60:02d}"

class Section:
    def __init__(self, day: str, time_start: str, time_end: str, type_class:str):
        self.day = day
        self.time_start = time_start
        self.time_end = time_end
        self.type_class = type_class

class Course:
    def __init__(self, name: str, slot1: Section, slot2: Section, lab: list[Section] | None, tutorial:list[Section] | None):
        self.name = name
        self.slot1 = slot1
        self.slot2 = slot2
        self.lab = lab
        self.tutorial = tutorial


class SchedulePreferences:
    def __init__(self, min_break=30, days_off=None, priority="balanced"):
        self.min_break = int(min_break)
        self.priority = priority
        self.days_off = days_off if days_off else []

    def to_dict(self):
        return {"min_break": self.min_break, "days_off": self.days_off, "priority": self.priority}

    def save_to_json(self, filename):
        with open(filename, "w") as f:
            json.dump(self.to_dict(), f, indent=4)

    def load_from_json(self, filename):
        with open(filename, "r") as f:
            data = json.load(f)
            self.min_break = data["min_break"]
            self.days_off = data["days_off"]
            self.priority = data["priority"]

class CalendarView:
    def __init__(self, user_calendar: list[list[str]]):
        self.calendar = [row[:] for row in user_calendar]   # own copy, so study cells don't leak into other schedules
        self.colours = {}
        self.cells = {}      # (row, col) -> the Label showing that cell
        self.status = None   # message line under the calendar

    def widest_cell(self, row_index: int = 0) -> int:
        if row_index == len(self.calendar): return 0
        widest_here = max((len(cell.strip()) for cell in self.calendar[row_index]), default=0)
        return max(widest_here, self.widest_cell(row_index + 1))

    def print_grid(self):
        column_width = self.widest_cell() + 2
        line = "-" * ((column_width + 1) * len(self.calendar[0]) - 1)
        print(line)
        for i in range(len(self.calendar)):
            print("|".join(cell.strip().center(column_width) for cell in self.calendar[i]))
            if i == 0: print(line)
        print(line)

    def colour_for(self, cell: str) -> str:
        palette = ["#afb4b6", "#ffcfdf", "#fefdca", "#c3f0ca", "#e0c3fc", "#ffd8a8"]
        if cell == "": return "white"
        course_name = cell.split(" - ")[0]
        if course_name not in self.colours:
            self.colours[course_name] = palette[len(self.colours) % len(palette)]
        return self.colours[course_name]

    def show_window(self, parent: tk.Tk):
        window = tk.Toplevel(parent)
        window.title("Your Schedule")
        small_font = ("Arial", 8)
        for r in range(len(self.calendar)):
            for c in range(len(self.calendar[r])):
                cell = self.calendar[r][c].strip()
                colour = "lightgrey" if (r == 0 or c == 0) else self.colour_for(cell)
                label = tk.Label(window, text=cell, bg=colour, font=small_font, width=18, relief="ridge", bd=1)
                label.grid(row=r, column=c, sticky="NSEW")
                self.cells[(r, c)] = label
        tk.Button(window, text="Close", command=window.destroy).grid(
            row=len(self.calendar), column=0, columnspan=len(self.calendar[0]), sticky="EW")
        tk.Button(window, text="Plan study time", command=lambda: self.ask_study_plan(window)).grid(
            row=len(self.calendar) + 1, column=0, columnspan=len(self.calendar[0]), sticky="EW")
        self.status = tk.Label(window, text="", font=small_font)
        self.status.grid(row=len(self.calendar) + 2, column=0, columnspan=len(self.calendar[0]), sticky="W")
        parent.wait_window(window)

    def set_cell(self, r, c, text):
        # Change one calendar cell and update its label on screen.
        self.calendar[r][c] = text
        self.cells[(r, c)].config(text=text, bg=self.colour_for(text))

    def clear_study(self):
        # Remove old study sessions so a new plan replaces them.
        for (r, c) in self.cells:
            if r > 0 and c > 0 and self.calendar[r][c].endswith(" - study"):
                self.set_cell(r, c, "")

    def add_study_to_calendar(self, sessions):
        # Write each study session into the empty cells it covers.
        days = [d.strip() for d in self.calendar[0]]
        for day, start, end, course in sessions:
            c = days.index(day)
            for r in range(1, len(self.calendar)):
                if mins(start) <= mins(self.calendar[r][0]) < mins(end) and not self.calendar[r][c].strip():
                    self.set_cell(r, c, f"{course} - study")

    def course_names(self):
        # List each course in the calendar once.
        names = []
        for row in self.calendar[1:]:
            for cell in row[1:]:
                name = cell.strip().split(" - ")[0]
                if name and name not in names:
                    names.append(name)
        return names

    def free_slots(self):
        # Find every empty block in the calendar as [day, start, end].
        slots = []
        for c in range(1, len(self.calendar[0])):   # each day column
            r = 1
            while r < len(self.calendar):
                if self.calendar[r][c].strip(): # busy, skip
                    r += 1
                    continue
                start = r
                while r < len(self.calendar) and not self.calendar[r][c].strip():
                    r += 1  # walk to the end of the free block
                end = min(r, len(self.calendar) - 1)
                slots.append([self.calendar[0][c].strip(),
                              self.calendar[start][0].strip(),
                              self.calendar[end][0].strip()])
        return slots

    @staticmethod
    def plan_study(slots, courses, hours):
        # Runs on the SERVER. Fills free time with study sessions.

        # DATA STRUCTURE Queue
        # Courses take turns (FIFO), so study is mixed across subjects
        turns = deque((course, hours) for course in courses)

        # ALGORITHM STRATEGY Greedy
        # Always use the BIGGEST free block first, so sessions are less spread out
        slots.sort(key=lambda s: mins(s[2]) - mins(s[1]), reverse=True)

        sessions = []
        for day, start, end in slots:
            t = mins(start)
            while turns and t + 60 <= mins(end):    # room for another 1-hour session
                course, left = turns.popleft()  # next course's turn
                sessions.append([day, clock(t), clock(t + 60), course])
                if left > 1:
                    turns.append((course, left - 1))    # needs more time, back of the line
                t += 60

        unplaced = [[course, left] for course, left in turns]  # anything that didn't fit
        return {"sessions": sessions, "unplaced": unplaced}

    async def fetch_study_plan(self, hours):
        # SOCKETS + CONCURRENCY: asyncio Client side
        # asyncio opens a normal TCP socket to the server, sends the request,
        # and waits for the reply without blocking (give up after 5 seconds)
        request = {"slots": self.free_slots(), "courses": self.course_names(), "hours": hours}
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection("localhost", 65432), timeout=5)
            writer.write(b"STUDY_PLAN" + json.dumps(request).encode())   # send the message
            await writer.drain()
            writer.write_eof()                                           # "I'm done sending"
            data = await asyncio.wait_for(reader.read(), timeout=5)      # read the whole reply
            writer.close()
            await writer.wait_closed()
            return json.loads(data)
        except (OSError, asyncio.TimeoutError, ValueError):
            return {"error": "Server is offline or not responding."}

    def ask_study_plan(self, parent):
        hours = simpledialog.askinteger("Study plan", "Study hours per course:", parent=parent)
        if not hours:
            return
        self.clear_study()                              # free up old study cells before planning again
        self.status.config(text="Planning study time...", fg="black")

        # CONCURRENCY: ThreadPoolExecutor
        # A background thread runs the asyncio request, so the window stays responsive.
        # submit() returns a "future", a ticket for a result that isn't ready yet.
        future = CLIENT_POOL.submit(asyncio.run, self.fetch_study_plan(hours))

        def check():    # the GUI checks the ticket
            if not parent.winfo_exists():   # window was closed while waiting
                return
            if not future.done():
                parent.after(100, check)
                return
            reply = future.result()
            if "error" in reply:
                self.status.config(text=reply["error"], fg="red")
                return
            self.add_study_to_calendar(reply["sessions"])   # show the plan in the calendar grid
            missing = ", ".join(f"{course} needs {left}h more" for course, left in reply["unplaced"])
            if missing:
                self.status.config(text=f"Not enough free time: {missing}", fg="red")
            else:
                self.status.config(text="Study time added to your calendar.", fg="green")
        check()

class PlacementStack:
    def __init__(self):
        self._items = []

    def push(self, course_name, class_type, day_col, start_row, end_row):
        self._items.append((course_name, class_type, day_col, start_row, end_row))

    def pop(self):
        return self._items.pop()

    def mark(self):
        return len(self._items)

    def rollback_to(self, checkpoint):
        while len(self._items) > checkpoint:
            self.pop()

    def __len__(self):
        return len(self._items)