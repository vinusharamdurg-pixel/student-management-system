"""
db.py
Handles the SQLite connection and all CRUD (Create, Read, Update, Delete)
operations for the Student Management System.

No installation needed - SQLite comes built into Python.
"""

import sqlite3
import re

DB_FILE = "student_management.db"


def connect():
    connection = sqlite3.connect(DB_FILE)
    return connection


def initialize_database():
    connection = connect()
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_number TEXT NOT NULL UNIQUE,
            course TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT
        )
    """)
    connection.commit()
    connection.close()


def is_valid_email(email):
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None


def is_valid_phone(phone):
    """Phone is optional, but if provided it must be exactly 10 digits."""
    if not phone:
        return True
    return re.match(r"^\d{10}$", phone) is not None


def add_student(name, roll_number, course, email, phone):
    if not name or not roll_number or not course or not email:
        return False, "Name, roll number, course, and email are required."
    if not is_valid_email(email):
        return False, "Invalid email format."

    if not is_valid_phone(phone):
        return False, "Phone number must be exactly 10 digits."

    connection = connect()
    try:
        cursor = connection.cursor()
        query = """INSERT INTO students (name, roll_number, course, email, phone)
                   VALUES (?, ?, ?, ?, ?)"""
        cursor.execute(query, (name, roll_number, course, email, phone))
        connection.commit()
        return True, f"Student '{name}' added successfully."
    except sqlite3.IntegrityError:
        return False, f"A student with roll number '{roll_number}' already exists."
    except sqlite3.Error as e:
        return False, f"Error adding student: {e}"
    finally:
        connection.close()


def view_all_students():
    connection = connect()
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT id, name, roll_number, course, email, phone FROM students ORDER BY id DESC")
        return cursor.fetchall()
    except sqlite3.Error as e:
        print(f"Error fetching students: {e}")
        return []
    finally:
        connection.close()


def search_student(roll_number):
    connection = connect()
    try:
        cursor = connection.cursor()
        query = "SELECT id, name, roll_number, course, email, phone FROM students WHERE roll_number = ?"
        cursor.execute(query, (roll_number,))
        return cursor.fetchone()
    except sqlite3.Error as e:
        print(f"Error searching student: {e}")
        return None
    finally:
        connection.close()


def get_student_by_id(student_id):
    connection = connect()
    try:
        cursor = connection.cursor()
        query = "SELECT id, name, roll_number, course, email, phone FROM students WHERE id = ?"
        cursor.execute(query, (student_id,))
        return cursor.fetchone()
    except sqlite3.Error as e:
        print(f"Error fetching student: {e}")
        return None
    finally:
        connection.close()


def update_student(roll_number, name=None, course=None, email=None, phone=None):
    existing = search_student(roll_number)
    if existing is None:
        return False, f"No student found with roll number '{roll_number}'."

    if email and not is_valid_email(email):
        return False, "Invalid email format."

    if phone and not is_valid_phone(phone):
        return False, "Phone number must be exactly 10 digits."

    fields = []
    values = []
    if name:
        fields.append("name = ?")
        values.append(name)
    if course:
        fields.append("course = ?")
        values.append(course)
    if email:
        fields.append("email = ?")
        values.append(email)
    if phone is not None:
        fields.append("phone = ?")
        values.append(phone)

    if not fields:
        return False, "No fields provided to update."

    values.append(roll_number)

    connection = connect()
    try:
        cursor = connection.cursor()
        query = f"UPDATE students SET {', '.join(fields)} WHERE roll_number = ?"
        cursor.execute(query, tuple(values))
        connection.commit()
        return True, f"Student '{roll_number}' updated successfully."
    except sqlite3.Error as e:
        return False, f"Error updating student: {e}"
    finally:
        connection.close()


def delete_student(roll_number):
    existing = search_student(roll_number)
    if existing is None:
        return False, f"No student found with roll number '{roll_number}'."

    connection = connect()
    try:
        cursor = connection.cursor()
        query = "DELETE FROM students WHERE roll_number = ?"
        cursor.execute(query, (roll_number,))
        connection.commit()
        return True, f"Student '{roll_number}' deleted successfully."
    except sqlite3.Error as e:
        return False, f"Error deleting student: {e}"
    finally:
        connection.close()