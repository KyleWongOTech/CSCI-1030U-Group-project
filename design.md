Kyle:
course_maker() takes a catalog of courses and a blank weekly calendar grid, then attempts to build a complete calendar containing all required courses while ensuring no two sections overlap in the 2D grid. It uses recursive backtracking over courses and their offerings, adding and removing sections as it explores. A checkpoint/rollback mechanism lets it undo a failed branch and try a different configuration, stepping back one offering at a time, and unwinding to earlier courses only when all offerings at the current level fail. The search is complete (it finds a schedule if one exists) but not optimal, and worst-case exponential.
Big O notation: O((b^n)*r) . b is equal to the average number of offerings each course has, where each course has two paired lectures and lab/tutorial options. n is the number of of courses your trying to to schedule. R is the number of time slot rows in the calendar grid. 

Hafsa: Stack:
Stores selected course sections, push and pop operations, LIFO structure
Backtracking:
Recursively explores course combos, rejects invalid selections, O(nxk^n)
Sockets:
Sends preferences to server, exchanges data using JSON, returns personalized schedules
Concurrency:
Threaded client handling, independent scheduling requests, supports multiple clients

Mirah: 
Algorithm + Data Structure
Greedy strategy
First-In-First-Out
Finds the best choice, does not go back to reconsider.
Double-ended queue, O(1), in case study time per course requires more time.
Sockets + Concurrency
Server-side handler “STUDY_PLAN”
Request from student, creates a study time period, send it back to student
Multiple threads will run assuming multiple students are using the application.
Planning is done separately to not slow down other threads
“plans_made” is global, “plans_lock” allow for correct output

David: I made a schedule manager that will give you the ability to undo and redo the previous calendar and then load the previously saved calendar so the user will have more control over their work
