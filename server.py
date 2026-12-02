import socket
import json
import threading
import time
from concurrent.futures import ProcessPoolExecutor
import courseMaking
import ClassesFile

# CONCURRENCY: threading. Shared counter, protected by a lock
# Many client threads can finish a plan at the same moment, so only one thread at a time is allowed to update the counter
plans_made = 0
plans_lock = threading.Lock()

process_pool = None   # created in start_server()

# This is the data the server holds.
# You can move your course list from data.py into here!
UNIVERSITY_CATALOG = {
    "CSCI 1061": [
        {
            "slot1": ["Tuesday", "15:40", "17:00"],
            "slot2": ["Thursday", "15:40", "17:00"],
            "labs": [
                ["Tuesday", "17:10", "20:00"], ["Friday", "14:10", "17:00"],
                ["Thursday", "17:10", "20:00"], ["Tuesday", "08:10", "11:00"],
                ["Friday", "08:10", "11:00"], ["Wednesday", "11:10", "14:00"]
            ],
            "tutorials": None
        },
        {
            "slot1": ["Thursday", "14:10", "15:30"],
            "slot2": ["Monday", "14:10", "15:30"],
            "labs": [
                ["Tuesday", "17:10", "20:00"], ["Friday", "14:10", "17:00"],
                ["Thursday", "17:10", "20:00"], ["Tuesday", "08:10", "11:00"],
                ["Friday", "08:10", "11:00"], ["Wednesday", "11:10", "14:00"]
            ],
            "tutorials": None
        },
        {
            "slot1": ["Monday", "08:10", "09:30"],
            "slot2": ["Wednesday", "17:10", "18:30"],
            "labs": [
                ["Tuesday", "17:10", "20:00"], ["Friday", "14:10", "17:00"],
                ["Thursday", "17:10", "20:00"], ["Tuesday", "08:10", "11:00"],
                ["Friday", "08:10", "11:00"], ["Wednesday", "11:10", "14:00"]
            ],
            "tutorials": None
        }
    ],

    "CSCI 1050": [
        {
            "slot1": ["Thursday", "12:40", "14:00"],
            "slot2": ["Wednesday", "12:40", "14:00"],
            "labs": [
                ["Thursday", "08:10", "11:00"], ["Tuesday", "14:10", "17:00"],
                ["Tuesday", "11:10", "14:00"], ["Tuesday", "17:10", "20:00"],
                ["Wednesday", "08:10", "11:00"], ["Monday", "11:10", "14:00"]
            ],
            "tutorials": None
        },
        {
            "slot1": ["Thursday", "12:40", "14:00"],
            "slot2": ["Wednesday", "12:40", "14:00"],
            "labs": [
                ["Thursday", "08:10", "11:00"], ["Tuesday", "14:10", "17:00"],
                ["Tuesday", "11:10", "14:00"], ["Tuesday", "17:10", "20:00"],
                ["Wednesday", "08:10", "11:00"], ["Monday", "11:10", "14:00"]
            ],
            "tutorials": None
        },
        {
            "slot1": ["Tuesday", "09:40", "11:00"],
            "slot2": ["Monday", "15:40", "17:00"],
            "labs": [
                ["Thursday", "08:10", "11:00"], ["Tuesday", "14:10", "17:00"],
                ["Tuesday", "11:10", "14:00"], ["Tuesday", "17:10", "20:00"],
                ["Wednesday", "08:10", "11:00"], ["Monday", "11:10", "14:00"]
            ],
            "tutorials": None
        }
    ],

    "CALC 102": [
        {
            "slot1": ["Wednesday", "08:10", "09:30"],
            "slot2": ["Monday", "12:10", "13:30"],
            "labs": None,
            "tutorials": [
                ["Thursday", "08:10", "09:30"], ["Tuesday", "08:10", "09:30"],
                ["Wednesday", "08:10", "09:30"], ["Monday", "09:40", "11:00"]
            ]
        },
        {
            "slot1": ["Monday", "12:10", "13:30"],
            "slot2": ["Friday", "17:10", "18:30"],
            "labs": None,
            "tutorials": [
                ["Thursday", "08:10", "09:30"], ["Tuesday", "08:10", "09:30"],
                ["Wednesday", "08:10", "09:30"], ["Monday", "09:40", "11:00"]
            ]
        }
    ],

    "PHY 101": [
        {
            "slot1": ["Wednesday", "12:40", "14:00"],
            "slot2": ["Thursday", "12:40", "14:00"],
            "labs": [
                ["Tuesday", "08:10", "09:30"], ["Friday", "17:10", "20:00"]
            ],
            "tutorials": [
                ["Monday", "08:10", "10:30"], ["Friday", "17:10", "20:00"]
            ]
        },
        {
            "slot1": ["Thursday", "12:40", "14:00"],
            "slot2": ["Wednesday", "12:40", "14:00"],
            "labs": [
                ["Tuesday", "08:10", "09:30"], ["Friday", "17:10", "20:00"]
            ],
            "tutorials": [
                ["Monday", "08:10", "10:30"], ["Friday", "17:10", "20:00"]
            ]
        }
    ]
}

# Generates a personalized schedule for a student
def handle_schedule(request):
    preferences = ClassesFile.SchedulePreferences(request["min_break"], request["days_off"], request["priority"])
    courses = []
    for course_name in UNIVERSITY_CATALOG:
        for option in UNIVERSITY_CATALOG[course_name]:
            s1 = option["slot1"]
            s2 = option["slot2"]
            slot1 = ClassesFile.Section(s1[0], s1[1], s1[2], "lecture" )
            slot2 = ClassesFile.Section(s2[0], s2[1], s2[2], "lecture" )
            labs = []
            tutorials = []
            if option["labs"]:
                for lab in option["labs"]:
                    labs.append(ClassesFile.Section(lab[0], lab[1], lab[2], "lab"))
            if option["tutorials"]:
                for tutorial in option["tutorials"]:
                    tutorials.append(ClassesFile.Section(tutorial[0], tutorial[1], tutorial[2], "tutorial"))
            course = ClassesFile.Course(course_name, slot1, slot2, labs, tutorials)
            courses.append(course)
    calendar = request["calendar"]
    return courseMaking.generate_preferred_schedule(calendar, courses, preferences)




def handle_client(conn, addr):
    print(f"[SERVER] Connected by {addr}")

    try:
        # 1. Receive the request from the client
        request = conn.recv(1024).decode('utf-8')
        print(f"[SERVER] Received request: {request}")

        # 2. If the client asks for courses, send the data
        if request == "GET_COURSES":
            data_to_send = json.dumps(UNIVERSITY_CATALOG)
            conn.send(data_to_send.encode('utf-8'))
            print("[SERVER] Sent course catalog to client.")

        # 3. Generate a personalized schedule
        elif request == "GENERATE_SCHEDULE":
            conn.sendall(b"READY")
            request_data = b""
            while True:
                received = conn.recv(4096)
                if not received:
                    break
                request_data += received
            student_data = json.loads(request_data.decode("utf-8"))
            calendar = handle_schedule(student_data)
            response = json.dumps(calendar)
            conn.sendall(response.encode("utf-8"))
            print("[SERVER] Sent personalized schedule.")

            # SOCKETS Server side: read the request, send the plan back
        elif request.startswith("STUDY_PLAN"):
            body = request[len("STUDY_PLAN"):].encode()
            while chunk := conn.recv(4096):
                body += chunk
            data = json.loads(body)

            # time Start the stopwatch
            start = time.perf_counter()

            # CONCURRENCY: ProcessPoolExecutor
            # The planning work runs in a separate process, so it doesn't slow down the threads that are serving other students
            future = process_pool.submit(ClassesFile.CalendarView.plan_study,
                                         data["slots"], data["courses"], data["hours"])
            plan = future.result()

            # CONCURRENCY: threading.Lock, safely update the shared counter
            global plans_made
            with plans_lock:
                plans_made += 1
                count = plans_made

            conn.sendall(json.dumps(plan).encode())
            print(f"[SERVER] Study plan #{count} made in {time.perf_counter() - start:.3f}s")

    except Exception as e:
        print(f"[SERVER] Error: {e}")

    finally:
        conn.close()


def start_server():
    global process_pool
    process_pool = ProcessPoolExecutor()   # CONCURRENCY worker processes for planning
    # Create a TCP/IP socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Bind the socket to localhost and port 65432
    server_socket.bind(('localhost', 65432))
    server_socket.listen()
    print("[SERVER] University Catalog Server is listening on port 65432...")

    while True:
        # Wait for a connection
        conn, addr = server_socket.accept()

        # CONCURRENCY REQUIREMENT: Handle each client in a new thread!
        # This allows the server to handle multiple students at the same time.
        client_thread = threading.Thread(target=handle_client, args=(conn, addr))
        client_thread.start()


if __name__ == "__main__":
    start_server()
