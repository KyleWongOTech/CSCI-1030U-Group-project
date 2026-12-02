def place_lecture(available, class_name, class_sec, temp_cal):
    if class_sec is None or not available: return temp_cal, available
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
    if not placed: return backup, False
    return temp_cal, True

def recursion(row:int, col:int, last_col:int, class_name:str, class_type:str, temp_cal:list[list[str]]):
    if last_col == col: return temp_cal
    temp_cal[col][row] = class_name + " - " + class_type
    col += 1
    return recursion(row, col, last_col, class_name, class_type, temp_cal)

def place_lab_tutorial(available, className, mylist, temp_cal):
    if mylist is None or not available: return temp_cal, available
    backup = [row[:] for row in temp_cal]
    for q in range(len(mylist)):
        alreadyIn = any((className + " - " + mylist[q].type_class) in r for r in temp_cal)
        if alreadyIn: continue
        temp_cal, available = place_lecture(True, className, mylist[q], temp_cal)
        if available: return temp_cal, True
        temp_cal = [row[:] for row in backup]
    return backup, False

def course_maker(courses, courselist):
    grouped_courses = {}
    for course in courselist:
        if course.name not in grouped_courses: grouped_courses[course.name] = []
        grouped_courses[course.name].append(course)
    course_names = list(grouped_courses.keys())

    def backtrack(course_index, current_cal):
        if course_index == len(course_names): return current_cal
        current_name = course_names[course_index]
        options = grouped_courses[current_name]
        for temp_course in options:
            temp_cal = [row[:] for row in current_cal]
            temp_cal, available = place_lecture(True, temp_course.name, temp_course.slot1, temp_cal)
            if not available: continue
            temp_cal, available = place_lecture(True, temp_course.name, temp_course.slot2, temp_cal)
            if not available: continue
            temp_cal, available = place_lab_tutorial(True, temp_course.name, temp_course.tutorial, temp_cal)
            if not available: continue
            temp_cal, available = place_lab_tutorial(True, temp_course.name, temp_course.lab, temp_cal)
            if not available: continue
            result = backtrack(course_index + 1, temp_cal)
            if result is not None: return result
        return None

    final_calendar = backtrack(0, courses)
    if final_calendar is not None:
        print("Successfully found a valid schedule for all courses!")
        return final_calendar
    else:
        print("Could not find a schedule that fits all courses. Returning original.")
        return courses

# Stack for storing selected class sections
class ScheduleStack:
    def __init__(self):
        self.sections = []

    def push(self, section, course_name):
        self.sections.append((section, course_name))

    def pop(self):
        return self.sections.pop()


# Converts time into minutes
def minutes(time):
    hours, mins = time.split(":")
    return int(hours) * 60 + int(mins)


# Checks if two classes overlap
def classes_overlap(section1, section2):
    if section1.day != section2.day:
        return False

    start1 = minutes(section1.time_start)
    end1 = minutes(section1.time_end)
    start2 = minutes(section2.time_start)
    end2 = minutes(section2.time_end)

    return start1 < end2 and start2 < end1


# Checks if there is enough time between classes
def enough_break(section1, section2, min_break):
    if section1.day != section2.day:
        return True

    start1 = minutes(section1.time_start)
    end1 = minutes(section1.time_end)
    start2 = minutes(section2.time_start)
    end2 = minutes(section2.time_end)

    if end1 + min_break <= start2:
        return True

    if end2 + min_break <= start1:
        return True

    return False

#checks if a section follows the students preferences
def can_add(section, stack, preferences):
    day_ok= True
    break_ok = True
    for day in preferences.days_off:
        if section.day.lower() == day.lower():
            day_ok = False
    for old_section, old_course_name in stack.sections:
        if classes_overlap(section, old_section):
            return False
        if not enough_break(section, old_section, preferences.min_break):
            break_ok = False
    if preferences.priority=="days_off":
        return day_ok
    if preferences.priority=="breaks":
        return break_ok
    return day_ok and break_ok

# Creates possible combinations of sections for a course
def course_options(course):
    lectures = []
    if course.slot1 is not None:
        lectures.append(course.slot1)
    if course.slot2 is not None:
        lectures.append(course.slot2)
    labs = course.lab
    tutorials = course.tutorial
    if not labs:
        labs = [None]
    if not tutorials:
        tutorials = [None]
    options = []
    for lab in labs:
        for tutorial in tutorials:
            sections = lectures.copy()
            if lab is not None:
                sections.append(lab)
            if tutorial is not None:
                sections.append(tutorial)
            options.append(sections)
    return options


# Finds a schedule using backtracking and student preferences
def find_schedule(course_names, grouped_courses, preferences, stack, index):
    if index == len(course_names):
        return True
    course_name = course_names[index]
    for course in grouped_courses[course_name]:
        for option in course_options(course):
            added = 0
            valid = True
            for section in option:
                if can_add(section, stack, preferences):
                    stack.push(section, course_name)
                    added += 1
                else:
                    valid = False
                    break
            if valid:
                if find_schedule(course_names, grouped_courses, preferences, stack, index + 1):
                    return True
            for i in range(added):
                stack.pop()
    return False

# Creates a calendar using the selected sections
def make_calendar(calendar, stack):
    new_calendar = []
    for row in calendar:
        new_calendar.append(row.copy())
    for section, course_name in stack.sections:
        new_calendar, available = place_lecture(True, course_name, section, new_calendar)
        if not available:
            return None
    return new_calendar

# Generates a schedule based on student preferences
def generate_preferred_schedule(calendar, courselist, preferences):
    grouped_courses = {}
    for course in courselist:
        if course.name not in grouped_courses:
            grouped_courses[course.name] = []
        grouped_courses[course.name].append(course)
    course_names = list(grouped_courses.keys())
    original_priority = preferences.priority
    # First attempt: satisfy both preferences
    preferences.priority = "balanced"
    stack = ScheduleStack()
    found = find_schedule(course_names, grouped_courses, preferences, stack, 0)
    # Second attempt: follow the student's priority
    message = ""
    if not found and original_priority != "balanced":
        preferences.priority = original_priority
        stack = ScheduleStack()
        found = find_schedule(course_names, grouped_courses,preferences, stack, 0)
        if found:
            if original_priority == "days_off":
                message = "Minimum breaks could not be met. Prioritizing days off instead."
            elif original_priority == "breaks":
                message = "Preferred days off could not be met. Prioritizing breaks instead."
    preferences.priority = original_priority
    if found:
        return make_calendar(calendar, stack), message
    return None, ""
