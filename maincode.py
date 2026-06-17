 # Complete Library Management System with View History Feature
# All Functions Working - No Errors
# Updated: November 20, 2024

import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QLabel, QPushButton,
    QVBoxLayout, QWidget, QFrame, QGraphicsDropShadowEffect,
    QLineEdit, QTableWidget, QTableWidgetItem, QHBoxLayout,
    QHeaderView, QDialog, QMessageBox, QGridLayout
)
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtCore import Qt
import sqlite3
import os
from datetime import datetime, timedelta

# ========================================
# DATABASE SETUP
# ========================================

DB_FILE = "library_management.db"

def setup_database():
    """Initialize the database with all required tables."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Librarian table
    c.execute("""
        CREATE TABLE IF NOT EXISTS librarian (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            employee_id TEXT NOT NULL,
            status TEXT DEFAULT 'pending'
        )
    """)
    
    # Teacher table
    c.execute("""
        CREATE TABLE IF NOT EXISTS teacher (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            faculty_id TEXT NOT NULL,
            status TEXT DEFAULT 'pending'
        )
    """)
    
    # Student table
    c.execute("""
        CREATE TABLE IF NOT EXISTS student (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            student_id TEXT NOT NULL,
            status TEXT DEFAULT 'pending'
        )
    """)
    
    # Books table
    c.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            isbn TEXT UNIQUE NOT NULL,
            publications TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            available INTEGER NOT NULL
        )
    """)
    
    # Book requests table
    c.execute("""
        CREATE TABLE IF NOT EXISTS book_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_type TEXT NOT NULL,
            username TEXT NOT NULL,
            book_id INTEGER NOT NULL,
            book_title TEXT NOT NULL,
            request_date TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            FOREIGN KEY (book_id) REFERENCES books(id)
        )
    """)
    
    # Issued books table - UPDATED with fine columns
    c.execute("""
        CREATE TABLE IF NOT EXISTS issued_books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_type TEXT NOT NULL,
            username TEXT NOT NULL,
            book_id INTEGER NOT NULL,
            book_title TEXT NOT NULL,
            isbn TEXT,
            issue_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            return_date TEXT,
            status TEXT DEFAULT 'issued',
            fine REAL DEFAULT 0.0,
            fine_status TEXT DEFAULT 'none',
            FOREIGN KEY (book_id) REFERENCES books(id)
        )
    """)
    
    conn.commit()
    
    # Create default admin
    c.execute("SELECT * FROM librarian WHERE username='admin'")
    if not c.fetchone():
        c.execute("""
            INSERT INTO librarian (full_name, username, password, email, phone, employee_id, status)
            VALUES ('Admin', 'admin', 'admin123', 'admin@library.com', '0000000000', 'ADMIN001', 'approved')
        """)
        conn.commit()
    
    conn.close()

def register_user(table, full_name, username, password, email, phone, extra_id):
    """Register a new user."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        id_col = 'employee_id' if table == 'librarian' else 'faculty_id' if table == 'teacher' else 'student_id'
        c.execute(f"""
            INSERT INTO {table} (full_name, username, password, email, phone, {id_col}, status)
            VALUES (?, ?, ?, ?, ?, ?, 'pending')
        """, (full_name, username, password, email, phone, extra_id))
        conn.commit() 
        conn.close()
        return True, "Registration successful! Wait for admin approval."
    except sqlite3.IntegrityError:
        return False, "Username already exists!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def login_user(table, username, password):
    """Authenticate user login."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute(f"SELECT * FROM {table} WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()
        if user:
            if user[7] == 'pending':
                return False, "Your account is pending admin approval."
            elif user[7] == 'rejected':
                return False, "Your account has been rejected."
            return True, user
        return False, "Invalid username or password!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def fetch_pending_users():
    """Fetch all pending users."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    users = []
    for table in ['librarian', 'teacher', 'student']:
        c.execute(f"SELECT id, full_name, username, email, phone, status, '{table}' as user_type FROM {table} WHERE status='pending'")
        users.extend(c.fetchall())
    conn.close()
    return users

def fetch_pending_nonlibrarian_users():
    """Fetch pending student and faculty only."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    users = []
    for table in ['teacher', 'student']:
        c.execute(f"SELECT id, full_name, username, email, phone, status, '{table}' as user_type FROM {table} WHERE status='pending'")
        users.extend(c.fetchall())
    conn.close()
    return users

def fetch_approved_nonlibrarian_users():
    """Fetch approved student and faculty only."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    users = []
    for table in ['teacher', 'student']:
        c.execute(f"SELECT id, full_name, username, email, phone, status, '{table}' as user_type FROM {table} WHERE status='approved'")
        users.extend(c.fetchall())
    conn.close()
    return users

def update_user_status(user_type, user_id, status):
    """Approve or reject user."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute(f"UPDATE {user_type} SET status=? WHERE id=?", (status, user_id))
        conn.commit()
        conn.close()
        return True, f"User {status} successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def delete_user(user_type, user_id):
    """Delete a user."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute(f"DELETE FROM {user_type} WHERE id=?", (user_id,))
        conn.commit()
        conn.close()
        return True, "User deleted successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def fetch_all_books():
    """Fetch all books."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM books")
    books = c.fetchall()
    conn.close()
    return books

def add_book(title, author, isbn, publications, category, price, quantity):
    """Add a new book."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("""
            INSERT INTO books (title, author, isbn, publications, category, price, quantity, available)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (title, author, isbn, publications, category, price, quantity, quantity))
        conn.commit()
        conn.close()
        return True, "Book added successfully!"
    except sqlite3.IntegrityError:
        return False, "ISBN already exists!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def update_book(book_id, title, author, isbn, publications, category, price, quantity):
    """Update book details."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT quantity, available FROM books WHERE id=?", (book_id,))
        result = c.fetchone()
        if result:
            old_qty, old_avail = result
            diff = quantity - old_qty
            new_avail = max(0, old_avail + diff)
        else:
            new_avail = quantity
        c.execute("""
            UPDATE books SET title=?, author=?, isbn=?, publications=?, category=?, price=?, quantity=?, available=?
            WHERE id=?
        """, (title, author, isbn, publications, category, price, quantity, new_avail, book_id))
        conn.commit()
        conn.close()
        return True, "Book updated successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def delete_book(book_id):
    """Delete a book."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("DELETE FROM books WHERE id=?", (book_id,))
        conn.commit()
        conn.close()
        return True, "Book deleted successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def request_book(user_type, username, book_id, book_title):
    """Request a book."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT available FROM books WHERE id=?", (book_id,))
        result = c.fetchone()
        if not result or result[0] <= 0:
            conn.close()
            return False, "Book not available!"
        c.execute("SELECT * FROM book_requests WHERE username=? AND book_id=? AND status='pending'", (username, book_id))
        if c.fetchone():
            conn.close()
            return False, "You already have a pending request!"
        request_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("""
            INSERT INTO book_requests (user_type, username, book_id, book_title, request_date, status)
            VALUES (?, ?, ?, ?, ?, 'pending')
        """, (user_type, username, book_id, book_title, request_date))
        conn.commit()
        conn.close()
        return True, "Book request submitted successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def fetch_book_requests():
    """Fetch all pending book requests."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, user_type, username, book_id, book_title, request_date, status FROM book_requests WHERE status='pending'")
    requests = c.fetchall()
    conn.close()
    return requests

def approve_book_request(request_id):
    """Approve book request and issue book - UPDATED with ISBN."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT user_type, username, book_id, book_title FROM book_requests WHERE id=?", (request_id,))
        request = c.fetchone()
        if not request:
            conn.close()
            return False, "Request not found!"
        user_type, username, book_id, book_title = request
        c.execute("SELECT available, isbn FROM books WHERE id=?", (book_id,))
        book_info = c.fetchone()
        if not book_info:
            conn.close()
            return False, "Book not found!"
        available, isbn = book_info
        if available <= 0:
            conn.close()
            return False, "Book not available!"
        issue_date = datetime.now().strftime("%Y-%m-%d")
        due_date = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
        c.execute("""
            INSERT INTO issued_books (user_type, username, book_id, book_title, isbn, 
                                     issue_date, due_date, status, fine, fine_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'issued', 0.0, 'none')
        """, (user_type, username, book_id, book_title, isbn, issue_date, due_date))
        c.execute("UPDATE books SET available = available - 1 WHERE id=?", (book_id,))
        c.execute("UPDATE book_requests SET status='approved' WHERE id=?", (request_id,))
        conn.commit()
        conn.close()
        return True, "Book issued successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def reject_book_request(request_id):
    """Reject book request."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("UPDATE book_requests SET status='rejected' WHERE id=?", (request_id,))
        conn.commit()
        conn.close()
        return True, "Request rejected!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def fetch_issued_books(username=None):
    """Fetch issued books."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    if username:
        c.execute("SELECT id, user_type, username, book_title, issue_date, due_date, return_date, status FROM issued_books WHERE username=? AND status='issued'", (username,))
    else:
        c.execute("SELECT id, user_type, username, book_title, issue_date, due_date, return_date, status FROM issued_books WHERE status='issued'")
    books = c.fetchall()
    conn.close()
    return books

def calculate_fine(due_date_str):
    """Calculate fine for overdue books. ₹5 per day."""
    try:
        due_date = datetime.strptime(due_date_str, '%Y-%m-%d')
        today = datetime.now()
        if today > due_date:
            days_overdue = (today - due_date).days
            return days_overdue * 5.0
        return 0.0
    except:
        return 0.0

def return_book(issue_id):
    """Return book and calculate fine - UPDATED."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT book_id, due_date FROM issued_books WHERE id=?", (issue_id,))
        result = c.fetchone()
        if not result:
            conn.close()
            return False, "Issue record not found!"
        book_id, due_date = result
        return_date = datetime.now().strftime("%Y-%m-%d")
        fine = calculate_fine(due_date)
        fine_status = 'unpaid' if fine > 0 else 'none'
        c.execute("""
            UPDATE issued_books 
            SET return_date=?, status='returned', fine=?, fine_status=?
            WHERE id=?
        """, (return_date, fine, fine_status, issue_id))
        c.execute("UPDATE books SET available = available + 1 WHERE id=?", (book_id,))
        conn.commit()
        conn.close()
        if fine > 0:
            return True, f"Book returned! Fine: ₹{fine:.2f} (overdue)"
        return True, "Book returned successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def fetch_all_issued_history():
    """Fetch complete history - NEW FUNCTION."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        SELECT ib.id, ib.user_type, ib.username, ib.book_title, 
               COALESCE(ib.isbn, b.isbn) as isbn,
               ib.issue_date, ib.due_date, ib.return_date, ib.status,
               ib.fine, ib.fine_status
        FROM issued_books ib
        LEFT JOIN books b ON ib.book_id = b.id
        ORDER BY ib.id DESC
    """)
    books = c.fetchall()
    conn.close()
    return books

def update_fine_status(issue_id, fine_status):
    """Update fine payment status - NEW FUNCTION."""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute('UPDATE issued_books SET fine_status=? WHERE id=?', (fine_status, issue_id))
        conn.commit()
        conn.close()
        return True, "Fine status updated successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"

def fetch_all_users():
    """Fetch all approved users."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    users = []
    for table in ['librarian', 'teacher', 'student']:
        c.execute(f"SELECT id, full_name, username, email, phone, status, '{table}' as user_type FROM {table} WHERE status='approved'")
        users.extend(c.fetchall())
    conn.close()
    return users

# ========================================
# PyQt5 GUI APPLICATION
# ========================================

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Library Management System")
        self.setWindowState(Qt.WindowMaximized)
        self.setMinimumSize(900, 600)
        self.current_user = None
        self.current_user_type = None
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        # Add background image and subtle dark overlay to improve readability
        self.central_widget.setStyleSheet("""
            QWidget {
                background-image: url("engineering_college_library.jpg");
                background-repeat: no-repeat;
                background-position: center;
                background-attachment: fixed;
                background-size: cover;
                /* Overlay with semi-transparent black for contrast */
                background-color: rgba(0, 0, 0, 0.5);
                background-blend-mode: darken;
            }
        """)
        self.main_layout = QVBoxLayout()
        self.main_layout.setAlignment(Qt.AlignCenter)
        self.central_widget.setLayout(self.main_layout)
        self.panel = None
        self.build_main_panel()
    
    def build_main_panel(self):
        """Build main welcome panel."""
        self.clear_layout(self.main_layout)
        self.panel = QFrame()
        self.panel.setStyleSheet("""
            background-color: #f8f9fa; 
            border-radius: 20px;
            border: 1px solid #ddd;
        """)
        panel_layout = QVBoxLayout()
        panel_layout.setContentsMargins(80, 60, 80, 60)
        panel_layout.setSpacing(25)
        self.panel.setLayout(panel_layout)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setXOffset(0)
        shadow.setYOffset(0)
        shadow.setColor(QColor(50, 50, 50, 120))
        self.panel.setGraphicsEffect(shadow)
        title = QLabel("Library Management System")
        title.setFont(QFont("Segoe UI Semibold", 36))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #212529;")
        panel_layout.addWidget(title)
        subtitle = QLabel("Please select an option")
        subtitle.setFont(QFont("Segoe UI", 18))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #495057;")
        panel_layout.addWidget(subtitle)
        button_style = """
            QPushButton {
                background-color: #0056b3;
                color: white;
                border-radius: 12px;
                font-size: 18px;
                padding: 14px 30px;
                font-weight: bold;
                letter-spacing: 0.5px;
                transition: background-color 0.3s ease;
            }
            QPushButton:hover { background-color: #0069d9; }
        """
        btn_register = QPushButton("Register")
        btn_register.setFixedWidth(280)
        btn_register.setStyleSheet(button_style)
        btn_register.clicked.connect(self.open_register_options)
        panel_layout.addWidget(btn_register, alignment=Qt.AlignCenter)
        btn_login = QPushButton("Login")
        btn_login.setFixedWidth(280)
        btn_login.setStyleSheet(button_style)
        btn_login.clicked.connect(self.open_login_options)
        panel_layout.addWidget(btn_login, alignment=Qt.AlignCenter)
        btn_exit = QPushButton("Exit")
        btn_exit.setFixedWidth(280)
        btn_exit.setStyleSheet(
            button_style.replace("#3f00b3", "#c82333").replace("#0069d9", "#dc3545")
        )
        btn_exit.clicked.connect(self.close)
        panel_layout.addWidget(btn_exit, alignment=Qt.AlignCenter)
        self.main_layout.addWidget(self.panel, alignment=Qt.AlignCenter)
    
    def open_register_options(self):
        """Show registration options."""
        self.clear_panel()
        title = QLabel("Register As")
        title.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2980b9;")
        self.panel.layout().addWidget(title)
        subtitle = QLabel("Select your user type")
        subtitle.setFont(QFont("Segoe UI", 14))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d;")
        self.panel.layout().addWidget(subtitle)
        button_style = """
            QPushButton {
                background-color: #2980b9;
                color: white;
                border-radius: 8px;
                font-size: 16px;
                padding: 12px 25px;
            }
            QPushButton:hover { background-color: #3498db; }
        """
        for name, table in [("Librarian", "librarian"), ("Faculty", "teacher"), ("Student", "student")]:
            btn = QPushButton(name)
            btn.setFixedWidth(220)
            btn.setStyleSheet(button_style)
            btn.clicked.connect(lambda checked, t=table: self.open_register_form(t))
            self.panel.layout().addWidget(btn, alignment=Qt.AlignCenter)
        btn_back = QPushButton("Back")
        btn_back.setFixedWidth(220)
        btn_back.setStyleSheet(button_style.replace("#2980b9", "#7f8c8d").replace("#3498db", "#95a5a6"))
        btn_back.clicked.connect(self.build_main_panel)
        self.panel.layout().addWidget(btn_back, alignment=Qt.AlignCenter)
    
    def open_register_form(self, user_type):
        """Show registration form."""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Register as {user_type.title()}")
        dialog.setMinimumWidth(500)
        layout = QVBoxLayout()
        layout.setSpacing(15)
        title = QLabel(f"{user_type.title()} Registration")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2980b9; margin-bottom: 20px;")
        layout.addWidget(title)
        form_layout = QGridLayout()
        form_layout.setSpacing(10)
        form_layout.addWidget(QLabel("Full Name:"), 0, 0)
        entry_name = QLineEdit()
        entry_name.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_name, 0, 1)
        form_layout.addWidget(QLabel("Username:"), 1, 0)
        entry_username = QLineEdit()
        entry_username.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_username, 1, 1)
        form_layout.addWidget(QLabel("Password:"), 2, 0)
        entry_password = QLineEdit()
        entry_password.setEchoMode(QLineEdit.Password)
        entry_password.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_password, 2, 1)
        form_layout.addWidget(QLabel("Email:"), 3, 0)
        entry_email = QLineEdit()
        entry_email.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_email, 3, 1)
        form_layout.addWidget(QLabel("Phone:"), 4, 0)
        entry_phone = QLineEdit()
        entry_phone.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_phone, 4, 1)
        id_label = "Employee ID:" if user_type == 'librarian' else "Faculty ID:" if user_type == 'teacher' else "Student ID:"
        form_layout.addWidget(QLabel(id_label), 5, 0)
        entry_id = QLineEdit()
        entry_id.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_id, 5, 1)
        layout.addLayout(form_layout)
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        def submit():
            name = entry_name.text().strip()
            username = entry_username.text().strip()
            password = entry_password.text().strip()
            email = entry_email.text().strip()
            phone = entry_phone.text().strip()
            user_id = entry_id.text().strip()
            if not all([name, username, password, email, phone, user_id]):
                QMessageBox.warning(dialog, "Error", "All fields are required!")
                return
            success, message = register_user(user_type, name, username, password, email, phone, user_id)
            if success:
                QMessageBox.information(dialog, "Success", message)
                dialog.accept()
            else:
                QMessageBox.critical(dialog, "Error", message)
        btn_submit = QPushButton("Register")
        btn_submit.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #2ecc71; }
        """)
        btn_submit.clicked.connect(submit)
        button_layout.addWidget(btn_submit)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_cancel.clicked.connect(dialog.reject)
        button_layout.addWidget(btn_cancel)
        layout.addLayout(button_layout)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def open_login_options(self):
        """Show login options."""
        self.clear_panel()
        title = QLabel("Login As")
        title.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2980b9;")
        self.panel.layout().addWidget(title)
        subtitle = QLabel("Select your user type")
        subtitle.setFont(QFont("Segoe UI", 14))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d;")
        self.panel.layout().addWidget(subtitle)
        button_style = """
            QPushButton {
                background-color: #2980b9;
                color: white;
                border-radius: 8px;
                font-size: 16px;
                padding: 12px 25px;
            }
            QPushButton:hover { background-color: #3498db; }
        """
        for name, table, is_admin in [("Admin", "librarian", True), ("Librarian", "librarian", False),
                                       ("Faculty", "teacher", False), ("Student", "student", False)]:
            btn = QPushButton(name)
            btn.setFixedWidth(220)
            btn.setStyleSheet(button_style)
            btn.clicked.connect(lambda checked, t=table, a=is_admin: self.open_login_form(t, a))
            self.panel.layout().addWidget(btn, alignment=Qt.AlignCenter)
        btn_back = QPushButton("Back")
        btn_back.setFixedWidth(220)
        btn_back.setStyleSheet(button_style.replace("#2980b9", "#7f8c8d").replace("#3498db", "#95a5a6"))
        btn_back.clicked.connect(self.build_main_panel)
        self.panel.layout().addWidget(btn_back, alignment=Qt.AlignCenter)
    
    def open_login_form(self, user_type, is_admin=False):
        """Show login form."""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"{'Admin' if is_admin else user_type.title()} Login")
        dialog.setMinimumWidth(400)
        layout = QVBoxLayout()
        layout.setSpacing(20)
        title = QLabel(f"{'Admin' if is_admin else user_type.title()} Login")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2980b9; margin-bottom: 20px;")
        layout.addWidget(title)
        form_layout = QGridLayout()
        form_layout.setSpacing(15)
        form_layout.addWidget(QLabel("Username:"), 0, 0)
        entry_username = QLineEdit()
        entry_username.setStyleSheet("padding: 10px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_username, 0, 1)
        form_layout.addWidget(QLabel("Password:"), 1, 0)
        entry_password = QLineEdit()
        entry_password.setEchoMode(QLineEdit.Password)
        entry_password.setStyleSheet("padding: 10px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_password, 1, 1)
        layout.addLayout(form_layout)
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        def login():
            username = entry_username.text().strip()
            password = entry_password.text().strip()
            if not username or not password:
                QMessageBox.warning(dialog, "Error", "Please enter both username and password!")
                return
            success, result = login_user(user_type, username, password)
            if success:
                self.current_user = result
                self.current_user_type = user_type
                dialog.accept()
                if username == 'admin':
                    self.open_admin_dashboard()
                elif user_type == 'librarian':
                    self.open_librarian_dashboard()
                elif user_type == 'teacher':
                    self.open_faculty_dashboard()
                else:
                    self.open_student_dashboard()
            else:
                QMessageBox.critical(dialog, "Login Failed", result)
        btn_login = QPushButton("Login")
        btn_login.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #2ecc71; }
        """)
        btn_login.clicked.connect(login)
        button_layout.addWidget(btn_login)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_cancel.clicked.connect(dialog.reject)
        button_layout.addWidget(btn_cancel)
        layout.addLayout(button_layout)
        dialog.setLayout(layout)
        dialog.exec_()
    
    # ========================================
    # ADMIN DASHBOARD - ALL METHODS INCLUDED
    # ========================================
    
    def open_admin_dashboard(self):
        """Show admin dashboard."""
        self.clear_panel()
        title = QLabel("Admin Dashboard")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2980b9;")
        self.panel.layout().addWidget(title)
        subtitle = QLabel("Manage Library Operations")
        subtitle.setFont(QFont("Segoe UI", 16))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d; margin-bottom:30px;")
        self.panel.layout().addWidget(subtitle)
        button_container = QFrame()
        button_layout = QVBoxLayout()
        button_layout.setSpacing(20)
        button_container.setLayout(button_layout)
        self.panel.layout().addWidget(button_container, alignment=Qt.AlignCenter)
        button_style = """
            QPushButton {
                background-color:#2980b9;
                color:white;
                border-radius:10px;
                font-size:16px;
                padding:15px;
                min-width:220px;
            }
            QPushButton:hover { background-color:#3498db; }
        """
        btn_requests = QPushButton("Manage Requests")
        btn_requests.setStyleSheet(button_style)
        btn_requests.clicked.connect(self.manage_user_requests)
        button_layout.addWidget(btn_requests, alignment=Qt.AlignCenter)
        btn_books = QPushButton("Manage Books")
        btn_books.setStyleSheet(button_style)
        btn_books.clicked.connect(self.manage_books)
        button_layout.addWidget(btn_books, alignment=Qt.AlignCenter)
        btn_users = QPushButton("Manage Users")
        btn_users.setStyleSheet(button_style)
        btn_users.clicked.connect(self.manage_users)
        button_layout.addWidget(btn_users, alignment=Qt.AlignCenter)
        btn_logout = QPushButton("Logout")
        btn_logout.setStyleSheet(button_style.replace("#2980b9", "#c0392b").replace("#3498db", "#e74c3c"))
        btn_logout.clicked.connect(self.logout)
        button_layout.addWidget(btn_logout, alignment=Qt.AlignCenter)
    
    def manage_user_requests(self):
        """Show pending user registration requests."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Manage User Requests")
        dialog.setMinimumSize(800, 500)
        layout = QVBoxLayout()
        title = QLabel("Pending User Registrations")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        table = QTableWidget()
        table.setColumnCount(7)
        table.setHorizontalHeaderLabels(["ID", "Name", "Username", "Email", "Phone", "Type", "Actions"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        users = fetch_pending_users()
        table.setRowCount(len(users))
        for row, user in enumerate(users):
            user_id, name, username, email, phone, status, user_type = user
            table.setItem(row, 0, QTableWidgetItem(str(user_id)))
            table.setItem(row, 1, QTableWidgetItem(name))
            table.setItem(row, 2, QTableWidgetItem(username))
            table.setItem(row, 3, QTableWidgetItem(email))
            table.setItem(row, 4, QTableWidgetItem(phone))
            table.setItem(row, 5, QTableWidgetItem(user_type.title()))
            btn_widget = QWidget()
            btn_layout = QHBoxLayout()
            btn_layout.setContentsMargins(5, 5, 5, 5)
            btn_approve = QPushButton("Approve")
            btn_approve.setStyleSheet("background-color: #27ae60; color: white; padding: 5px 15px; border-radius: 3px;")
            btn_approve.clicked.connect(lambda checked, uid=user_id, utype=user_type: self.approve_user(uid, utype, dialog))
            btn_layout.addWidget(btn_approve)
            btn_reject = QPushButton("Reject")
            btn_reject.setStyleSheet("background-color: #e74c3c; color: white; padding: 5px 15px; border-radius: 3px;")
            btn_reject.clicked.connect(lambda checked, uid=user_id, utype=user_type: self.reject_user(uid, utype, dialog))
            btn_layout.addWidget(btn_reject)
            btn_widget.setLayout(btn_layout)
            table.setCellWidget(row, 6, btn_widget)
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def approve_user(self, user_id, user_type, parent_dialog):
        """Approve user registration."""
        success, message = update_user_status(user_type, user_id, 'approved')
        if success:
            QMessageBox.information(parent_dialog, "Success", message)
            parent_dialog.accept()
            self.manage_user_requests()
        else:
            QMessageBox.critical(parent_dialog, "Error", message)
    
    def reject_user(self, user_id, user_type, parent_dialog):
        """Reject user registration."""
        reply = QMessageBox.question(parent_dialog, "Confirm",
            "Are you sure you want to reject this user?",
            QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, message = update_user_status(user_type, user_id, 'rejected')
            if success:
                QMessageBox.information(parent_dialog, "Success", message)
                parent_dialog.accept()
                self.manage_user_requests()
            else:
                QMessageBox.critical(parent_dialog, "Error", message)
    
    def manage_books(self):
        """Show book management interface."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Manage Books")
        dialog.setMinimumSize(1200, 600)
        layout = QVBoxLayout()
        title = QLabel("Book Management")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        btn_row = QHBoxLayout()
        btn_add = QPushButton("Add New Book")
        btn_add.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #2ecc71; }
        """)
        btn_add.clicked.connect(lambda: self.add_book_dialog(dialog))
        btn_row.addWidget(btn_add)
        btn_row.addStretch()
        layout.addLayout(btn_row)
        table = QTableWidget()
        table.setColumnCount(10)
        table.setHorizontalHeaderLabels(["ID", "Title", "Author", "ISBN", "Publications", "Category", "Price", "Quantity", "Available", "Actions"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        books = fetch_all_books()
        table.setRowCount(len(books))
        for row, book in enumerate(books):
            book_id, title_text, author, isbn, publications, category, price, quantity, available = book
            table.setItem(row, 0, QTableWidgetItem(str(book_id)))
            table.setItem(row, 1, QTableWidgetItem(title_text))
            table.setItem(row, 2, QTableWidgetItem(author))
            table.setItem(row, 3, QTableWidgetItem(isbn))
            table.setItem(row, 4, QTableWidgetItem(publications))
            table.setItem(row, 5, QTableWidgetItem(category))
            table.setItem(row, 6, QTableWidgetItem(f"₹{price:.2f}"))
            table.setItem(row, 7, QTableWidgetItem(str(quantity)))
            table.setItem(row, 8, QTableWidgetItem(str(available)))
            btn_widget = QWidget()
            btn_layout = QHBoxLayout()
            btn_layout.setContentsMargins(5, 5, 5, 5)
            btn_edit = QPushButton("Edit")
            btn_edit.setStyleSheet("background-color: #3498db; color: white; padding: 5px 10px; border-radius: 3px;")
            btn_edit.clicked.connect(lambda checked, b=book: self.edit_book_dialog(b, dialog))
            btn_layout.addWidget(btn_edit)
            btn_delete = QPushButton("Delete")
            btn_delete.setStyleSheet("background-color: #e74c3c; color: white; padding: 5px 10px; border-radius: 3px;")
            btn_delete.clicked.connect(lambda checked, bid=book_id: self.delete_book_confirm(bid, dialog))
            btn_layout.addWidget(btn_delete)
            btn_widget.setLayout(btn_layout)
            table.setCellWidget(row, 9, btn_widget)
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def add_book_dialog(self, parent_dialog):
        """Show add book dialog."""
        dialog = QDialog(parent_dialog)
        dialog.setWindowTitle("Add New Book")
        dialog.setMinimumWidth(500)
        layout = QVBoxLayout()
        title = QLabel("Add New Book")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        form_layout = QGridLayout()
        form_layout.addWidget(QLabel("Title:"), 0, 0)
        entry_title = QLineEdit()
        entry_title.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_title, 0, 1)
        form_layout.addWidget(QLabel("Author:"), 1, 0)
        entry_author = QLineEdit()
        entry_author.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_author, 1, 1)
        form_layout.addWidget(QLabel("ISBN:"), 2, 0)
        entry_isbn = QLineEdit()
        entry_isbn.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_isbn, 2, 1)
        form_layout.addWidget(QLabel("Publications:"), 3, 0)
        entry_publications = QLineEdit()
        entry_publications.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_publications, 3, 1)
        form_layout.addWidget(QLabel("Category:"), 4, 0)
        entry_category = QLineEdit()
        entry_category.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_category, 4, 1)
        form_layout.addWidget(QLabel("Price (₹):"), 5, 0)
        entry_price = QLineEdit()
        entry_price.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_price, 5, 1)
        form_layout.addWidget(QLabel("Total Copies:"), 6, 0)
        entry_quantity = QLineEdit()
        entry_quantity.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_quantity, 6, 1)
        layout.addLayout(form_layout)
        button_layout = QHBoxLayout()
        def submit():
            title_text = entry_title.text().strip()
            author = entry_author.text().strip()
            isbn = entry_isbn.text().strip()
            publications = entry_publications.text().strip()
            category = entry_category.text().strip()
            price = entry_price.text().strip()
            quantity = entry_quantity.text().strip()
            if not all([title_text, author, isbn, publications, category, price, quantity]):
                QMessageBox.warning(dialog, "Error", "All fields are required!")
                return
            try:
                price = float(price)
                quantity = int(quantity)
                if price <= 0 or quantity <= 0:
                    raise ValueError
            except ValueError:
                QMessageBox.warning(dialog, "Error", "Price and Quantity must be positive numbers!")
                return
            success, message = add_book(title_text, author, isbn, publications, category, price, quantity)
            if success:
                QMessageBox.information(dialog, "Success", message)
                dialog.accept()
                parent_dialog.accept()
                self.manage_books()
            else:
                QMessageBox.critical(dialog, "Error", message)
        btn_submit = QPushButton("Add Book")
        btn_submit.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #2ecc71; }
        """)
        btn_submit.clicked.connect(submit)
        button_layout.addWidget(btn_submit)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_cancel.clicked.connect(dialog.reject)
        button_layout.addWidget(btn_cancel)
        layout.addLayout(button_layout)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def edit_book_dialog(self, book, parent_dialog):
        """Show edit book dialog."""
        book_id, title_text, author_text, isbn_text, publications_text, category_text, price_text, quantity_text, available_text = book
        dialog = QDialog(parent_dialog)
        dialog.setWindowTitle("Edit Book")
        dialog.setMinimumWidth(500)
        layout = QVBoxLayout()
        title = QLabel("Edit Book Details")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        form_layout = QGridLayout()
        form_layout.addWidget(QLabel("Title:"), 0, 0)
        entry_title = QLineEdit(title_text)
        entry_title.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_title, 0, 1)
        form_layout.addWidget(QLabel("Author:"), 1, 0)
        entry_author = QLineEdit(author_text)
        entry_author.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_author, 1, 1)
        form_layout.addWidget(QLabel("ISBN:"), 2, 0)
        entry_isbn = QLineEdit(isbn_text)
        entry_isbn.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_isbn, 2, 1)
        form_layout.addWidget(QLabel("Publications:"), 3, 0)
        entry_publications = QLineEdit(publications_text)
        entry_publications.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_publications, 3, 1)
        form_layout.addWidget(QLabel("Category:"), 4, 0)
        entry_category = QLineEdit(category_text)
        entry_category.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_category, 4, 1)
        form_layout.addWidget(QLabel("Price (₹):"), 5, 0)
        entry_price = QLineEdit(str(price_text))
        entry_price.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_price, 5, 1)
        form_layout.addWidget(QLabel("Total Copies:"), 6, 0)
        entry_quantity = QLineEdit(str(quantity_text))
        entry_quantity.setStyleSheet("padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px;")
        form_layout.addWidget(entry_quantity, 6, 1)
        layout.addLayout(form_layout)
        button_layout = QHBoxLayout()
        def submit():
            title = entry_title.text().strip()
            author = entry_author.text().strip()
            isbn = entry_isbn.text().strip()
            publications = entry_publications.text().strip()
            category = entry_category.text().strip()
            price = entry_price.text().strip()
            quantity = entry_quantity.text().strip()
            if not all([title, author, isbn, publications, category, price, quantity]):
                QMessageBox.warning(dialog, "Error", "All fields are required!")
                return
            try:
                price = float(price)
                quantity = int(quantity)
                if price <= 0 or quantity <= 0:
                    raise ValueError
            except ValueError:
                QMessageBox.warning(dialog, "Error", "Price and Quantity must be positive numbers!")
                return
            success, message = update_book(book_id, title, author, isbn, publications, category, price, quantity)
            if success:
                QMessageBox.information(dialog, "Success", message)
                dialog.accept()
                parent_dialog.accept()
                self.manage_books()
            else:
                QMessageBox.critical(dialog, "Error", message)
        btn_submit = QPushButton("Update Book")
        btn_submit.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #5dade2; }
        """)
        btn_submit.clicked.connect(submit)
        button_layout.addWidget(btn_submit)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_cancel.clicked.connect(dialog.reject)
        button_layout.addWidget(btn_cancel)
        layout.addLayout(button_layout)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def delete_book_confirm(self, book_id, parent_dialog):
        """Confirm and delete book."""
        reply = QMessageBox.question(parent_dialog, "Confirm Delete",
            "Are you sure you want to delete this book?",
            QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, message = delete_book(book_id)
            if success:
                QMessageBox.information(parent_dialog, "Success", message)
                parent_dialog.accept()
                self.manage_books()
            else:
                QMessageBox.critical(parent_dialog, "Error", message)
    
    def manage_users(self):
        """Show all approved users."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Manage Users")
        dialog.setMinimumSize(900, 600)
        layout = QVBoxLayout()
        title = QLabel("Approved Users")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["ID", "Name", "Username", "Email", "Phone", "Type"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        users = fetch_all_users()
        table.setRowCount(len(users))
        for row, user in enumerate(users):
            user_id, name, username, email, phone, status, user_type = user
            table.setItem(row, 0, QTableWidgetItem(str(user_id)))
            table.setItem(row, 1, QTableWidgetItem(name))
            table.setItem(row, 2, QTableWidgetItem(username))
            table.setItem(row, 3, QTableWidgetItem(email))
            table.setItem(row, 4, QTableWidgetItem(phone))
            table.setItem(row, 5, QTableWidgetItem(user_type.title()))
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    # ========================================
    # LIBRARIAN DASHBOARD - ALL METHODS INCLUDING VIEW HISTORY
    # ========================================
    
    def open_librarian_dashboard(self):
        """Show librarian dashboard - UPDATED with View History button."""
        self.clear_panel()
        title = QLabel(f"Welcome, {self.current_user[1]}")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2980b9;")
        self.panel.layout().addWidget(title)
        subtitle = QLabel("Librarian Dashboard")
        subtitle.setFont(QFont("Segoe UI", 16))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d; margin-bottom:30px;")
        self.panel.layout().addWidget(subtitle)
        button_container = QFrame()
        button_layout = QVBoxLayout()
        button_layout.setSpacing(20)
        button_container.setLayout(button_layout)
        self.panel.layout().addWidget(button_container, alignment=Qt.AlignCenter)
        button_style = """
            QPushButton {
                background-color:#2980b9;
                color:white;
                border-radius:10px;
                font-size:16px;
                padding:15px;
                min-width:280px;
            }
            QPushButton:hover { background-color:#3498db; }
        """
        btn_reg_requests = QPushButton("Manage Registration Requests")
        btn_reg_requests.setStyleSheet(button_style)
        btn_reg_requests.clicked.connect(self.librarian_manage_reg_requests)
        button_layout.addWidget(btn_reg_requests, alignment=Qt.AlignCenter)
        btn_book_requests = QPushButton("Book Requests")
        btn_book_requests.setStyleSheet(button_style)
        btn_book_requests.clicked.connect(self.manage_book_requests)
        button_layout.addWidget(btn_book_requests, alignment=Qt.AlignCenter)
        btn_issued = QPushButton("Issued Books")
        btn_issued.setStyleSheet(button_style)
        btn_issued.clicked.connect(self.view_issued_books)
        button_layout.addWidget(btn_issued, alignment=Qt.AlignCenter)
        # NEW: View History Button
        btn_history = QPushButton("📋 View History")
        btn_history.setStyleSheet(button_style)
        btn_history.clicked.connect(self.view_complete_history)
        button_layout.addWidget(btn_history, alignment=Qt.AlignCenter)
        btn_browse = QPushButton("Browse Books")
        btn_browse.setStyleSheet(button_style)
        btn_browse.clicked.connect(self.librarian_browse_books)
        button_layout.addWidget(btn_browse, alignment=Qt.AlignCenter)
        btn_manage_users = QPushButton("Manage Users")
        btn_manage_users.setStyleSheet(button_style)
        btn_manage_users.clicked.connect(self.librarian_manage_users)
        button_layout.addWidget(btn_manage_users, alignment=Qt.AlignCenter)
        btn_logout = QPushButton("Logout")
        btn_logout.setStyleSheet(button_style.replace("#2980b9", "#c0392b").replace("#3498db", "#e74c3c"))
        btn_logout.clicked.connect(self.logout)
        button_layout.addWidget(btn_logout, alignment=Qt.AlignCenter)
    
    def view_complete_history(self):
        """View complete history - NEW METHOD."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Complete Issue History")
        dialog.setMinimumSize(1400, 600)
        layout = QVBoxLayout()
        title = QLabel("📚 Complete Book Issue History")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        table = QTableWidget()
        table.setColumnCount(12)
        table.setHorizontalHeaderLabels([
            "ID", "User Type", "Username", "Book Title", "ISBN", 
            "Issue Date", "Due Date", "Return Date", "Status", 
            "Fine (₹)", "Fine Status", "Actions"
        ])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        history = fetch_all_issued_history()
        table.setRowCount(len(history))
        for row, record in enumerate(history):
            (issue_id, usertype, username, booktitle, isbn, 
             issuedate, duedate, returndate, status, fine, fine_status) = record
            table.setItem(row, 0, QTableWidgetItem(str(issue_id)))
            table.setItem(row, 1, QTableWidgetItem(usertype.title()))
            table.setItem(row, 2, QTableWidgetItem(username))
            table.setItem(row, 3, QTableWidgetItem(booktitle))
            table.setItem(row, 4, QTableWidgetItem(isbn if isbn else "N/A"))
            table.setItem(row, 5, QTableWidgetItem(issuedate))
            table.setItem(row, 6, QTableWidgetItem(duedate))
            table.setItem(row, 7, QTableWidgetItem(returndate if returndate else "Not Returned"))
            table.setItem(row, 8, QTableWidgetItem(status.title()))
            table.setItem(row, 9, QTableWidgetItem(f"₹{fine:.2f}"))
            table.setItem(row, 10, QTableWidgetItem(fine_status.title()))
            btnwidget = QWidget()
            btnlayout = QHBoxLayout()
            btnlayout.setContentsMargins(5, 5, 5, 5)
            if fine > 0 and fine_status == 'unpaid':
                btnpay = QPushButton("Pay Fine")
                btnpay.setStyleSheet("background-color: #27ae60; color: white; padding: 5px 15px; border-radius: 3px;")
                btnpay.clicked.connect(lambda checked, iid=issue_id: self.pay_fine_action(iid, dialog))
                btnlayout.addWidget(btnpay)
            else:
                lbl = QLabel("—")
                lbl.setAlignment(Qt.AlignCenter)
                btnlayout.addWidget(lbl)
            btnwidget.setLayout(btnlayout)
            table.setCellWidget(row, 11, btnwidget)
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def pay_fine_action(self, issue_id, parent_dialog):
        """Mark fine as paid - NEW METHOD."""
        reply = QMessageBox.question(
            parent_dialog, "Confirm Payment",
            "Confirm that the fine has been paid?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            success, message = update_fine_status(issue_id, 'paid')
            if success:
                QMessageBox.information(parent_dialog, "Success", message)
                parent_dialog.accept()
                self.view_complete_history()
            else:
                QMessageBox.critical(parent_dialog, "Error", message)
    
    def librarian_manage_reg_requests(self):
        """Manage student and faculty registration requests."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Pending Student/Faculty Registrations")
        dialog.setMinimumSize(800, 500)
        layout = QVBoxLayout()
        title = QLabel("Pending Registration Requests (Student & Faculty)")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        table = QTableWidget()
        table.setColumnCount(7)
        table.setHorizontalHeaderLabels(["ID", "Name", "Username", "Email", "Phone", "Type", "Actions"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        users = fetch_pending_nonlibrarian_users()
        table.setRowCount(len(users))
        for row, user in enumerate(users):
            user_id, name, username, email, phone, status, user_type = user
            table.setItem(row, 0, QTableWidgetItem(str(user_id)))
            table.setItem(row, 1, QTableWidgetItem(name))
            table.setItem(row, 2, QTableWidgetItem(username))
            table.setItem(row, 3, QTableWidgetItem(email))
            table.setItem(row, 4, QTableWidgetItem(phone))
            table.setItem(row, 5, QTableWidgetItem(user_type.title()))
            btn_widget = QWidget()
            btn_layout = QHBoxLayout()
            btn_layout.setContentsMargins(5, 5, 5, 5)
            btn_approve = QPushButton("Approve")
            btn_approve.setStyleSheet("background-color: #27ae60; color: white; padding: 5px 15px; border-radius: 3px;")
            btn_approve.clicked.connect(lambda checked, uid=user_id, utype=user_type: self.approve_user(uid, utype, dialog))
            btn_reject = QPushButton("Reject")
            btn_reject.setStyleSheet("background-color: #e74c3c; color: white; padding: 5px 15px; border-radius: 3px;")
            btn_reject.clicked.connect(lambda checked, uid=user_id, utype=user_type: self.reject_user(uid, utype, dialog))
            btn_layout.addWidget(btn_approve)
            btn_layout.addWidget(btn_reject)
            btn_widget.setLayout(btn_layout)
            table.setCellWidget(row, 6, btn_widget)
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def librarian_manage_users(self):
        """Manage approved student and faculty users."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Manage Approved Users")
        dialog.setMinimumSize(900, 600)
        layout = QVBoxLayout()
        title = QLabel("Approved Users (Student & Faculty)")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        table = QTableWidget()
        table.setColumnCount(7)
        table.setHorizontalHeaderLabels(["ID", "Name", "Username", "Email", "Phone", "Type", "Actions"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        users = fetch_approved_nonlibrarian_users()
        table.setRowCount(len(users))
        for row, user in enumerate(users):
            user_id, name, username, email, phone, status, user_type = user
            table.setItem(row, 0, QTableWidgetItem(str(user_id)))
            table.setItem(row, 1, QTableWidgetItem(name))
            table.setItem(row, 2, QTableWidgetItem(username))
            table.setItem(row, 3, QTableWidgetItem(email))
            table.setItem(row, 4, QTableWidgetItem(phone))
            table.setItem(row, 5, QTableWidgetItem(user_type.title()))
            btn_widget = QWidget()
            btn_layout = QHBoxLayout()
            btn_layout.setContentsMargins(5, 5, 5, 5)
            btn_delete = QPushButton("Delete")
            btn_delete.setStyleSheet("background-color: #e74c3c; color: white; padding: 5px 15px; border-radius: 3px;")
            btn_delete.clicked.connect(lambda checked, uid=user_id, utype=user_type, uname=username: self.delete_user_confirm(uid, utype, uname, dialog))
            btn_layout.addWidget(btn_delete)
            btn_widget.setLayout(btn_layout)
            table.setCellWidget(row, 6, btn_widget)
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def delete_user_confirm(self, user_id, user_type, username, parent_dialog):
        """Confirm and delete user."""
        reply = QMessageBox.question(parent_dialog, "Confirm Delete",
            f"Are you sure you want to delete user '{username}'?\n\nThis will:\n• Remove all user data\n• Revoke login access\n• This action cannot be undone!",
            QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, message = delete_user(user_type, user_id)
            if success:
                QMessageBox.information(parent_dialog, "Success", message)
                parent_dialog.accept()
                self.librarian_manage_users()
            else:
                QMessageBox.critical(parent_dialog, "Error", message)
    
    def manage_book_requests(self):
        """Show and manage book requests."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Book Requests")
        dialog.setMinimumSize(900, 500)
        layout = QVBoxLayout()
        title = QLabel("Pending Book Requests")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        table = QTableWidget()
        table.setColumnCount(7)
        table.setHorizontalHeaderLabels(["ID", "User Type", "Username", "Book Title", "Request Date", "Status", "Actions"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        requests = fetch_book_requests()
        table.setRowCount(len(requests))
        for row, request in enumerate(requests):
            req_id, user_type, username, book_id, book_title, request_date, status = request
            table.setItem(row, 0, QTableWidgetItem(str(req_id)))
            table.setItem(row, 1, QTableWidgetItem(user_type.title()))
            table.setItem(row, 2, QTableWidgetItem(username))
            table.setItem(row, 3, QTableWidgetItem(book_title))
            table.setItem(row, 4, QTableWidgetItem(request_date))
            table.setItem(row, 5, QTableWidgetItem(status.title()))
            btn_widget = QWidget()
            btn_layout = QHBoxLayout()
            btn_layout.setContentsMargins(5, 5, 5, 5)
            btn_approve = QPushButton("Approve")
            btn_approve.setStyleSheet("background-color: #27ae60; color: white; padding: 5px 10px; border-radius: 3px;")
            btn_approve.clicked.connect(lambda checked, rid=req_id: self.approve_request(rid, dialog))
            btn_layout.addWidget(btn_approve)
            btn_reject = QPushButton("Reject")
            btn_reject.setStyleSheet("background-color: #e74c3c; color: white; padding: 5px 10px; border-radius: 3px;")
            btn_reject.clicked.connect(lambda checked, rid=req_id: self.reject_request(rid, dialog))
            btn_layout.addWidget(btn_reject)
            btn_widget.setLayout(btn_layout)
            table.setCellWidget(row, 6, btn_widget)
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def approve_request(self, request_id, parent_dialog):
        """Approve book request."""
        success, message = approve_book_request(request_id)
        if success:
            QMessageBox.information(parent_dialog, "Success", message)
            parent_dialog.accept()
            self.manage_book_requests()
        else:
            QMessageBox.critical(parent_dialog, "Error", message)
    
    def reject_request(self, request_id, parent_dialog):
        """Reject book request."""
        reply = QMessageBox.question(parent_dialog, "Confirm",
            "Are you sure you want to reject this request?",
            QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, message = reject_book_request(request_id)
            if success:
                QMessageBox.information(parent_dialog, "Success", message)
                parent_dialog.accept()
                self.manage_book_requests()
            else:
                QMessageBox.critical(parent_dialog, "Error", message)
    
    def view_issued_books(self):
        """View all issued books."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Issued Books")
        dialog.setMinimumSize(1000, 500)
        layout = QVBoxLayout()
        title = QLabel("Currently Issued Books")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        table = QTableWidget()
        table.setColumnCount(9)
        table.setHorizontalHeaderLabels(["ID", "User Type", "Username", "Book Title", "Issue Date", "Due Date", "Return Date", "Status", "Actions"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        issued = fetch_issued_books()
        table.setRowCount(len(issued))
        for row, issue in enumerate(issued):
            issue_id, user_type, username, book_title, issue_date, due_date, return_date, status = issue
            table.setItem(row, 0, QTableWidgetItem(str(issue_id)))
            table.setItem(row, 1, QTableWidgetItem(user_type.title()))
            table.setItem(row, 2, QTableWidgetItem(username))
            table.setItem(row, 3, QTableWidgetItem(book_title))
            table.setItem(row, 4, QTableWidgetItem(issue_date))
            table.setItem(row, 5, QTableWidgetItem(due_date))
            table.setItem(row, 6, QTableWidgetItem(return_date if return_date else "Not Returned"))
            table.setItem(row, 7, QTableWidgetItem(status.title()))
            btn_widget = QWidget()
            btn_layout = QHBoxLayout()
            btn_layout.setContentsMargins(5, 5, 5, 5)
            btn_return = QPushButton("Return")
            btn_return.setStyleSheet("background-color: #3498db; color: white; padding: 5px 15px; border-radius: 3px;")
            btn_return.clicked.connect(lambda checked, iid=issue_id: self.return_book_action(iid, dialog))
            btn_layout.addWidget(btn_return)
            btn_widget.setLayout(btn_layout)
            table.setCellWidget(row, 8, btn_widget)
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def return_book_action(self, issue_id, parent_dialog):
        """Return a book."""
        reply = QMessageBox.question(parent_dialog, "Confirm Return",
            "Confirm book return?",
            QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, message = return_book(issue_id)
            if success:
                QMessageBox.information(parent_dialog, "Success", message)
                parent_dialog.accept()
                self.view_issued_books()
            else:
                QMessageBox.critical(parent_dialog, "Error", message)
    
    def librarian_browse_books(self):
        """Browse all available books with Add/Edit/Delete functionality."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Browse & Manage Books")
        dialog.setMinimumSize(1200, 600)
        layout = QVBoxLayout()
        title = QLabel("Library Books Management")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        btn_row = QHBoxLayout()
        btn_add = QPushButton("Add New Book")
        btn_add.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #2ecc71; }
        """)
        btn_add.clicked.connect(lambda: self.add_book_dialog(dialog))
        btn_row.addWidget(btn_add)
        btn_row.addStretch()
        layout.addLayout(btn_row)
        table = QTableWidget()
        table.setColumnCount(10)
        table.setHorizontalHeaderLabels(["ID", "Title", "Author", "ISBN", "Publications", "Category", "Price", "Quantity", "Available", "Actions"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        books = fetch_all_books()
        table.setRowCount(len(books))
        for row, book in enumerate(books):
            book_id, title_text, author, isbn, publications, category, price, quantity, available = book
            table.setItem(row, 0, QTableWidgetItem(str(book_id)))
            table.setItem(row, 1, QTableWidgetItem(title_text))
            table.setItem(row, 2, QTableWidgetItem(author))
            table.setItem(row, 3, QTableWidgetItem(isbn))
            table.setItem(row, 4, QTableWidgetItem(publications))
            table.setItem(row, 5, QTableWidgetItem(category))
            table.setItem(row, 6, QTableWidgetItem(f"₹{price:.2f}"))
            table.setItem(row, 7, QTableWidgetItem(str(quantity)))
            table.setItem(row, 8, QTableWidgetItem(str(available)))
            btn_widget = QWidget()
            btn_layout = QHBoxLayout()
            btn_layout.setContentsMargins(5, 5, 5, 5)
            btn_edit = QPushButton("Edit")
            btn_edit.setStyleSheet("background-color: #3498db; color: white; padding: 5px 10px; border-radius: 3px;")
            btn_edit.clicked.connect(lambda checked, b=book: self.edit_book_dialog(b, dialog))
            btn_layout.addWidget(btn_edit)
            btn_delete = QPushButton("Delete")
            btn_delete.setStyleSheet("background-color: #e74c3c; color: white; padding: 5px 10px; border-radius: 3px;")
            btn_delete.clicked.connect(lambda checked, bid=book_id: self.delete_book_confirm(bid, dialog))
            btn_layout.addWidget(btn_delete)
            btn_widget.setLayout(btn_layout)
            table.setCellWidget(row, 9, btn_widget)
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    # ========================================
    # FACULTY DASHBOARD - ALL METHODS
    # ========================================
    
    def open_faculty_dashboard(self):
        """Show faculty dashboard."""
        self.clear_panel()
        title = QLabel(f"Welcome, {self.current_user[1]}")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2980b9;")
        self.panel.layout().addWidget(title)
        subtitle = QLabel("Faculty Dashboard")
        subtitle.setFont(QFont("Segoe UI", 16))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d; margin-bottom:30px;")
        self.panel.layout().addWidget(subtitle)
        button_container = QFrame()
        button_layout = QVBoxLayout()
        button_layout.setSpacing(20)
        button_container.setLayout(button_layout)
        self.panel.layout().addWidget(button_container, alignment=Qt.AlignCenter)
        button_style = """
            QPushButton {
                background-color:#2980b9;
                color:white;
                border-radius:10px;
                font-size:16px;
                padding:15px;
                min-width:220px;
            }
            QPushButton:hover { background-color:#3498db; }
        """
        btn_browse = QPushButton("Browse Books")
        btn_browse.setStyleSheet(button_style)
        btn_browse.clicked.connect(self.browse_and_request_books)
        button_layout.addWidget(btn_browse, alignment=Qt.AlignCenter)
        btn_my_books = QPushButton("My Issued Books")
        btn_my_books.setStyleSheet(button_style)
        btn_my_books.clicked.connect(self.view_my_issued_books)
        button_layout.addWidget(btn_my_books, alignment=Qt.AlignCenter)
        btn_logout = QPushButton("Logout")
        btn_logout.setStyleSheet(button_style.replace("#2980b9", "#c0392b").replace("#3498db", "#e74c3c"))
        btn_logout.clicked.connect(self.logout)
        button_layout.addWidget(btn_logout, alignment=Qt.AlignCenter)
    
    # ========================================
    # STUDENT DASHBOARD - ALL METHODS
    # ========================================
    
    def open_student_dashboard(self):
        """Show student dashboard."""
        self.clear_panel()
        title = QLabel(f"Welcome, {self.current_user[1]}")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2980b9;")
        self.panel.layout().addWidget(title)
        subtitle = QLabel("Student Dashboard")
        subtitle.setFont(QFont("Segoe UI", 16))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d; margin-bottom:30px;")
        self.panel.layout().addWidget(subtitle)
        button_container = QFrame()
        button_layout = QVBoxLayout()
        button_layout.setSpacing(20)
        button_container.setLayout(button_layout)
        self.panel.layout().addWidget(button_container, alignment=Qt.AlignCenter)
        button_style = """
            QPushButton {
                background-color:#2980b9;
                color:white;
                border-radius:10px;
                font-size:16px;
                padding:15px;
                min-width:220px;
            }
            QPushButton:hover { background-color:#3498db; }
        """
        btn_browse = QPushButton("Browse Books")
        btn_browse.setStyleSheet(button_style)
        btn_browse.clicked.connect(self.browse_and_request_books)
        button_layout.addWidget(btn_browse, alignment=Qt.AlignCenter)
        btn_my_books = QPushButton("My Issued Books")
        btn_my_books.setStyleSheet(button_style)
        btn_my_books.clicked.connect(self.view_my_issued_books)
        button_layout.addWidget(btn_my_books, alignment=Qt.AlignCenter)
        btn_logout = QPushButton("Logout")
        btn_logout.setStyleSheet(button_style.replace("#2980b9", "#c0392b").replace("#3498db", "#e74c3c"))
        btn_logout.clicked.connect(self.logout)
        button_layout.addWidget(btn_logout, alignment=Qt.AlignCenter)
    
    def browse_and_request_books(self):
        """Browse books and request them."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Browse & Request Books")
        dialog.setMinimumSize(1100, 500)
        layout = QVBoxLayout()
        title = QLabel("Available Books")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        table = QTableWidget()
        table.setColumnCount(9)
        table.setHorizontalHeaderLabels(["ID", "Title", "Author", "ISBN", "Publications", "Category", "Price", "Available", "Actions"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        books = fetch_all_books()
        table.setRowCount(len(books))
        for row, book in enumerate(books):
            book_id, title_text, author, isbn, publications, category, price, quantity, available = book
            table.setItem(row, 0, QTableWidgetItem(str(book_id)))
            table.setItem(row, 1, QTableWidgetItem(title_text))
            table.setItem(row, 2, QTableWidgetItem(author))
            table.setItem(row, 3, QTableWidgetItem(isbn))
            table.setItem(row, 4, QTableWidgetItem(publications))
            table.setItem(row, 5, QTableWidgetItem(category))
            table.setItem(row, 6, QTableWidgetItem(f"₹{price:.2f}"))
            table.setItem(row, 7, QTableWidgetItem(str(available)))
            btn_widget = QWidget()
            btn_layout = QHBoxLayout()
            btn_layout.setContentsMargins(5, 5, 5, 5)
            btn_request = QPushButton("Request")
            btn_request.setStyleSheet("background-color: #27ae60; color: white; padding: 5px 15px; border-radius: 3px;")
            btn_request.setEnabled(available > 0)
            btn_request.clicked.connect(lambda checked, bid=book_id, btitle=title_text: self.request_book_action(bid, btitle, dialog))
            btn_layout.addWidget(btn_request)
            btn_widget.setLayout(btn_layout)
            table.setCellWidget(row, 8, btn_widget)
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def request_book_action(self, book_id, book_title, parent_dialog):
        """Request a book."""
        username = self.current_user[2]
        success, message = request_book(self.current_user_type, username, book_id, book_title)
        if success:
            QMessageBox.information(parent_dialog, "Success", message)
            parent_dialog.accept()
            self.browse_and_request_books()
        else:
            QMessageBox.warning(parent_dialog, "Request Failed", message)
    
    def view_my_issued_books(self):
        """View books issued to current user."""
        dialog = QDialog(self)
        dialog.setWindowTitle("My Issued Books")
        dialog.setMinimumSize(900, 400)
        layout = QVBoxLayout()
        title = QLabel("My Issued Books")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #2980b9; margin-bottom: 15px;")
        layout.addWidget(title)
        table = QTableWidget()
        table.setColumnCount(7)
        table.setHorizontalHeaderLabels(["ID", "Book Title", "Issue Date", "Due Date", "Return Date", "Status", "Days Left"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        username = self.current_user[2]
        issued = fetch_issued_books(username)
        table.setRowCount(len(issued))
        for row, issue in enumerate(issued):
            issue_id, user_type, username, book_title, issue_date, due_date, return_date, status = issue
            table.setItem(row, 0, QTableWidgetItem(str(issue_id)))
            table.setItem(row, 1, QTableWidgetItem(book_title))
            table.setItem(row, 2, QTableWidgetItem(issue_date))
            table.setItem(row, 3, QTableWidgetItem(due_date))
            table.setItem(row, 4, QTableWidgetItem(return_date if return_date else "Not Returned"))
            table.setItem(row, 5, QTableWidgetItem(status.title()))
            if status == 'issued':
                try:
                    due = datetime.strptime(due_date, "%Y-%m-%d")
                    today = datetime.now()
                    days_left = (due - today).days
                    days_text = f"{days_left} days" if days_left > 0 else "Overdue"
                except:
                    days_text = "N/A"
            else:
                days_text = "Returned"
            table.setItem(row, 6, QTableWidgetItem(days_text))
        layout.addWidget(table)
        btn_close = QPushButton("Close")
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 10px 30px;
            }
            QPushButton:hover { background-color: #95a5a6; }
        """)
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)
        dialog.setLayout(layout)
        dialog.exec_()
    
    # ========================================
    # HELPER METHODS
    # ========================================
    
    def logout(self):
        """Logout current user."""
        self.current_user = None
        self.current_user_type = None
        self.build_main_panel()
    
    def clear_panel(self):
        """Clear the main panel."""
        if self.panel and self.panel.layout() is not None:
            self.clear_layout(self.panel.layout())
    
    def clear_layout(self, layout):
        """Clear all widgets from a layout."""
        if layout:
            for i in reversed(range(layout.count())):
                item = layout.itemAt(i)
                widget = item.widget()
                if widget:
                    widget.setParent(None)
                else:
                    try:
                        layout.removeItem(item)
                    except Exception:
                        pass

# ========================================
# MAIN APPLICATION
# ========================================

def main():
    setup_database()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
