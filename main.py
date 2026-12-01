import argparse
import tkinter as tk
from tkinter import font as tkFont
import csv
from tkinter import messagebox
import ClassesFile



def add_user_cal(user:str, Calendar:list[list[str]]):
    with open("User_Calendar.txt", "a") as f:
        f.write(f"{user}\n")
        for i in range(len(Calendar)):
            f.write(f"{Calendar[i]}\n")
        f.write("------------------\n\n")

def read_user_cal(user:str, cal:list[list[str]]) -> list[list[str]]|None:

    found:bool=False
    col: int = 0
    row: int = 0
    with open("User_Calendar.txt") as f:
        for line in f:
            if line.lower()==user.lower():
                found=True
            if found:
                for char in line:
                    if char==',':
                        row+=1
                    elif char!=" " or char!="'":
                        cal[col][row]= cal[col][row]+char
            col+=1
            if col==len(cal)-1:
                break
    if not found:
        return None
    return cal




def print_preferences(pref: list[str]):
    print("\nYour schedule with preferred times of day:")
    for i in range(len(pref)):
        print(f"{pref[i]}")



#Mirah Milestone #2: class that shows the calendar (terminal, csv file, and tkinter window)
class CalendarView:
    def __init__(self, user_calendar: list[list[str]]):
        self.calendar = user_calendar   # the 2D calendar to show
        self.colours = {}               # course name -> colour for the window

    #recursion: finds the longest cell starting at row_index and going down
    def widest_cell(self, row_index: int = 0) -> int:
        #base case- no rows left
        if row_index == len(self.calendar):
            return 0
        widest_here = 0
        for cell in self.calendar[row_index]:
            if len(cell.strip()) > widest_here:      # strip() takes spaces out
                widest_here = len(cell.strip())
        #recursive case- compare this row with the widest of the rest
        return max(widest_here, self.widest_cell(row_index + 1))

    def column_width(self) -> int:
        return self.widest_cell() + 2

    def print_grid(self):
        column_width = self.column_width()
        line = "-" * ((column_width + 1) * len(self.calendar[0]) - 1)

        print(line)
        for i in range(len(self.calendar)):
            print("|".join(cell.strip().center(column_width) for cell in self.calendar[i]))
            if i == 0:
                print(line)      # divider under the day names
        print(line)

    def courses_by_day(self) -> dict[str, list[str]]:
        courses = {}
        # column 0 is the time, so days start at column 1
        for col in range(1, len(self.calendar[0])):
            day = self.calendar[0][col].strip()
            courses[day] = []
            for row in self.calendar[1:]:
                name = row[col].strip()
                if name != "" and name not in courses[day]:
                    courses[day].append(name)
        return courses

    def print_summary(self):
        courses = self.courses_by_day()
        print("Courses per day:\n")
        for day in courses:
            if len(courses[day]) == 0:
                print(f"{day:<10}: Free")
            else:
                print(f"{day:<10}: " + ", ".join(courses[day]))

    #file i/o: writes the calendar to a csv file (opens in excel)
    def export_csv(self, filename: str):
        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            for row in self.calendar:
                writer.writerow([cell.strip() for cell in row])
        print(f"Calendar exported to {filename}")

    #gives every course its own colour in the window
    def colour_for(self, cell: str) -> str:
        palette = ["#afb4b6", "#ffcfdf", "#fefdca", "#c3f0ca", "#e0c3fc", "#ffd8a8"]
        if cell == "":
            return "white"
        course_name = cell.split(" - ")[0]
        if course_name not in self.colours:
            self.colours[course_name] = palette[len(self.colours) % len(palette)]
        return self.colours[course_name]

    #interface: shows the calendar as a grid of coloured labels in a tkinter window
    def show_window(self, parent: tk.Tk):
        self.calendar=course_maker(self.calendar, ListOfCourses, user_pref)
        print_calendar(self.calendar)

        window = tk.Toplevel(parent)
        window.title("Your Schedule")
        small_font = ("Arial", 8)
        for r in range(len(self.calendar)):
            for c in range(len(self.calendar[r])):
                cell = self.calendar[r][c].strip()
                if r == 0 or c == 0:
                    colour = "lightgrey"    # headers (days and times)
                else:
                    colour = self.colour_for(cell)
                label = tk.Label(window, text=cell, bg=colour, font=small_font,
                                 width=18, relief="ridge", bd=1)
                label.grid(row=r, column=c, sticky="NSEW")
        tk.Button(window, text="Close", command=window.destroy).grid(
            row=len(self.calendar), column=0, columnspan=len(self.calendar[0]), sticky="EW")
        parent.wait_window(window)   # waits until the window is closed


def do_generate():
    print("[debug] do_generate called")
    view = CalendarView(calendar)
    view.show_window(root)
    print("[debug] show_window returned")

#old function names still work so the rest of the code doesn't break
def print_calendar(user_calendar: list[list[str]]):
    CalendarView(user_calendar).print_grid()


def print_course_summary(user_calendar: list[list[str]]):
    courses_by_day = {}

    # column 0 is the time, so days start at column 1
    for col in range(1, len(user_calendar[0])):
        day = user_calendar[0][col].strip()
        courses_by_day[day] = []
        for row in user_calendar[1:]:
            name = row[col].strip()
            if name != "" and name not in courses_by_day[day]:
                courses_by_day[day].append(name)

    print("Courses per day:\n")
    for day in courses_by_day:
        if len(courses_by_day[day]) == 0:
            print(f"{day:<10}: Free")
        else:
            print(f"{day:<10}: " + ", ".join(courses_by_day[day]))


def place_lecture(available: bool, class_name: str, class_sec: ClassesFile.Section, temp_cal: list[list[str]]) -> tuple[list[list[str]], bool]:
    if class_sec is None or not available:
        return temp_cal, available

    # SAVE A BACKUP
    backup = [row[:] for row in temp_cal]

    placed = False
    for i in range(1, len(temp_cal)):
        if class_sec.time_start == temp_cal[i][0].replace(" ", ""):
            for j in range(i, len(temp_cal)):
                if class_sec.time_end == temp_cal[j][0].replace(" ", ""):
                    for k in range(len(temp_cal[0])):
                        if class_sec.day == temp_cal[0][k].replace(" ", "") and temp_cal[i][k] == "":
                            temp_cal = recursion(k, i, j, class_name, class_sec.type_class, temp_cal)
                            placed = True
                            break
                        elif class_sec.day == temp_cal[0][k].replace(" ", "") and temp_cal[i][k] != "":
                            placed = False
                            break
                    break
            break

    # IF IT FAILED, RESTORE THE BACKUP
    if not placed:
        return backup, False

    return temp_cal, True


def recursion(row: int, col:int, last_col:int, class_name:str, class_type: str, temp_cal)-> type[list[list[str]]]:
    if last_col == col:
        return temp_cal

    temp_cal[col][row] = class_name + " - " + class_type
    col+=1

    return recursion(row, col, last_col, class_name, class_type, temp_cal)

def place_lab_tutorial(available: bool, className: str, mylist: list[ClassesFile.Section], temp_cal: list[list[str]]) -> tuple[list[list[str]], bool]:
    if mylist is None or not available:
        return temp_cal, available

    # SAVE A BACKUP
    backup = [row[:] for row in temp_cal]

    for q in range(len(mylist)):
        alreadyIn = False
        for r in range(len(temp_cal)):
            if (className + " - " + mylist[q].type_class) in temp_cal[r]:
                alreadyIn = True
                break

        if alreadyIn:
            continue

        temp_cal, available = place_lecture(True, className, mylist[q], temp_cal)

        if available:
            return temp_cal, True # Success!

        # If it failed, restore the backup for the next iteration
        temp_cal = [row[:] for row in backup]

    return backup, False

# Tk widgets used by the preference interface. They are initialized lazily because
# the preference functions can be called before the main window setup is complete.
inputTxt = None
time_preference = None
confirmButton = None
prefButton = None


def ensure_preference_widgets() -> None:
    global inputTxt, time_preference, confirmButton, prefButton

    if inputTxt is None:
        time_preference = tk.Label(root, text="", font=bigFont)
        inputTxt = tk.Text(root, height=15, width=20, font=bigFont)
        confirmButton = tk.Button(root, text="Confirm Choice")
        prefButton = tk.Button(root, text="Preferences", font=bigFont,
                               command=get_user_pref_tk_day)


def check_day() -> None:
    ensure_preference_widgets()
    days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
    userInput: str = inputTxt.get("1.0", "end-1c").strip().lower()
    print(userInput)
    if userInput in days:
        inputTxt.delete("1.0", "end-1c")
        get_user_pref_tk_pref(userInput)
    elif userInput == "done":
        time_preference.grid_forget()
        inputTxt.grid_forget()
        confirmButton.grid_forget()
        prefButton.grid(row=1, column=1, sticky='ENSW')

def check_pref(day) -> None:
    userInput: str = inputTxt.get("1.0", "end-1c").strip()
    if userInput in ["1", "2", "3", "4"]:
        inputTxt.delete("1.0", "end-1c")
        get_user_pref(day, userInput)
    elif userInput.lower() == "done":
        time_preference.grid_forget()
        inputTxt.grid_forget()
        confirmButton.grid_forget()
        prefButton.grid(row=1, column=1, sticky='ENSW')


def get_user_pref_tk_day() ->None:
    ensure_preference_widgets()
    prefButton.grid_forget()

    time_preference.config(text="\nChoose a day of the week \n from Monday to Saturday", font=bigFont)
    time_preference.grid(row=0,column=1, sticky='ENSW')
    inputTxt.config(height = 15, width=20, font=bigFont)
    inputTxt.grid(row=1, column=1, sticky='ENW')
    confirmButton.config(text="Confirm Choice", height=5, command=lambda : check_day())
    confirmButton.grid(row=1, column=1, sticky='ESW')


def get_user_pref_tk_pref(day:str) ->None:
    ensure_preference_widgets()

    time_preference.config(text="\nTime of day preferences:\n1. Morning (08:00 - 12:00)"
                                +"\n2. Afternoon (12:00 - 16:00)\n3. Evening (16:00 - 20:00)"
                                +"\n4. No preference\n", font=bigFont)
    time_preference.grid(row=0,column=1, sticky='ENSW')
    inputTxt.config(height = 15, width=20, font=bigFont)
    inputTxt.grid(row=1, column=1, sticky='ENW')
    confirmButton.config(text="Confirm Choice", height=5, command=lambda : check_pref(day))
    confirmButton.grid(row=1, column=1, sticky='ESW')


def get_user_pref(day:str, choose:str) -> None:
    days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
    global user_pref

    index = days.index(day)
    if choose == "1":
        user_pref[index]=f"{day.lower()}: Morning(08:00 - 12:00)"

    elif choose == "2":
        user_pref[index]=f"{day.lower()}: Afternoon(12:00 - 16:00)"

    elif choose == "3":
        user_pref[index]=f"{day.lower()}: Evening(16:00 - 20:00)"

    elif choose == "4":
        user_pref[index]=f"{day.lower()}: Any(08:00 - 20:00)"

    else:
        print("Not a valid choice.")



# turns the time into minutes so that it's easier to check for breaks
def minutes(time):
    time=time.split(":")
    return int(time[0])*60+int(time[1])

#checks if the break between two classes is enough
def enough_break (section1, section2, break_time):
    if section1.day != section2.day:
        return True
    start1=minutes(section1.time_start)
    end1=minutes(section1.time_end)
    start2=minutes(section2.time_start)
    end2=minutes(section2.time_end)

    # Check if there's an overlap
    if end1 + break_time <= start2:
        return True
    if end2 + break_time <= start1:
        return True
    return False

#checks if 2 classes overlap
def overlap(section1, section2):
    #classes on different days don't overlap
    if section1.day != section2.day:
        return False
    #convert times to minutes for easier comparison
    start1 = minutes(section1.time_start)
    end1 = minutes(section1.time_end)
    start2 = minutes(section2.time_start)
    end2 = minutes(section2.time_end)

    #check for overlap
    if start1 < end2 and start2 < end1:
        return True
    return False

#check if a class is on a day the student wants off
def allowed_day(section, days_off):
    if section.day in days_off:
        return False
    return True

#checks if a class follows all the studens preferences
def can_add(section, selected, preferences):
    #checks if the students wants this day off
    day_okay =allowed_day(section, preferences.days_off)
    #checks whetehr the class has eneough break time]
    break_okay = True

    for old_section, old_name in selected:
        #no overlap between classes
        if overlap(section, old_section):
            return False
        if not enough_break(section, old_section, preferences.min_break):
            break_okay = False
            break
    #both preferences are satisfied
    if day_okay and break_okay:
        return True
    #the student prioritizes days off
    if preferences.priority == "days_off":
        return day_okay
    #the student prioritizes breaks
    if preferences.priority == "breaks":
        return break_okay
    #balanced priority, both must be satisfied
    return False



def course_maker(courses: list[list[str]], courselist: list[ClassesFile.Course], user_pref: list[str]) -> list[list[str]]:

    # 1. Group the courses by name (so we only schedule one of each)
    grouped_courses = {}
    for course in courselist:
        if course.name not in grouped_courses:
            grouped_courses[course.name] = []
        grouped_courses[course.name].append(course)

    # Convert to a list of lists for easier indexing during recursion
    course_names = list(grouped_courses.keys())

    # 2. The recursive backtracking helper function
    def backtrack(course_index: int, current_cal: list[list[str]]) -> list[list[str]] | None:
        # Base Case: We successfully scheduled all courses!
        if course_index == len(course_names):
            return current_cal

        current_name = course_names[course_index]
        options = grouped_courses[current_name]

        # Try every option for this course
        for course in options:
            # Check time preferences first
            #if not is_preferred_time(course.slot1, user_pref) or not is_preferred_time(course.slot2, user_pref):
            #    continue

            # Create a copy of the calendar for this attempt so we don't corrupt the parent state
            temp_cal = [row[:] for row in current_cal]

            # Try placing the lectures
            temp_cal, available = place_lecture(True, course.name, course.slot1, temp_cal)
            if not available: continue

            temp_cal, available = place_lecture(True, course.name, course.slot2, temp_cal)
            if not available: continue

            # Try placing tutorials and labs
            temp_cal, available = place_lab_tutorial(True, course.name, course.tutorial, temp_cal)
            if not available: continue

            temp_cal, available = place_lab_tutorial(True, course.name, course.lab, temp_cal)
            if not available: continue

            # If we successfully placed this course, recursively try to place the next one
            result = backtrack(course_index + 1, temp_cal)

            # If the recursion returned a valid schedule, pass it all the way up
            if result is not None:
                return result

        # If we tried all options for this course and none worked, return None (trigger backtracking)
        return None

    # Start the backtracking search
    final_calendar = backtrack(0, courses)

    if final_calendar is not None:
        print("Successfully found a valid schedule for all courses!")
        return final_calendar
    else:
        print("Could not find a schedule that fits all courses. Returning original.")
        return courses # Return the original empty calendar if no combination works

#create possible combinations of courses 
def course_options(course):
    required=[]
    #add the required sections to the list
    if course.slot1 is not None:
        required.append(course.slot1)
    if course.slot2 is not None:
        required.append(course.slot2)

    #get the available labs and tutorials
    labs=course.lab if course.lab else [None]
    tutorials=course.tutorial if course.tutorial else [None]

    choices=[]

    #try all combinations of labs and tutorials
    for lab in labs:
        for tutorial in tutorials:
           sections=required[:]
           if lab is not None:
               sections.append(lab) 
           if tutorial is not None:
               sections.append(tutorial)
           choices.append(sections)
    return choices

#creates a copy of the preferences with a different priority
def change_priority(preferences, new_priority):
    return ClassesFile.SchedulePreferences(preferences.min_break, preferences.days_off, new_priority)

#generates schedules using recursion
def generate_schedule(courses, preferences):
    #recursive helper that tried different combinations
    def find_schedules(current_preferences):
        results = []

        def try_courses(index, selected):
            #base case- all courses have been considered
            if index == len(courses):
                results.append(selected[:])
                return

            # get the current course
            course = courses[index]

            #try each possible section combination
            for option in course_options(course):
                new_selected = selected[:]
                valid = True

                #check each section in this combination
                for section in option:
                    if not can_add(section, new_selected, current_preferences):
                        valid = False
                        break
                    new_selected.append((section, course.name))

                #recursion- if valid, move to the next course
                if valid:
                    try_courses(index + 1, new_selected)

        #start checking from the first course
        try_courses(0, [])
        return results

    #first try to satisfy both preferences
    balanced_preferences = change_priority(preferences, "balanced")
    schedule = find_schedules(balanced_preferences)

    if len(schedule) > 0:
        return schedule

    #if both cant be satified, use the main 
    if preferences.priority == "days_off":
        return find_schedules(change_priority(preferences, "days_off"))
    if preferences.priority == "breaks":
        return find_schedules(change_priority(preferences, "breaks"))

    #balanced means neither preference can be relaxed
    return []

#creates a calendar using the selected class sections
def make_calendar(selected, original_calendar):

    #make a copy of the original calendar
    new_calendar=[]
    for row in original_calendar:
        new_calendar.append(row[:])

    #go through each seleceted class
    for section, name in selected:
        #fina the correct day column
        if section.day not in new_calendar[0]:
            continue    
        column = new_calendar[0].index(section.day)

        #convert class time into minutes
        start = minutes(section.time_start)
        end = minutes(section.time_end)

        #go through each time row
        for row in range (1, len(new_calendar)):
            time=minutes(new_calendar[row][0].strip())
            #check if this time is during the class time
            if start <= time and time< end:
                new_calendar[row][column] = name + " - " + section.type_class
    return new_calendar


#initializes the course schedule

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


import ClassesFile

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

ListOfCourses = [PHY_OPTION_A, PHY_OPTION_B, CALC_OPTION_A, CALC_OPTION_B ,
                 CSCI1050_OPTION_A,CSCI1050_OPTION_B,CSCI1050_OPTION_C, CSCI1061_OPTION_A,CSCI1061_OPTION_B,CSCI1061_OPTION_C]
 

# Lets the user choose which courses to add
#print("\nAvailable courses:")
#print("1. CALC 102")
#print("2. PHY 101")
#print("3. CSCI 1061")
#print("4. CSCI 1050")

#while True:
#    choice = input("Choose a course (0 to finish): ")

#    if choice == "0":
#        break
#    elif choice == "1":
#        testCourseList.append(CALC)
#    elif choice == "2":
#        testCourseList.append(PHY)#added 3 and 4
#    elif choice == "3":
#        testCourseList.append(CSCI1061)
#    elif choice == "4":
#        testCourseList.append(CSCI1050)
#    else:
#        print("Invalid choice.")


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







# ================= MAIN MENU + LOGIN =================

# Demo student accounts
# Student ID: 1001 | Password: student123
# Student ID: 1002 | Password: password456

student_accounts = {
    "1001": "student123",
    "1002": "password456",
    "1" : "1"
}

logged_in_student = None

root = tk.Tk()
root.title("Student Schedule Planner")
root.geometry("1200x700")

root.grid_rowconfigure((0, 1, 2, 3, 4, 5), weight=1)
root.grid_columnconfigure((0, 1, 2), weight=1)

bigFont = tkFont.Font(family="Arial", size=14, weight="bold")

# Main container for switching screens
main_frame = tk.Frame(root)
main_frame.grid(row=0, column=0, rowspan=6, columnspan=3,
                sticky="nsew")

main_frame.grid_rowconfigure((0, 1, 2, 3, 4, 5), weight=1)
main_frame.grid_columnconfigure((0, 1, 2), weight=1)


# Clear the current screen
def clear_screen():
    for widget in main_frame.winfo_children():
        widget.destroy()


# LOGIN SCREEN
def login_screen():
    clear_screen()

    tk.Label(
        main_frame,
        text="STUDENT SCHEDULE PLANNER",
        font=("Arial", 24, "bold")
    ).grid(row=0, column=1)

    tk.Label(
        main_frame,
        text="Student ID:",
        font=bigFont
    ).grid(row=1, column=0)

    student_id_entry = tk.Entry(main_frame, font=bigFont)
    student_id_entry.grid(row=1, column=1)

    tk.Label(
        main_frame,
        text="Password:",
        font=bigFont
    ).grid(row=2, column=0)

    password_entry = tk.Entry(main_frame, show="*", font=bigFont)
    password_entry.grid(row=2, column=1)

    message_label = tk.Label(main_frame, text="", fg="red")
    message_label.grid(row=4, column=1)

    def login():
        global logged_in_student

        student_id = student_id_entry.get().strip()
        password = password_entry.get()

        if student_id in student_accounts and student_accounts[student_id] == password:
            logged_in_student = student_id
            main_menu()
        else:
            message_label.config(
                text="Invalid student ID or password."
            )

    tk.Button(
        main_frame,
        text="Login",
        font=bigFont,
        command=login
    ).grid(row=3, column=1)

    tk.Button(
        main_frame,
        text="Create Account",
        font=bigFont,
        command=register_screen
    ).grid(row=5, column=1)

    password_entry.bind("<Return>", lambda event: login())

# CREATE ACCOUNT SCREEN
def register_screen():
    clear_screen()

    tk.Label(
        main_frame,
        text="CREATE ACCOUNT",
        font=("Arial", 24, "bold")
    ).grid(row=0, column=1)

    tk.Label(
        main_frame,
        text="Create Student ID:",
        font=bigFont
    ).grid(row=1, column=0)

    new_id_entry = tk.Entry(main_frame, font=bigFont)
    new_id_entry.grid(row=1, column=1)

    tk.Label(
        main_frame,
        text="Create Password:",
        font=bigFont
    ).grid(row=2, column=0)

    new_password_entry = tk.Entry(main_frame, show="*", font=bigFont)
    new_password_entry.grid(row=2, column=1)

    message_label = tk.Label(main_frame, text="", fg="red")
    message_label.grid(row=4, column=1)

    def create_account():
        student_id = new_id_entry.get().strip()
        password = new_password_entry.get()

        if not student_id or not password:
            message_label.config(text="Please fill in both fields.")
        elif student_id in student_accounts:
            message_label.config(text="Student ID already exists.")
        else:
            student_accounts[student_id] = password

            messagebox.showinfo(
                "Account Created",
                "Your account has been created!"
            )

            login_screen()

    tk.Button(
        main_frame,
        text="Create Account",
        font=bigFont,
        command=create_account
    ).grid(row=3, column=1)

    tk.Button(
        main_frame,
        text="Back to Login",
        font=bigFont,
        command=login_screen
    ).grid(row=5, column=1)
# MAIN MENU
def main_menu():
    clear_screen()

    tk.Label(
        main_frame,
        text="MAIN MENU",
        font=("Arial", 24, "bold")
    ).grid(row=0, column=1)

    tk.Label(
        main_frame,
        text=f"Welcome Student {logged_in_student}",
        font=bigFont
    ).grid(row=1, column=1)

    tk.Button(
        main_frame,
        text="Generate Schedule",
        font=bigFont,
        width=25,
        command=generate_schedule_menu
    ).grid(row=2, column=1)

    tk.Button(
        main_frame,
        text="Preferences",
        font=bigFont,
        width=25,
        command=preferences_screen
    ).grid(row=3, column=1)

    tk.Button(
        main_frame,
        text="Logout",
        font=bigFont,
        width=25,
        command=login_screen
    ).grid(row=4, column=1)

    tk.Button(
        main_frame,
        text="Exit",
        font=bigFont,
        width=25,
        command=root.destroy
    ).grid(row=5, column=1)


# PREFERENCES SCREEN
def preferences_screen():
    clear_screen()

    tk.Label(
        main_frame,
        text="SCHEDULE PREFERENCES",
        font=("Arial", 24, "bold")
    ).grid(row=0, column=1)

    tk.Label(
        main_frame,
        text="Minimum break between classes:",
        font=bigFont
    ).grid(row=1, column=0)

    break_entry = tk.Entry(main_frame, font=bigFont)
    break_entry.insert(0, "30")
    break_entry.grid(row=1, column=1)

    tk.Label(
        main_frame,
        text="Days off (comma-separated):",
        font=bigFont
    ).grid(row=2, column=0)

    days_entry = tk.Entry(main_frame, font=bigFont)
    days_entry.insert(0, "Friday")
    days_entry.grid(row=2, column=1)

    tk.Label(
        main_frame,
        text="Priority (balanced, breaks, days_off):",
        font=bigFont
    ).grid(row=3, column=0)

    priority_entry = tk.Entry(main_frame, font=bigFont)
    priority_entry.insert(0, "balanced")
    priority_entry.grid(row=3, column=1)

    def save_preferences():
        try:
            min_break = int(break_entry.get())

            days_off = [
                day.strip()
                for day in days_entry.get().split(",")
                if day.strip()
            ]

            priority = priority_entry.get().strip()

            if priority not in ["balanced", "breaks", "days_off"]:
                raise ValueError

            preferences = ClassesFile.SchedulePreferences(
                min_break=min_break,
                days_off=days_off,
                priority=priority
            )

            preferences.save_to_json(
                f"preferences_{logged_in_student}.json"
            )

            main_menu()

        except ValueError:
            tk.Label(
                main_frame,
                text="Invalid preference values!",
                fg="red"
            ).grid(row=5, column=1)

    tk.Button(
        main_frame,
        text="Save Preferences",
        font=bigFont,
        command=save_preferences
    ).grid(row=4, column=1)

    tk.Button(
        main_frame,
        text="Back",
        font=bigFont,
        command=main_menu
    ).grid(row=5, column=0)


# GENERATE SCHEDULE MENU
def generate_schedule_menu():
    clear_screen()

    tk.Label(
        main_frame,
        text="GENERATE SCHEDULE",
        font=("Arial", 24, "bold")
    ).grid(row=0, column=1)

    tk.Label(
        main_frame,
        text="Your schedule will be generated.",
        font=bigFont
    ).grid(row=1, column=1)

    tk.Button(
        main_frame,
        text="Generate",
        font=bigFont,
        command=do_generate(),

    ).grid(row=2, column=1)

    tk.Button(
        main_frame,
        text="Back",
        font=bigFont,
        command=main_menu
    ).grid(row=3, column=1)


# Start at the login screen
login_screen()

# Run the application
root.mainloop()




def main():


    parser = argparse.ArgumentParser(description="used to get the name of the user")
    parser.add_argument("name", help="what name to save for the calendar", nargs="?", default="student")
    #hafsa's command line option for min break
    parser.add_argument("--min_break", type=int, default=None, help="minimum break between classes in minutes")
    #command line options for exporting to csv
    parser.add_argument("--export", default=None, help="save the calendar to a csv file, example: schedule.csv")
    args = parser.parse_args()

    

    #read the min break from the command line
    print(f"Minimum break between classes: {args.min_break} minutes")

    #add_user_cal(args.name, newCalendar) use this to add the user's prefrence onto the preference file
    #cal_temp=  read_user_cal(args.name, calendar) use this to find the user's preference file onto the preferences file

    if args.min_break is not None:
        min_break = args.min_break

#keep this at the bottom and do not delete it
if __name__=="__main__":
    main()