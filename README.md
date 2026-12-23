# College Library Management System

A desktop-based Library Management System developed using **Python,
PyQt5, and SQLite**. The application provides separate access for
administrators, librarians, faculty members, and students, and helps
manage books, user registrations, book requests, issuing, returns,
fines, and issue history.

## Features

### User accounts and access

-   Registration for Librarians, Faculty, and Students.
-   Login based on user type.
-   New registrations remain pending until approved by an administrator.
-   Administrator can approve or reject registration requests.
-   Approved users can access the features available in their dashboard.

### Administrator

-   Review pending user registrations.
-   Approve or reject registration requests.
-   Add, view, update, and delete book records.
-   View approved users.
-   Manage library operations through the admin dashboard.

### Librarian

-   Manage registration requests.
-   Review and approve or reject book requests.
-   Browse available books.
-   View currently issued books.
-   View complete issue and return history.
-   View fine details and mark eligible fines as paid.
-   Manage users.

### Faculty and Students

-   Register and log in after approval.
-   Browse the book collection.
-   Request available books.
-   View their currently issued books and due dates.

### Book and fine management

-   Store book title, author, ISBN, publication, category, price, total
    quantity, and available quantity.
-   Prevent duplicate ISBN entries.
-   Issue books after an approved request.
-   Set a standard loan period of **14 days**.
-   Calculate overdue fines at **₹5 per day** when a book is returned
    late.
-   Record return date, fine amount, and fine payment status.
-   Maintain a complete issue history.

## Technology Stack

  Component                Technology
  ------------------------ --------------------------
  Programming language     Python
  Desktop GUI              PyQt5
  Database                 SQLite
  Date and time handling   Python `datetime` module
  Database connectivity    Python `sqlite3` module

## Project Structure

Keep the application files together in one project folder. The main
Python source file is the file containing the supplied Library
Management System code.

``` text
Library-Management-System/
│
├── maincode.py                    # Main application source file
├── library_management.db          # Created automatically on first run
├── engineering_college_library.jpg # Optional background image used by the GUI
└── README.md                      # Project documentation
```

> If your Python source file has a different name, use that filename in
> the run command below. The background image is referenced by the
> application as `engineering_college_library.jpg`; place the image in
> the same folder if you want it to appear.

## Requirements

-   Python 3 installed on your computer.
-   PyQt5.
-   No separate SQLite installation is normally required because Python
    includes the `sqlite3` module.

## Installation and Setup

### 1. Check Python

Open Command Prompt or the VS Code terminal and run:

``` bash
python --version
```

### 2. Install PyQt5

``` bash
python -m pip install PyQt5
```

If `python` is not recognized on Windows, try:

``` bash
py -m pip install PyQt5
```

### 3. Open the project folder

Open the folder containing the Python source file in VS Code, or
navigate to it in Command Prompt:

``` bash
cd path\to\Library-Management-System
```

### 4. Run the application

If the source file is named `maincode.py`, run:

``` bash
python maincode.py
```

On Windows, you can also use:

``` bash
py maincode.py
```

The application initializes the SQLite database and creates the required
tables automatically when it starts for the first time.

## Default Administrator Login

The application source creates this default administrator account if it
does not already exist:

  Field       Default value
  ----------- ---------------
  User type   Admin
  Username    `admin`
  Password    `admin123`

Use the Admin option on the login screen to sign in.

**Important:** These are default credentials defined in the source code.
Change the default password and improve password storage before using
the application with real users or sensitive information. The current
implementation stores passwords as plain text and is intended as an
academic/demo project.

## How to Use

1.  Start the application.
2.  Choose **Register** to create a Librarian, Faculty, or Student
    account.
3.  Sign in as Admin using the default credentials.
4.  Open **Manage Requests** and approve or reject new registrations.
5.  Add books through **Manage Books**.
6.  Users whose accounts have been approved can log in.
7.  Browse the catalogue and submit a request for an available book.
8.  The librarian can review the request and approve or reject it.
9.  When a request is approved, the book is issued and its available
    quantity decreases.
10. When the book is returned, its available quantity increases and any
    overdue fine is recorded.
11. The librarian can check the complete issue history and update fine
    payment status.

## Database Overview

The application creates the following SQLite tables:

  -----------------------------------------------------------------------
  Table                               Purpose
  ----------------------------------- -----------------------------------
  `librarian`                         Librarian accounts and approval
                                      status

  `teacher`                           Faculty accounts and approval
                                      status

  `student`                           Student accounts and approval
                                      status

  `books`                             Book details, total quantity, and
                                      available quantity

  `book_requests`                     Requests submitted by users and
                                      their statuses

  `issued_books`                      Issue dates, due dates, returns,
                                      fines, and issue history
  -----------------------------------------------------------------------

The database file is named `library_management.db` and is created in the
application's current working directory.

## Business Rules

-   New user accounts have a pending status until approved.
-   A user with a pending or rejected account cannot log in.
-   A book request can be submitted only when copies are available.
-   An approved book request creates an issue record.
-   The due date is 14 days after the issue date.
-   The overdue fine is ₹5 per day, calculated when the book is
    returned.
-   Returned books are retained in the issue history.

## Troubleshooting

**Error: `ModuleNotFoundError: No module named 'PyQt5'`**

Install PyQt5 using:

``` bash
python -m pip install PyQt5
```

Make sure you install it in the same Python environment used to run the
application.

**The background image is not visible**

Check that `engineering_college_library.jpg` exists in the same folder
from which the application is running. The application can still be
started without this optional image.

**Database or records are not appearing**

Run the application from the project folder and check that the program
has permission to create and modify `library_management.db`. Avoid
deleting this file if you want to keep existing records.

## Limitations and Security Notes

-   This is a local desktop application using an SQLite database; it is
    not a networked multi-branch library service.
-   Passwords are stored as plain text in the current implementation.
    Use secure password hashing before any real-world deployment.
-   The default administrator credentials are present in the source code
    and should be changed.
-   Back up `library_management.db` regularly to protect stored records.
-   The fine is calculated at the time of return using the application's
    local system date.

## Future Enhancements

-   Secure password hashing and password reset.
-   Search and filter books by title, author, ISBN, or category.
-   Reports and export to PDF/Excel.
-   Database backup and restore options.
-   Stronger input validation and role-based access restrictions.
-   Automated tests and improved error handling.

## Author

**Project:** College Library Management System\
**Institution:** L.S.P. Government College of Engineering, Ratnagiri\
**Purpose:** Academic project

------------------------------------------------------------------------

*This README describes the Python/PyQt5/SQLite implementation provided
with the project source code.*
