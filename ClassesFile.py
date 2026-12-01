import json
import tkinter as tk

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
        self.calendar = user_calendar
        self.colours = {}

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
        tk.Button(window, text="Close", command=window.destroy).grid(
            row=len(self.calendar), column=0, columnspan=len(self.calendar[0]), sticky="EW")
        parent.wait_window(window)