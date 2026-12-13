"""Module 4 (Model): course registration with business rules."""
import sqlite3

from .db import get_db

MAX_CREDITS = 18


class EnrollmentModel:
    @staticmethod
    def enroll(student_id, course_id):
        db = get_db()
        course = db.execute(
            "SELECT c.*, (SELECT COUNT(*) FROM enrollments WHERE course_id = c.id) AS enrolled FROM courses c WHERE c.id = ?",
            (course_id,),
        ).fetchone()
        if not course:
            raise ValueError("Course not found.")
        if db.execute("SELECT 1 FROM enrollments WHERE student_id=? AND course_id=?", (student_id, course_id)).fetchone():
            raise ValueError("Student is already enrolled in this course.")
        if course["enrolled"] >= course["capacity"]:
            raise ValueError("Course is full.")
        total = EnrollmentModel.total_credits(student_id)
        if total + course["credits"] > MAX_CREDITS:
            raise ValueError(f"Credit limit exceeded (maximum {MAX_CREDITS} credits).")
        try:
            cur = db.execute("INSERT INTO enrollments (student_id, course_id) VALUES (?,?)", (student_id, course_id))
            db.execute("INSERT INTO grades (enrollment_id) VALUES (?)", (cur.lastrowid,))
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            raise ValueError("Could not complete the enrollment.")
        return cur.lastrowid

    @staticmethod
    def drop(student_id, course_id):
        db = get_db()
        db.execute("DELETE FROM enrollments WHERE student_id=? AND course_id=?", (student_id, course_id))
        db.commit()

    @staticmethod
    def total_credits(student_id):
        row = get_db().execute(
            """SELECT COALESCE(SUM(c.credits), 0) AS t FROM enrollments e
               JOIN courses c ON c.id = e.course_id WHERE e.student_id = ?""",
            (student_id,),
        ).fetchone()
        return row["t"]

    @staticmethod
    def for_student(student_id):
        return get_db().execute(
            """SELECT e.id AS enrollment_id, e.enrolled_on, c.*, u.full_name AS instructor_name
               FROM enrollments e JOIN courses c ON c.id = e.course_id
               LEFT JOIN users u ON u.id = c.instructor_id
               WHERE e.student_id = ? ORDER BY c.code""",
            (student_id,),
        ).fetchall()

    @staticmethod
    def for_course(course_id):
        return get_db().execute(
            """SELECT e.id AS enrollment_id, s.id AS student_id, s.student_code, u.full_name
               FROM enrollments e JOIN students s ON s.id = e.student_id
               JOIN users u ON u.id = s.user_id
               WHERE e.course_id = ? ORDER BY u.full_name""",
            (course_id,),
        ).fetchall()

    @staticmethod
    def get(enrollment_id):
        return get_db().execute(
            """SELECT e.*, c.instructor_id, c.code AS course_code, c.title AS course_title
               FROM enrollments e JOIN courses c ON c.id = e.course_id WHERE e.id = ?""",
            (enrollment_id,),
        ).fetchone()
