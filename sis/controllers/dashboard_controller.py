"""Dashboard (Controller): role-specific home page."""
from flask import Blueprint, g, render_template

from ..models.course_model import CourseModel
from ..models.db import get_db
from ..models.enrollment_model import EnrollmentModel
from ..models.grade_model import GradeModel
from ..models.student_model import StudentModel
from .auth import login_required

bp = Blueprint("dashboard", __name__)


@bp.route("/")
@login_required
def index():
    role = g.user["role"]
    ctx = {}
    if role == "admin":
        db = get_db()
        ctx["stats"] = {
            "Students": db.execute("SELECT COUNT(*) FROM students").fetchone()[0],
            "Instructors": db.execute("SELECT COUNT(*) FROM users WHERE role='instructor'").fetchone()[0],
            "Courses": db.execute("SELECT COUNT(*) FROM courses").fetchone()[0],
            "Enrollments": db.execute("SELECT COUNT(*) FROM enrollments").fetchone()[0],
        }
    elif role == "instructor":
        ctx["courses"] = CourseModel.list(instructor_id=g.user["id"])
    else:
        st = StudentModel.get_by_user(g.user["id"])
        ctx["student"] = st
        ctx["courses"] = EnrollmentModel.for_student(st["id"])
        ctx["credits"] = EnrollmentModel.total_credits(st["id"])
        ctx["gpa"] = GradeModel.gpa(st["id"])
    return render_template("dashboard.html", **ctx)
