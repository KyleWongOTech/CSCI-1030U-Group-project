import argparse
import GUI

def add_user_cal(user:str, Calendar:list[list[str]]):
    with open("User_Calendar.txt", "a") as f:
        f.write(f"{user}\n")
        for i in range(len(Calendar)): f.write(f"{Calendar[i]}\n")
        f.write("------------------\n\n")

def main():
    parser = argparse.ArgumentParser(description="Schedule Planner")
    parser.add_argument("name", nargs="?", default="student")
    parser.add_argument("--min_break", type=int, default=None)
    parser.add_argument("--export", default=None)
    args = parser.parse_args()

    print(f"Minimum break: {args.min_break} minutes")

    # Start the GUI
    GUI.login_screen()
    GUI.root.mainloop()

if __name__ == "__main__":
    main()