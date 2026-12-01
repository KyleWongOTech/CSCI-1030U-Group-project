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