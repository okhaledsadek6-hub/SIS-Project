"""Module 3 (Model): course catalogue."""
import sqlite3

from .db import get_db


class CourseModel:
    BASE = """SELECT c.*, u.full_name AS instructor_name,
                     (SELECT COUNT(*) FROM enrollments e WHERE e.course_id = c.id) AS enrolled
              FROM courses c LEFT JOIN users u ON u.id = c.instructor_id"""

    @staticmethod
    def list(search="", instructor_id=None):
        like = f"%{search.strip()}%"
        sql = CourseModel.BASE + " WHERE (c.code LIKE ? OR c.title LIKE ?)"
        args = [like, like]
        if instructor_id:
            sql += " AND c.instructor_id = ?"
            args.append(instructor_id)
        return get_db().execute(sql + " ORDER BY c.code", args).fetchall()

    @staticmethod
    def get(course_id):
        return get_db().execute(CourseModel.BASE + " WHERE c.id = ?", (course_id,)).fetchone()

    @staticmethod
    def _clean(code, title, credits, capacity, semester):
        if not code or not title or not semester:
            raise ValueError("Code, title and semester are required.")
        try:
            credits, capacity = int(credits), int(capacity)
        except (TypeError, ValueError):
            raise ValueError("Credits and capacity must be numbers.")
        if not 1 <= credits <= 6:
            raise ValueError("Credits must be between 1 and 6.")
        if capacity < 1:
            raise ValueError("Capacity must be at least 1.")
        return code.strip().upper(), title.strip(), credits, capacity, semester.strip()

    @staticmethod
    def create(code, title, credits, capacity, semester, instructor_id=None):
        code, title, credits, capacity, semester = CourseModel._clean(code, title, credits, capacity, semester)
        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO courses (code, title, credits, capacity, semester, instructor_id) VALUES (?,?,?,?,?,?)",
                (code, title, credits, capacity, semester, instructor_id or None),
            )
            db.commit()
        except sqlite3.IntegrityError:
            raise ValueError("A course with this code already exists.")
        return cur.lastrowid

    @staticmethod
    def update(course_id, code, title, credits, capacity, semester, instructor_id=None):
        code, title, credits, capacity, semester = CourseModel._clean(code, title, credits, capacity, semester)
        course = CourseModel.get(course_id)
        if not course:
            raise ValueError("Course not found.")
        if capacity < course["enrolled"]:
            raise ValueError("Capacity cannot be lower than the number of enrolled students.")
        db = get_db()
        try:
            db.execute(
                "UPDATE courses SET code=?, title=?, credits=?, capacity=?, semester=?, instructor_id=? WHERE id=?",
                (code, title, credits, capacity, semester, instructor_id or None, course_id),
            )
            db.commit()
        except sqlite3.IntegrityError:
            raise ValueError("A course with this code already exists.")

    @staticmethod
    def delete(course_id):
        db = get_db()
        db.execute("DELETE FROM courses WHERE id = ?", (course_id,))
        db.commit()
