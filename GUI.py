from tkinter import font as tkFont, messagebox
import tkinter as tk
import os
import ClassesFile
import courseMaking
import data

# Tk widgets used by the preference interface. They are initialized lazily because
# the preference functions can be called before the main window setup is complete.
inputTxt = None
time_preference = None
confirmButton = None
prefButton = None

# ================= MAIN MENU + LOGIN =================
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

main_frame = tk.Frame(root)
main_frame.grid(row=0, column=0, rowspan=6, columnspan=3, sticky="nsew")
main_frame.grid_rowconfigure((0, 1, 2, 3, 4, 5), weight=1)
main_frame.grid_columnconfigure((0, 1, 2), weight=1)

def clear_screen():
    for widget in main_frame.winfo_children():
        widget.destroy()

def do_generate():
    print("[debug] do_generate called")
    # Generate the schedule using the logic in courseMaking.py
    new_cal = courseMaking.course_maker(data.calendar, data.ListOfCourses)

    # Print to terminal for debugging
    view = ClassesFile.CalendarView(new_cal, student_id=logged_in_student)
    view.print_grid()

    # Show in window
    view.show_window(root)
    print("[debug] show_window returned")

# Generates a personalized schedule through the server
def do_generate_preferred():
    preferences = ClassesFile.SchedulePreferences()
    filename = f"preferences_{logged_in_student}.json"
    if os.path.exists(filename):
        preferences.load_from_json(filename)
    print(preferences.to_dict())
    response = data.request_schedule(preferences, data.calendar)
    if response is None:
        messagebox.showinfo("Schedule", "Unable to receive schedule.")
        return
    new_cal, message = response
    if new_cal is None:
        messagebox.showinfo("Schedule","No schedule matches your preferences." )
        return
    if message != "":
        messagebox.showinfo("Preference Adjustment", message)
    view = ClassesFile.CalendarView(new_cal, student_id=logged_in_student)
    view.print_grid()
    view.show_window(root)

def print_calendar(user_calendar: list[list[str]]):
    ClassesFile.CalendarView(user_calendar).print_grid()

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

def print_course_summary(user_calendar: list[list[str]]):
    courses_by_day = {}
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
    index = days.index(day)
    if choose == "1":
        data.user_pref[index] = f"{day.lower()}: Morning(08:00 - 12:00)"
    elif choose == "2":
        data.user_pref[index] = f"{day.lower()}: Afternoon(12:00 - 16:00)"
    elif choose == "3":
        data.user_pref[index] = f"{day.lower()}: Evening(16:00 - 20:00)"
    elif choose == "4":
        data.user_pref[index] = f"{day.lower()}: Any(08:00 - 20:00)"
    else:
        print("Not a valid choice.")

def login_screen():
    clear_screen()
    tk.Label(main_frame, text="STUDENT SCHEDULE PLANNER", font=("Arial", 24, "bold")).grid(row=0, column=1)
    tk.Label(main_frame, text="Student ID:", font=bigFont).grid(row=1, column=0)

    student_id_entry = tk.Entry(main_frame, font=bigFont)
    student_id_entry.grid(row=1, column=1)

    tk.Label(main_frame, text="Password:", font=bigFont).grid(row=2, column=0)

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
            message_label.config(text="Invalid student ID or password.")

    tk.Button(main_frame, text="Login", font=bigFont, command=login).grid(row=3, column=1)
    tk.Button(main_frame, text="Create Account", font=bigFont, command=register_screen).grid(row=5, column=1)
    password_entry.bind("<Return>", lambda event: login())

def register_screen():
    clear_screen()
    tk.Label(main_frame, text="CREATE ACCOUNT", font=("Arial", 24, "bold")).grid(row=0, column=1)
    tk.Label(main_frame, text="Create Student ID:", font=bigFont).grid(row=1, column=0)

    new_id_entry = tk.Entry(main_frame, font=bigFont)
    new_id_entry.grid(row=1, column=1)

    tk.Label(main_frame, text="Create Password:", font=bigFont).grid(row=2, column=0)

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
            messagebox.showinfo("Account Created", "Your account has been created!")
            login_screen()

    tk.Button(main_frame, text="Create Account", font=bigFont, command=create_account).grid(row=3, column=1)
    tk.Button(main_frame, text="Back to Login", font=bigFont, command=login_screen).grid(row=5, column=1)

def main_menu():
    clear_screen()
    tk.Label(main_frame, text="MAIN MENU", font=("Arial", 24, "bold")).grid(row=0, column=1)
    tk.Label(main_frame, text=f"Welcome Student {logged_in_student}", font=bigFont).grid(row=1, column=1)

    tk.Button(main_frame, text="Generate Schedule", font=bigFont, width=25, command=generate_schedule_menu).grid(row=2, column=1)
    tk.Button(main_frame, text="Preferences", font=bigFont, width=25, command=preferences_screen).grid(row=3, column=1)
    tk.Button(main_frame, text="Logout", font=bigFont, width=25, command=login_screen).grid(row=4, column=1)
    tk.Button(main_frame, text="Exit", font=bigFont, width=25, command=root.destroy).grid(row=5, column=1)

def preferences_screen():
    clear_screen()
    tk.Label(main_frame, text="SCHEDULE PREFERENCES", font=("Arial", 24, "bold")).grid(row=0, column=1)
    tk.Label(main_frame, text="Minimum break between classes:", font=bigFont).grid(row=1, column=0)

    break_entry = tk.Entry(main_frame, font=bigFont)
    break_entry.insert(0, "30")
    break_entry.grid(row=1, column=1)

    tk.Label(main_frame, text="Days off (comma-separated):", font=bigFont).grid(row=2, column=0)
    days_entry = tk.Entry(main_frame, font=bigFont)
    days_entry.insert(0, "Friday")
    days_entry.grid(row=2, column=1)

    tk.Label(main_frame, text="Priority (balanced, breaks, days_off):", font=bigFont).grid(row=3, column=0)
    priority_entry = tk.Entry(main_frame, font=bigFont)
    priority_entry.insert(0, "balanced")
    priority_entry.grid(row=3, column=1)

    def save_preferences():
        try:
            min_break = int(break_entry.get())
            days_off = [day.strip() for day in days_entry.get().split(",") if day.strip()]
            priority = priority_entry.get().strip()
            if priority not in ["balanced", "breaks", "days_off"]:
                raise ValueError

            preferences = ClassesFile.SchedulePreferences(min_break=min_break, days_off=days_off, priority=priority)
            preferences.save_to_json(f"preferences_{logged_in_student}.json")
            main_menu()
        except ValueError:
            tk.Label(main_frame, text="Invalid preference values!", fg="red").grid(row=5, column=1)

    tk.Button(main_frame, text="Save Preferences", font=bigFont, command=save_preferences).grid(row=4, column=1)
    tk.Button(main_frame, text="Back", font=bigFont, command=main_menu).grid(row=5, column=0)

def ensure_preference_widgets() -> None:
    global inputTxt, time_preference, confirmButton, prefButton
    if inputTxt is None:
        time_preference = tk.Label(root, text="", font=bigFont)
        inputTxt = tk.Text(root, height=15, width=20, font=bigFont)
        confirmButton = tk.Button(root, text="Confirm Choice")
        prefButton = tk.Button(root, text="Preferences", font=bigFont, command=get_user_pref_tk_day)

def generate_schedule_menu():
    clear_screen()
    tk.Label(main_frame, text="GENERATE SCHEDULE", font=("Arial", 24, "bold")).grid(row=0, column=1)
    tk.Label(main_frame, text="Your schedule will be generated.", font=bigFont).grid(row=1, column=1)

    # IMPORTANT: command=do_generate (NO PARENTHESES)
    tk.Button(main_frame, text="Generate", font=bigFont, command=do_generate).grid(row=2, column=1)
    tk.Button(main_frame, text="Back", font=bigFont, command=main_menu).grid(row=3, column=1)
    #generates a schedule using the preferences
    tk.Button(main_frame, text="Generate with Preferences", font=bigFont, command=do_generate_preferred).grid(row=4, column=1)