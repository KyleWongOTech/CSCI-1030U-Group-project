# CSCI-1030U-Group-project
Group project 

The point of the program is to help students with course selection. The program which already contains the list of courses will take inputs from users on what classes they need and what times they would not like to have classes and then create the best schedule possible with the set conditions given.


course_maker function: it takes in a 2D list of the course class and a 1D list of the course class as parameters. It will then check the first column of the 2D array, and if the start time for the course in the x element of the 1D list, it will move on. Then it will see where the end time is for the class it then sorts through the first list in the 2D list which contains all the days and checks to see which day aligns with the class days and if the time slot desired in that day is empty. If both conditions are true it will then add the class name to the 2D list starting from the start time to the end time which was tracked in the for loops earlier. At the end, it checks to see if it added any courses; if it did not, it turns the ‘available’ variable to false, and the second loop breaks early. The second loop is the same as the first, but it’s made for the second class of the week, and its method of detecting if the class time doesn't work is a little bit different. If the second check does not work, it removes all occurrences of the name of the class.

print_preferences(): uses user_pref to make a summary of user's input preferred times per day. loops over days and preference and prints.

print_calendar(): uses get_column_width to create bordering lines for the terminal user interface. loops over each row and prints it in the calendar for better spacing.

print_course_summary(): takes the calendar and loops over the columns to make a dictionary of courses which is separated by day and loops over the dictionary to print it.

get_column_width(): uses 2D calendar array to loop over each cell and finds the max length within the cell. benchmark to create each cell for print_calendar().


#Milestone 2

Kyle's planned contribution: Implement the afternoon/evening preference, have the program add needed labs and/or tutorials when adding a lecture. Making it possible to save a calendar in a file and access it later using a name. Add command lines to add new courses.
Hafsa: schedule preference with JSON save and load, min break is user customized, schedule priority feature 
Mirah: CalendarView class created for a window visual of the created schedule. Command-line argument to export into a csv file. 

#Milestone 3

Kyle: Create a server to store the data of the calendar, improve how course_maker() works using data strucutres and algorithm strategy, use asyn with the server to reduce lag
Hafsa: add an option to generate a schedule with preferences suing stack and recursive backtracking. Student prefernces are sent to the threaded server through sockets 
Mirah: Feature to add study times per class. Concurrency used for adding the study times in window. Server lines up all the classes with greedy to fill free blocks for study session.