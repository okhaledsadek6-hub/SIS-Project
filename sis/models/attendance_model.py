"""Module 6 (Model): attendance tracking."""
from datetime import date, datetime

from .db import get_db

STATUSES = ("present", "absent", "late", "excused")


class AttendanceModel:
    @staticmethod
    def parse_date(value):
        try:
            d = datetime.strptime(value, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            raise ValueError("Date must be in YYYY-MM-DD format.")
        if d > date.today():
            raise ValueError("Attendance cannot be recorded for a future date.")
        return d.isoformat()

    @staticmethod
    def mark(enrollment_id, session_date, status):
        if status not in STATUSES:
            raise ValueError("Invalid attendance status.")
        session_date = AttendanceModel.parse_date(session_date)
        db = get_db()
        db.execute(
            """INSERT INTO attendance (enrollment_id, session_date, status) VALUES (?,?,?)
               ON CONFLICT(enrollment_id, session_date) DO UPDATE SET status = excluded.status""",
            (enrollment_id, session_date, status),
        )
        db.commit()

    @staticmethod
    def for_course_date(course_id, session_date):
        return get_db().execute(
            """SELECT e.id AS enrollment_id, s.student_code, u.full_name, a.status
               FROM enrollments e JOIN students s ON s.id = e.student_id
               JOIN users u ON u.id = s.user_id
               LEFT JOIN attendance a ON a.enrollment_id = e.id AND a.session_date = ?
               WHERE e.course_id = ? ORDER BY u.full_name""",
            (session_date, course_id),
        ).fetchall()

    @staticmethod
    def summary_for_student(student_id):
        rows = get_db().execute(
            """SELECT c.code, c.title,
                      SUM(a.status = 'present') AS present, SUM(a.status = 'late') AS late,
                      SUM(a.status = 'absent') AS absent, SUM(a.status = 'excused') AS excused,
                      COUNT(a.id) AS sessions
               FROM enrollments e JOIN courses c ON c.id = e.course_id
               LEFT JOIN attendance a ON a.enrollment_id = e.id
               WHERE e.student_id = ? GROUP BY c.id ORDER BY c.code""",
            (student_id,),
        ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            for k in ("present", "late", "absent", "excused"):
                d[k] = d[k] or 0
            attended = d["present"] + d["late"] + d["excused"]
            d["percentage"] = round(100 * attended / d["sessions"], 1) if d["sessions"] else None
            out.append(d)
        return out
