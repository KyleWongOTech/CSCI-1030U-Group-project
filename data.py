import ClassesFile
import socket
import json
import courseMaking
#initializes the course schedule

def fetch_courses_from_server():
    print("[CLIENT] Connecting to server...")
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect(('localhost', 65432))
        client_socket.send("GET_COURSES".encode('utf-8'))
        data = client_socket.recv(8192).decode('utf-8') # Increased buffer size just in case
        return json.loads(data)
    except ConnectionRefusedError:
        print("[CLIENT] Server is offline.")
        return None
    except Exception as e:
        print(f"[CLIENT] Error: {e}")
        return None
    finally:
        client_socket.close()

def build_courses_from_json(json_data):
    if not json_data:
        return None

    course_list = []

    try:
        for course_name, options in json_data.items():
            for option in options:
                # 1. Build the lectures
                s1 = option["slot1"]
                slot1 = ClassesFile.Section(s1[0], s1[1], s1[2], "lecture")

                s2 = option["slot2"]
                slot2 = ClassesFile.Section(s2[0], s2[1], s2[2], "lecture")

                # 2. Build the labs (if they exist)
                labs = None
                if option.get("labs"):
                    labs = [ClassesFile.Section(l[0], l[1], l[2], "lab") for l in option["labs"]]

                # 3. Build the tutorials (if they exist)
                tutorials = None
                if option.get("tutorials"):
                    tutorials = [ClassesFile.Section(t[0], t[1], t[2], "tutorial") for t in option["tutorials"]]

                # 4. Create the Course object
                new_course = ClassesFile.Course(course_name, slot1, slot2, labs, tutorials)
                course_list.append(new_course)

        print(f"[CLIENT] Successfully built {len(course_list)} courses from server data.")
        return course_list

    except Exception as e:
        print(f"[CLIENT] Error parsing server data: {e}")
        return None


calendar: list[list[str]] = [["  Time    ", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
                             ["  08:00    ","","","","","",""],
                             ["  08:10    ","","","","","",""],
                             ["  08:30    ","","","","","",""],
                             ["  08:40    ","","","","","",""],
                             ["  09:00    ","","","","","",""],
                             ["  09:10    ","","","","","",""],
                             ["  09:30    ","","","","","",""],
                             ["  09:40    ","","","","","",""],
                             ["  10:00    ","","","","","",""],
                             ["  10:10    ","","","","","",""],
                             ["  10:30    ","","","","","",""],
                             ["  10:40    ","","","","","",""],
                             ["  11:00    ","","","","","",""],
                             ["  11:10    ","","","","","",""],
                             ["  11:30    ","","","","","",""],
                             ["  11:40    ","","","","","",""],
                             ["  12:00    ","","","","","",""],
                             ["  12:10    ","","","","","",""],
                             ["  12:30    ","","","","","",""],
                             ["  12:40    ","","","","","",""],
                             ["  13:00    ","","","","","",""],
                             ["  13:10    ","","","","","",""],
                             ["  13:30    ","","","","","",""],
                             ["  13:40    ","","","","","",""],
                             ["  14:00    ","","","","","",""],
                             ["  14:10    ","","","","","",""],
                             ["  14:30    ","","","","","",""],
                             ["  14:40    ","","","","","",""],
                             ["  15:00    ","","","","","",""],
                             ["  15:10    ","","","","","",""],
                             ["  15:30    ","","","","","",""],
                             ["  15:40    ","","","","","",""],
                             ["  16:00    ","","","","","",""],
                             ["  16:10    ","","","","","",""],
                             ["  16:30    ","","","","","",""],
                             ["  16:40    ","","","","","",""],
                             ["  17:00    ","","","","","",""],
                             ["  17:10    ","","","","","",""],
                             ["  17:30    ","","","","","",""],
                             ["  17:40    ","","","","","",""],
                             ["  18:00    ","","","","","",""],
                             ["  18:10    ","","","","","",""],
                             ["  18:30    ","","","","","",""],
                             ["  18:40    ","","","","","",""],
                             ["  19:00    ","","","","","",""],
                             ["  19:10    ","","","","","",""],
                             ["  19:30    ","","","","","",""],
                             ["  19:40    ","","","","","",""],
                             ["  20:00    ","","","","","",""],]


# which hours each preference choice covers
PERIOD_HOURS = {
    "Morning": "08:00 - 12:00",
    "Afternoon": "12:00 - 16:00",
    "Evening": "16:00 - 20:00",
    "Any": "no preference",
}

user_pref:list[str] = ["monday: Any(08:00 - 20:00)","tuesday: Any(08:00 - 20:00)",
                       "wednesday: Any(08:00 - 20:00)","thursday: Any(08:00 - 20:00)",
                       "friday: Any(08:00 - 20:00)","saturday: Any(08:00 - 20:00)"]


# ==========================================
# CSCI 1061
# ==========================================
CSCI1061UA = ClassesFile.Section("Tuesday", "15:40", "17:00", "lecture")
CSCI1061UB = ClassesFile.Section("Thursday", "15:40", "17:00", "lecture")
CSCI1061UC = ClassesFile.Section("Thursday", "14:10", "15:30", "lecture")
CSCI1061UD = ClassesFile.Section("Monday", "14:10", "15:30", "lecture")
CSCI1061UE = ClassesFile.Section("Monday", "08:10", "09:30", "lecture")
CSCI1061UF = ClassesFile.Section("Wednesday", "17:10", "18:30", "lecture")

CSCI1061ULABA = ClassesFile.Section("Tuesday", "17:10", "20:00", "lab")
CSCI1061ULABB = ClassesFile.Section("Friday", "14:10", "17:00", "lab")
CSCI1061ULABC = ClassesFile.Section("Thursday", "17:10", "20:00", "lab")
CSCI1061ULABD = ClassesFile.Section("Tuesday", "08:10", "11:00", "lab")
CSCI1061ULABE = ClassesFile.Section("Friday", "08:10", "11:00", "lab")
CSCI1061ULABF = ClassesFile.Section("Wednesday", "11:10", "14:00", "lab")


# ==========================================
# CSCI 1050 (Architecture)
# ==========================================
CSCI1050UA = ClassesFile.Section("Thursday", "12:40", "14:00", "lecture")
CSCI1050UB = ClassesFile.Section("Wednesday", "12:40", "14:00", "lecture")
CSCI1050UC = ClassesFile.Section("Thursday", "12:40", "14:00", "lecture")
CSCI1050UD = ClassesFile.Section("Wednesday", "12:40", "14:00", "lecture")
CSCI1050UE = ClassesFile.Section("Tuesday", "09:40", "11:00", "lecture")
CSCI1050UF = ClassesFile.Section("Monday", "15:40", "17:00", "lecture")

CSCI1050ULABA = ClassesFile.Section("Thursday", "08:10", "11:00", "lab")
CSCI1050ULABB = ClassesFile.Section("Tuesday", "14:10", "17:00", "lab")
CSCI1050ULABC = ClassesFile.Section("Tuesday", "11:10", "14:00", "lab")
CSCI1050ULABD = ClassesFile.Section("Tuesday", "17:10", "20:00", "lab")
CSCI1050ULABE = ClassesFile.Section("Wednesday", "08:10", "11:00", "lab")
# NEW: Added a Monday lab to give it more flexibility alongside CALC and PHY
CSCI1050ULABF = ClassesFile.Section("Monday", "11:10", "14:00", "lab")


# ==========================================
# MATH 1020 (Calculus II)
# ==========================================
MATH1020UA = ClassesFile.Section("Wednesday", "08:10", "09:30", "lecture")
MATH1020UB = ClassesFile.Section("Monday", "12:10", "13:30", "lecture")
MATH1020UC = ClassesFile.Section("Friday", "17:10", "18:30", "lecture")

MATH1020UTUTA = ClassesFile.Section("Thursday", "08:10", "09:30", "tutorial")
MATH1020UTUTB = ClassesFile.Section("Tuesday", "08:10", "09:30", "tutorial")
MATH1020UTUTC = ClassesFile.Section("Wednesday", "08:10", "09:30", "tutorial")
# NEW: Added a Monday tutorial so CALC can fit without colliding with PHY's Tuesday tutorial
MATH1020UTUTD = ClassesFile.Section("Monday", "09:40", "11:00", "tutorial")


# ==========================================
# PHY 1020 (Physics II)
# ==========================================
PHY1020UA = ClassesFile.Section("Wednesday", "12:40", "14:00", "lecture")
PHY1020UB = ClassesFile.Section("Thursday", "12:40", "14:00", "lecture")

PHYLAB1 = ClassesFile.Section("Tuesday", "08:10", "09:30", "Lab")
# FIXED: Changed 20:10 to 20:00 so it fits inside the calendar grid!
PHYLAB2 = ClassesFile.Section("Friday", "17:10", "20:00", "Lab")

PHYTUT1 = ClassesFile.Section("Monday", "08:10", "10:30", "Tutorial")
PHYTUT2 = ClassesFile.Section("Friday", "17:10", "20:00", "Tutorial")


# ==========================================
# COURSE DEFINITIONS
# Format: [ {Name of class}, {First class}, {Second class}, {Labs}, {Tutorials} ]
# ==========================================

# --- CSCI 1061 Options ---
CSCI1061_OPTION_A = ClassesFile.Course(
    "CSCI 1061",
    CSCI1061UA, CSCI1061UB,
    [CSCI1061ULABA, CSCI1061ULABB, CSCI1061ULABC, CSCI1061ULABD, CSCI1061ULABE, CSCI1061ULABF],
    None
)

CSCI1061_OPTION_B = ClassesFile.Course(
    "CSCI 1061",
    CSCI1061UC, CSCI1061UD,
    [CSCI1061ULABA, CSCI1061ULABB, CSCI1061ULABC, CSCI1061ULABD, CSCI1061ULABE, CSCI1061ULABF],
    None
)

CSCI1061_OPTION_C = ClassesFile.Course(
    "CSCI 1061",
    CSCI1061UE, CSCI1061UF,
    [CSCI1061ULABA, CSCI1061ULABB, CSCI1061ULABC, CSCI1061ULABD, CSCI1061ULABE, CSCI1061ULABF],
    None
)


# --- CSCI 1050 Options ---
CSCI1050_OPTION_A = ClassesFile.Course(
    "CSCI 1050",
    CSCI1050UA, CSCI1050UB,
    [CSCI1050ULABA, CSCI1050ULABB, CSCI1050ULABC, CSCI1050ULABD, CSCI1050ULABE, CSCI1050ULABF],
    None
)

CSCI1050_OPTION_B = ClassesFile.Course(
    "CSCI 1050",
    CSCI1050UC, CSCI1050UD,
    [CSCI1050ULABA, CSCI1050ULABB, CSCI1050ULABC, CSCI1050ULABD, CSCI1050ULABE, CSCI1050ULABF],
    None
)

CSCI1050_OPTION_C = ClassesFile.Course(
    "CSCI 1050",
    CSCI1050UE, CSCI1050UF,
    [CSCI1050ULABA, CSCI1050ULABB, CSCI1050ULABC, CSCI1050ULABD, CSCI1050ULABE, CSCI1050ULABF],
    None
)


# --- CALC 102 Options ---
CALC_OPTION_A = ClassesFile.Course(
    "CALC 102",
    MATH1020UA, MATH1020UB,
    None,
    [MATH1020UTUTA, MATH1020UTUTB, MATH1020UTUTC, MATH1020UTUTD]
)

CALC_OPTION_B = ClassesFile.Course(
    "CALC 102",
    MATH1020UB, MATH1020UC,
    None,
    [MATH1020UTUTA, MATH1020UTUTB, MATH1020UTUTC, MATH1020UTUTD]
)


# --- PHY 101 Options ---
PHY_OPTION_A = ClassesFile.Course(
    "PHY 101",
    PHY1020UA, PHY1020UB,
    [PHYLAB1, PHYLAB2],
    [PHYTUT1, PHYTUT2]
)

PHY_OPTION_B = ClassesFile.Course(
    "PHY 101",
    PHY1020UB, PHY1020UA,
    [PHYLAB1, PHYLAB2],
    [PHYTUT1, PHYTUT2]
)

local_courses = [
    CSCI1061_OPTION_A, CSCI1061_OPTION_B, CSCI1061_OPTION_C,
    CSCI1050_OPTION_A, CSCI1050_OPTION_B, CSCI1050_OPTION_C,
    CALC_OPTION_A, CALC_OPTION_B,
    PHY_OPTION_A, PHY_OPTION_B
]

# --- 4. Decide which to use on Startup ---
server_json = fetch_courses_from_server()
server_courses = build_courses_from_json(server_json)

if server_courses:
    print("✅ Successfully loaded courses from the University Server!")
    ListOfCourses = server_courses
else:
    print("⚠️ Using local hardcoded courses.")
    ListOfCourses = local_courses

def request_schedule(preferences, calendar):
    # Requests a personalized schedule from the server.
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client_socket.connect(("localhost", 65432))
        client_socket.sendall(b"GENERATE_SCHEDULE")
        ready = client_socket.recv(1024)
        if ready != b"READY":
            return None
        request = preferences.to_dict()
        request["calendar"] = calendar
        message = json.dumps(request)
        client_socket.sendall(message.encode("utf-8"))
        client_socket.shutdown(socket.SHUT_WR)
        response = b""
        while True:
            received = client_socket.recv(4096)
            if not received:
                break
            response += received
        if not response:
            return None
        return json.loads(response.decode("utf-8"))
    except:
        print("[Client] server is offline or unreachable.")
        return courseMaking.generate_preferred_schedule(calendar,ListOfCourses,preferences)
    finally:
        client_socket.close()

   