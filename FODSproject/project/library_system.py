"""
Library Resource Management System
A simple console-based system for managing books, members and loans
in a library. Written in a beginner-friendly style.

Data is stored in four plain text files:
    books.txt      -> ISBN|Title|Author|Genre|Available(Y/N)
    members.txt    -> Username|Full Name|Role(Librarian/Student)
    passwords.txt  -> Username|Password
    loans.txt      -> ISBN|Username|BorrowDate|DueDate

Concepts demonstrated:
    - Classes and inheritance (OOP)
    - Exception handling for invalid input
    - Functions for modularity
"""

# Import os module to work with files
import os

# Import date and time classes
from datetime import datetime, timedelta

# File names used in the program
BOOKS_FILE = "books.txt"
MEMBERS_FILE = "members.txt"
PASSWORDS_FILE = "passwords.txt"
LOANS_FILE = "loans.txt"

# Date format used throughout the program
DATE_FORMAT = "%Y-%m-%d"

# Number of days a book can be borrowed
LOAN_PERIOD_DAYS = 14

#Book class stores information about a single book.
# Every book object will have its own ISBN, title, author, genre and availability status.
class Book:

    # Constructor method
    # It runs automatically whenever a new Book object is created.
    def __init__(self, isbn, title, author, genre, available=True):

        # Store book ISBN
        self.isbn = isbn

        # Store book title
        self.title = title

        # Store author name
        self.author = author

        # Store book genre
        self.genre = genre

        # Store availability status
        # True = Available
        # False = Borrowed
        self.available = available

    # Convert the book object into one line of text
    # This line will later be saved into books.txt
    def to_line(self):

        # Convert True/False into Y/N
        status = "Y" if self.available else "N"

        # Return the formatted string
        return f"{self.isbn}|{self.title}|{self.author}|{self.genre}|{status}"

    # This method decides how the object is displayed when we use print(book)
    def __str__(self):

        # Display availability in readable form
        status = "Available" if self.available else "On loan"

        # Return complete book details
        return f"{self.isbn} - '{self.title}' by {self.author} ({self.genre}) [{status}]"

#class person is the parent (base) class.
# Librarian and Student will inherit from this class.
class Person:

    # Constructor for Person class
    def __init__(self, username, name, role):

        # Store username
        self.username = username

        # Store person's full name
        self.name = name

        # Store role Example: Librarian or Student
        self.role = role

    # Display person's information
    def __str__(self):

        # Example:John Smith (Student)
        return f"{self.name} ({self.role})"

# class librarian inherits everything from Person class.It also has extra features like adding/removing books.
class Librarian(Person):

    # Constructor
    def __init__(self, username, name):

        # Call the constructor of Person class
        # Role is automatically set to Librarian
        super().__init__(username, name, "Librarian")

    # Add a new book into the library
    def add_book(self, library, book):

        # Call Library class function
        library.add_book(book)

        # Show success message
        print(f"Book '{book.title}' added successfully.")

    # Remove a book using ISBN
    def remove_book(self, library, isbn):

        # Call Library class function
        library.remove_book(isbn)

    # Generate overdue book report
    def generate_overdue_report(self, library):

        # Return list of overdue books
        return library.get_overdue_loans()


# class studentalso inherits from Person.
# Students can search, borrow and return books.
class Student(Person):

    # Constructor
    def __init__(self, username, name):

        # Call Person constructor
        # Role is automatically Student
        super().__init__(username, name, "Student")

    # Search books by title, author or genre
    def search_books(self, library, keyword):

        # Call Library search function
        return library.search_books(keyword)

    # View all books borrowed by this student
    def view_my_loans(self, library):

        # Return student's loan records
        return library.get_loans_for_member(self.username)

# class library is the main part of the program. It manages books, members, passwords and loan records.
class Library:

    # Constructor
    # This runs automatically when a Library object is created.
    def __init__(self):

        # Store all Book objects in a list
        self.books = []

        # Store all members in a dictionary
        self.members = {}

        # Store usernames and passwords
        self.passwords = {}

        # Store all loan records
        # Each loan is stored as a dictionary
        self.loans = []

        # Load all existing data from text files
        self.load_all_data()

    # Load all data from files.This function calls all loading functions one by one.
    def load_all_data(self):
        self.load_books()
        self.load_members()
        self.load_passwords()
        self.load_loans()

    # Load books from books.txt
    def load_books(self):

        # Clear old book data
        self.books = []

        # If books.txt does not exist, stop the function
        if not os.path.exists(BOOKS_FILE):
            return

        try:

            # Open file in read mode
            with open(BOOKS_FILE, "r") as f:

                # Read one line at a time
                for line in f:

                    # Remove extra spaces and new line character
                    line = line.strip()

                    # Skip empty lines
                    if not line:
                        continue

                    # Split the data using |
                    parts = line.split("|")

                    # Skip incorrect records
                    if len(parts) != 5:
                        continue

                    # Store each value in variables
                    isbn, title, author, genre, status = parts

                    # Create Book object and add it to the list
                    self.books.append(
                        Book(
                            isbn,
                            title,
                            author,
                            genre,
                            status == "Y"
                        )
                    )

        # Handle file reading errors
        except IOError as e:
            print(f"Error reading {BOOKS_FILE}: {e}")

    # Load members from members.txt
    def load_members(self):

        # Clear previous member data
        self.members = {}

        # Stop if file does not exist
        if not os.path.exists(MEMBERS_FILE):
            return

        try:

            # Open members file
            with open(MEMBERS_FILE, "r") as f:

                # Read every line
                for line in f:

                    # Remove extra spaces
                    line = line.strip()

                    # Ignore blank lines
                    if not line:
                        continue

                    # Split data using |
                    parts = line.split("|")

                    # Ignore invalid records
                    if len(parts) != 3:
                        continue

                    # Store values in variables
                    username, name, role = parts

                    # Create the correct object depending on role
                    if role == "Librarian":

                        # Store Librarian object
                        self.members[username] = Librarian(username, name)

                    else:

                        # Store Student object
                        self.members[username] = Student(username, name)

        # Handle file errors
        except IOError as e:
            print(f"Error reading {MEMBERS_FILE}: {e}")

    # Load passwords from passwords.txt
    def load_passwords(self):

        # Clear previous passwords
        self.passwords = {}

        # Stop if file is missing
        if not os.path.exists(PASSWORDS_FILE):
            return

        try:

            # Open password file
            with open(PASSWORDS_FILE, "r") as f:

                # Read line by line
                for line in f:

                    # Remove extra spaces
                    line = line.strip()

                    # Ignore blank lines
                    if not line:
                        continue

                    # Split username and password
                    parts = line.split("|")

                    # Ignore invalid data
                    if len(parts) != 2:
                        continue

                    # Store values
                    username, password = parts

                    # Save into dictionary
                    self.passwords[username] = password

        # Handle file errors
        except IOError as e:
            print(f"Error reading {PASSWORDS_FILE}: {e}")

    # Load loan records from loans.txt
    def load_loans(self):

        # Clear old loan records
        self.loans = []

        # Stop if file does not exist
        if not os.path.exists(LOANS_FILE):
            return

        try:

            # Open loan file
            with open(LOANS_FILE, "r") as f:

                # Read every line
                for line in f:

                    # Remove spaces and new lines
                    line = line.strip()

                    # Ignore blank lines
                    if not line:
                        continue

                    # Split data using |
                    parts = line.split("|")

                    # Ignore invalid records
                    if len(parts) != 4:
                        continue

                    # Store values
                    isbn, username, borrow_date, due_date = parts

                    # Save loan information as a dictionary
                    self.loans.append({
                        "isbn": isbn,
                        "username": username,
                        "borrow_date": borrow_date,
                        "due_date": due_date,
                    })

        # Handle file errors
        except IOError as e:
            print(f"Error reading {LOANS_FILE}: {e}")

    # Save all books into books.txt
    def save_books(self):

        # Open file in write mode
        with open(BOOKS_FILE, "w") as f:

            # Write every book into the file
            for book in self.books:
                f.write(book.to_line() + "\n")

    # Save all members into members.txt
    def save_members(self):

        # Open file in write mode
        with open(MEMBERS_FILE, "w") as f:

            # Write every member
            for member in self.members.values():
                f.write(
                    f"{member.username}|{member.name}|{member.role}\n"
                )

    # Save all passwords into passwords.txt
    def save_passwords(self):

        # Open file in write mode
        with open(PASSWORDS_FILE, "w") as f:

            # Write username and password
            for username, password in self.passwords.items():
                f.write(f"{username}|{password}\n")

    # Save all loan records into loans.txt

    def save_loans(self):

        # Open file in write mode
        with open(LOANS_FILE, "w") as f:

            # Write every loan record
            for loan in self.loans:
                f.write(
                    f"{loan['isbn']}|"
                    f"{loan['username']}|"
                    f"{loan['borrow_date']}|"
                    f"{loan['due_date']}\n"
                )

    # Find a book using its ISBN number
    # Returns the Book object if found, otherwise returns None
    def find_book(self, isbn):

        # Check every book in the list
        for book in self.books:

            # Compare ISBN numbers
            if book.isbn == isbn:

                # Return the matching book
                return book

        # Return None if no matching book exists
        return None

    # Add a new book to the library
    def add_book(self, book):

        # Check if the ISBN already exists
        if self.find_book(book.isbn) is not None:
            raise ValueError(f"A book with ISBN {book.isbn} already exists.")

        # Add the new book to the list
        self.books.append(book)

        # Save updated book list to file
        self.save_books()

    # Remove a book from the library
    # A book can only be removed if it is available.
    def remove_book(self, isbn):

        # Search for the book
        book = self.find_book(isbn)

        # Book not found
        if book is None:
            raise ValueError(f"No book found with ISBN {isbn}.")

        # Don't allow removal if someone borrowed it
        if not book.available:
            raise ValueError("Cannot remove a book that is currently on loan.")

        # Remove book from list
        self.books.remove(book)

        # Save updated list
        self.save_books()

        # Display success message
        print(f"Book '{book.title}' removed successfully.")


    # Search books by title, author or genre
    # Returns a list of matching books
    def search_books(self, keyword):

        # Convert keyword to lowercase
        # This makes searching case-insensitive.
        keyword = keyword.lower()

        # Return every matching book
        return [
            b for b in self.books
            if keyword in b.title.lower()
            or keyword in b.author.lower()
            or keyword in b.genre.lower()
        ]


    # Register a new library member
    def register_member(self, username, name, role, password):

        # Check if username already exists
        if username in self.members:
            raise ValueError(f"Username '{username}' is already taken.")

        # Create correct object according to role
        if role == "Librarian":

            # Create librarian object
            self.members[username] = Librarian(username, name)

        else:

            # Create student object
            self.members[username] = Student(username, name)

        # Save password
        self.passwords[username] = password

        # Save all updated information
        self.save_members()
        self.save_passwords()

    # Update member's name
    def update_member_name(self, username, new_name):

        # Check if member exists
        if username not in self.members:
            raise ValueError("Member not found.")

        # Update name
        self.members[username].name = new_name

        # Save updated member data
        self.save_members()


    # Check login username and password
    # Returns the logged-in user object
    def authenticate(self, username, password):

        # Username does not exist
        if username not in self.passwords:
            raise ValueError("Username not found.")

        # Password is incorrect
        if self.passwords[username] != password:
            raise ValueError("Incorrect password.")

        # Login successful
        return self.members[username]


    # Borrow a book
    def borrow_book(self, isbn, username):

        # Search for the book
        book = self.find_book(isbn)

        # Book not found
        if book is None:
            raise ValueError(f"No book found with ISBN {isbn}.")

        # Book already borrowed
        if not book.available:
            raise ValueError(f"'{book.title}' is currently unavailable.")

        # Get today's date
        borrow_date = datetime.now()

        # Calculate due date
        due_date = borrow_date + timedelta(days=LOAN_PERIOD_DAYS)

        # Mark the book as unavailable
        book.available = False

        # Add new loan record
        self.loans.append({
            "isbn": isbn,
            "username": username,
            "borrow_date": borrow_date.strftime(DATE_FORMAT),
            "due_date": due_date.strftime(DATE_FORMAT),
        })

        # Save updated data
        self.save_books()
        self.save_loans()

        # Display success message
        print(
            f"'{book.title}' borrowed. "
            f"Due back on {due_date.strftime(DATE_FORMAT)}."
        )


    # Return a borrowed book
    def return_book(self, isbn, username):

        # Initially assume loan is not found
        loan = None

        # Search loan records
        for l in self.loans:

            # Check ISBN and username
            if l["isbn"] == isbn and l["username"] == username:

                # Store matching loan
                loan = l
                break

        # No matching loan found
        if loan is None:
            raise ValueError("No matching loan record found.")

        # Find the book object
        book = self.find_book(isbn)

        # Mark the book as available again
        if book is not None:
            book.available = True

        # Remove loan record
        self.loans.remove(loan)

        # Save updated files
        self.save_books()
        self.save_loans()

        # Display success message
        print(f"Book with ISBN {isbn} returned. Thank you!")


    # Return all loan records of one member
    def get_loans_for_member(self, username):

        # Return only loans belonging to this user
        return [
            loan
            for loan in self.loans
            if loan["username"] == username
        ]


    # Find all overdue books
    # Returns a list of overdue loan records
    def get_overdue_loans(self):

        # Get today's date
        today = datetime.now()

        # Empty list to store overdue books
        overdue = []

        # Check every loan
        for loan in self.loans:

            # Convert due date string into date object
            due_date = datetime.strptime(
                loan["due_date"],
                DATE_FORMAT
            )

            # Check if due date has passed
            if due_date < today:

                # Add overdue loan to the list
                overdue.append(loan)

        # Return all overdue loans
        return overdue

# Helper Functions.These functions help the program perform common tasks.
# They are kept outside the classes so the menu code is easier to read.
# Create sample data if the text files do not exist
# This allows the program to run for the first time without manually
# creating all the required files.
def create_sample_data_if_missing():

    # Check if books file exists
    if not os.path.exists(BOOKS_FILE):

        # Create books file and write sample book records
        with open(BOOKS_FILE, "w") as f:
            f.write("978-0132350884|Clean Code|Robert C. Martin|Software Engineering|Y\n")
            f.write("978-0201633610|Design Patterns|Erich Gamma|Software Engineering|Y\n")
            f.write("978-0439708180|Harry Potter and the Sorcerer's Stone|J.K. Rowling|Fantasy|Y\n")
            f.write("978-0261103573|The Hobbit|J.R.R. Tolkien|Fantasy|N\n")
            f.write("978-0141439518|Pride and Prejudice|Jane Austen|Romance|Y\n")

    # Check if members file exists
    if not os.path.exists(MEMBERS_FILE):

        # Create members file
        with open(MEMBERS_FILE, "w") as f:
            f.write("admin|Alice Admin|Librarian\n")
            f.write("jsmith|John Smith|Student\n")

    # Check if password file exists
    if not os.path.exists(PASSWORDS_FILE):

        # Create password file
        with open(PASSWORDS_FILE, "w") as f:
            f.write("admin|admin123\n")
            f.write("jsmith|password1\n")

    # Check if loan file exists
    if not os.path.exists(LOANS_FILE):

        # Create loan file with one sample overdue record
        with open(LOANS_FILE, "w") as f:
            f.write("978-0261103573|jsmith|2026-06-20|2026-07-04\n")


# Get Integer Input
# This function keeps asking until the user enters a valid number.
def get_int_input(prompt):

    # Infinite loop
    while True:

        try:
            # Convert user input into integer
            return int(input(prompt))

        except ValueError:
            # Display error if input is not a number
            print("Please enter a valid number.")


# Librarian Menu
# Displays all options available for librarians.
def librarian_menu(library, librarian):

    # Repeat until librarian chooses to log out
    while True:

        # Display menu
        print(f"\n--- Librarian Menu ({librarian.name}) ---")
        print("1. Add a book")
        print("2. Remove a book")
        print("3. View all books")
        print("4. Update a member's name")
        print("5. Overdue report")
        print("6. Borrowing analytics (bonus)")
        print("0. Log out")

        # Get menu choice
        choice = get_int_input("Choose an option: ")

        try:

            # ---------------- Add Book ----------------
            if choice == 1:

                # Get book information
                isbn = input("ISBN: ")
                title = input("Title: ")
                author = input("Author: ")
                genre = input("Genre: ")

                # Create Book object and add it
                librarian.add_book(
                    library,
                    Book(isbn, title, author, genre, True)
                )

            # ---------------- Remove Book ----------------
            elif choice == 2:

                # Ask for ISBN
                isbn = input("ISBN of book to remove: ")

                # Remove book
                librarian.remove_book(library, isbn)

            # ---------------- View All Books ----------------
            elif choice == 3:

                # Check if library has books
                if not library.books:
                    print("No books in the library yet.")

                # Display every book
                for book in library.books:
                    print(book)

            # ---------------- Update Member ----------------
            elif choice == 4:

                # Ask username
                username = input("Username of member: ")

                # Ask new name
                new_name = input("New name: ")

                # Update member name
                library.update_member_name(username, new_name)

                print("Member updated.")

            # ---------------- Overdue Report ----------------
            elif choice == 5:

                # Get overdue loan records
                overdue = librarian.generate_overdue_report(library)

                # Check if list is empty
                if not overdue:
                    print("No overdue books. Nice!")

                # Display overdue books
                for loan in overdue:

                    # Find corresponding book
                    book = library.find_book(loan["isbn"])

                    # Display title if found
                    title = book.title if book else loan["isbn"]

                    print(
                        f"'{title}' borrowed by "
                        f"{loan['username']} - due {loan['due_date']}"
                    )

            # ---------------- Analytics ----------------
            elif choice == 6:

                # Generate borrowing chart
                show_borrowing_analytics(library)

            # ---------------- Logout ----------------
            elif choice == 0:

                print("Logging out...")

                # Exit menu loop
                break

            # Invalid option
            else:
                print("Invalid option, try again.")

        # Handle ValueError exceptions
        except ValueError as e:

            print(f"Error: {e}")


# Student Menu
# Displays all options available for students.
def student_menu(library, student):

    # Keep showing menu until logout
    while True:

        print(f"\n--- Student Menu ({student.name}) ---")
        print("1. Search for a book")
        print("2. View my current loans")
        print("3. Borrow a book")
        print("4. Return a book")
        print("5. Update my profile")
        print("0. Log out")

        # Read user's choice
        choice = get_int_input("Choose an option: ")

        try:

            # ---------------- Search Book ----------------
            if choice == 1:

                # Get keyword
                keyword = input(
                    "Enter a title, author or genre to search: "
                )

                # Search books
                results = student.search_books(
                    library,
                    keyword
                )

                # No matching books
                if not results:
                    print("No books matched your search.")

                # Display matching books
                for book in results:
                    print(book)

            # ---------------- View Loans ----------------
            elif choice == 2:

                # Get student's loans
                my_loans = student.view_my_loans(library)

                # No loans found
                if not my_loans:
                    print("You have no books on loan.")

                # Display all loans
                for loan in my_loans:

                    # Find book object
                    book = library.find_book(loan["isbn"])

                    # Get title
                    title = book.title if book else loan["isbn"]

                    print(
                        f"'{title}' - due back {loan['due_date']}"
                    )

            # ---------------- Borrow Book ----------------
            elif choice == 3:

                # Ask ISBN
                isbn = input(
                    "Enter the ISBN of the book to borrow: "
                )

                # Borrow selected book
                library.borrow_book(
                    isbn,
                    student.username
                )

            # ---------------- Return Book ----------------
            elif choice == 4:

                # Ask ISBN
                isbn = input(
                    "Enter the ISBN of the book to return: "
                )

                # Return selected book
                library.return_book(
                    isbn,
                    student.username
                )

            # ---------------- Update Profile ----------------
            elif choice == 5:

                # Ask new name
                new_name = input("Enter your new name: ")

                # Update member information
                library.update_member_name(
                    student.username,
                    new_name
                )

                # Update current student object
                student.name = new_name

                print("Profile updated.")

            # ---------------- Logout ----------------
            elif choice == 0:

                print("Logging out...")

                # Exit menu
                break

            # Invalid choice
            else:
                print("Invalid option, try again.")

        # Handle errors generated inside Library methods
        except ValueError as e:

            print(f"Error: {e}")


# Borrowing Analytics
# This function creates a graph showing the most borrowed book genres.
# It also checks if any member has multiple overdue books.
def show_borrowing_analytics(library):

    # Try to import matplotlib library
    # If it is not installed, the program will display an error message.
    try:
        import matplotlib

        # Use Agg backend so the graph is saved as an image
        # instead of opening a window.
        matplotlib.use("Agg")

        # Import pyplot module for creating charts
        import matplotlib.pyplot as plt

    # Run this block if matplotlib is not installed
    except ImportError:
        print("matplotlib is not installed, so charts cannot be shown.")
        return

    # Dictionary to store number of loans for each genre
    genre_counts = {}

    # Go through every loan record
    for loan in library.loans:

        # Find the book using its ISBN
        book = library.find_book(loan["isbn"])

        # Continue only if the book exists
        if book:

            # Count how many books belong to each genre
            genre_counts[book.genre] = genre_counts.get(book.genre, 0) + 1

    # If there is no loan data, stop the function
    if not genre_counts:
        print("Not enough loan data yet to build a chart.")
        return

    # Create two separate lists for graph
    genres = list(genre_counts.keys())
    counts = list(genre_counts.values())

    # Create a new graph
    plt.figure(figsize=(6, 4))

    # Draw a bar chart
    plt.bar(genres, counts, color="steelblue")

    # Add graph title
    plt.title("Most Popular Genres (by current loans)")

    # Add x-axis label
    plt.xlabel("Genre")

    # Add y-axis label
    plt.ylabel("Number of loans")

    # Adjust spacing automatically
    plt.tight_layout()

    # Save graph as PNG image
    plt.savefig("borrowing_trends.png")

    # Close the graph to free memory
    plt.close()

    print("Chart saved as 'borrowing_trends.png'.")

    # Check members who have overdue books

    # Get list of overdue loans
    overdue = library.get_overdue_loans()

    # Dictionary to count overdue books for each user
    overdue_counts = {}

    # Count overdue books
    for loan in overdue:

        username = loan["username"]

        overdue_counts[username] = overdue_counts.get(username, 0) + 1

    # Display warning for users having 2 or more overdue books
    for username, count in overdue_counts.items():

        if count >= 2:
            print(f"ALERT: {username} has {count} overdue books!")

    # If nobody has overdue books
    if not overdue_counts:
        print("No members currently have overdue books.")


# Main Function
# This is the starting point of the program.
def main():

    # Create sample files if they do not already exist
    create_sample_data_if_missing()

    # Create Library object
    library = Library()

    # Display welcome message
    print("=====================================")
    print(" Welcome to the Library Resource System")
    print("=====================================")

    # Keep showing the main menu until user exits
    while True:

        print("\n1. Log in")
        print("2. Register as a new student")
        print("0. Exit")

        # Get user's menu choice
        choice = get_int_input("Choose an option: ")

        # ---------------- Login ----------------
        if choice == 1:

            # Ask for username
            username = input("Username: ")

            # Ask for password
            password = input("Password: ")

            try:

                # Check username and password
                person = library.authenticate(username, password)

                print(f"Welcome, {person.name}!")

                # Check whether user is a Librarian
                if isinstance(person, Librarian):

                    # Open librarian menu
                    librarian_menu(library, person)

                # Check whether user is a Student
                elif isinstance(person, Student):

                    # Open student menu
                    student_menu(library, person)

            # Display login error
            except ValueError as e:
                print(f"Login failed: {e}")

        # ---------------- Register ----------------
        elif choice == 2:

            # Get new username
            username = input("Choose a username: ")

            # Get full name
            name = input("Your full name: ")

            # Get password
            password = input("Choose a password: ")

            try:

                # Register new student
                library.register_member(
                    username,
                    name,
                    "Student",
                    password
                )

                print("Registration successful. You can now log in.")

            # Display registration error
            except ValueError as e:
                print(f"Registration failed: {e}")

        # ---------------- Exit ----------------
        elif choice == 0:

            print("Goodbye!")

            # Exit the program
            break

        # Invalid menu choice
        else:
            print("Invalid option, try again.")


# Program Entry Point
# This code runs only when this file is executed directly.
# It prevents main() from running if this file is imported into another
# Python program.
if __name__ == "__main__":

    # Start the program
    main()