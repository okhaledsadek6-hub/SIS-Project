"""Module 2 (Model): student records."""
import sqlite3

from .db import get_db
from .user_model import UserModel


class StudentModel:
    BASE = """SELECT s.*, u.username, u.full_name, u.email
              FROM students s JOIN users u ON u.id = s.user_id"""

    @staticmethod
    def list(search=""):
        like = f"%{search.strip()}%"
        return get_db().execute(
            StudentModel.BASE
            + " WHERE u.full_name LIKE ? OR s.student_code LIKE ? OR s.department LIKE ? ORDER BY s.student_code",
            (like, like, like),
        ).fetchall()

    @staticmethod
    def get(student_id):
        return get_db().execute(StudentModel.BASE + " WHERE s.id = ?", (student_id,)).fetchone()

    @staticmethod
    def get_by_user(user_id):
        return get_db().execute(StudentModel.BASE + " WHERE s.user_id = ?", (user_id,)).fetchone()

    @staticmethod
    def _next_code():
        row = get_db().execute("SELECT COALESCE(MAX(id), 0) + 1 AS n FROM students").fetchone()
        return f"2026{row['n']:04d}"

    @staticmethod
    def _validate(department, level, phone):
        if not department:
            raise ValueError("Department is required.")
        try:
            level = int(level)
        except (TypeError, ValueError):
            raise ValueError("Level must be a number between 1 and 5.")
        if not 1 <= level <= 5:
            raise ValueError("Level must be between 1 and 5.")
        if phone and not phone.replace("+", "").replace(" ", "").isdigit():
            raise ValueError("Phone number may only contain digits.")
        return level

    @staticmethod
    def create(username, password, full_name, email, department, level, phone="", birth_date=""):
        level = StudentModel._validate(department, level, phone)
        db = get_db()
        try:
            user_id = UserModel.create(username, password, "student", full_name, email, commit=False)
            db.execute(
                "INSERT INTO students (user_id, student_code, department, level, phone, birth_date) VALUES (?,?,?,?,?,?)",
                (user_id, StudentModel._next_code(), department.strip(), level, phone, birth_date),
            )
            db.commit()
        except (ValueError, sqlite3.IntegrityError):
            db.rollback()
            raise
        return StudentModel.get_by_user(user_id)["id"]

    @staticmethod
    def update(student_id, full_name, email, department, level, phone="", birth_date=""):
        st = StudentModel.get(student_id)
        if not st:
            raise ValueError("Student not found.")
        level = StudentModel._validate(department, level, phone)
        UserModel.validate(st["username"], full_name, email, require_password=False)
        db = get_db()
        try:
            db.execute("UPDATE users SET full_name = ?, email = ? WHERE id = ?", (full_name.strip(), email.strip(), st["user_id"]))
            db.execute(
                "UPDATE students SET department = ?, level = ?, phone = ?, birth_date = ? WHERE id = ?",
                (department.strip(), level, phone, birth_date, student_id),
            )
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            raise ValueError("Email already used by another account.")

    @staticmethod
    def delete(student_id):
        st = StudentModel.get(student_id)
        if st:
            db = get_db()
            db.execute("DELETE FROM users WHERE id = ?", (st["user_id"],))  # cascades to student rows
            db.commit()
