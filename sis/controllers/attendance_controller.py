"""Module 6 (Controller): attendance."""
from datetime import date

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..models.attendance_model import STATUSES, AttendanceModel
from ..models.course_model import CourseModel
from ..models.enrollment_model import EnrollmentModel
from ..models.student_model import StudentModel
from .auth import roles_required

bp = Blueprint("attendance", __name__, url_prefix="/attendance")


@bp.route("/course/<int:course_id>", methods=("GET", "POST"))
@roles_required("instructor", "admin")
def course_attendance(course_id):
    course = CourseModel.get(course_id) or abort(404)
    if g.user["role"] == "instructor" and course["instructor_id"] != g.user["id"]:
        abort(403)
    session_date = request.values.get("session_date") or date.today().isoformat()
    if request.method == "POST":
        try:
            for row in EnrollmentModel.for_course(course_id):
                status = request.form.get(f"status_{row['enrollment_id']}")
                if status:
                    AttendanceModel.mark(row["enrollment_id"], session_date, status)
            flash("Attendance saved.", "success")
        except ValueError as e:
            flash(str(e), "danger")
        return redirect(url_for("attendance.course_attendance", course_id=course_id, session_date=session_date))
    return render_template("attendance/course.html", course=course, session_date=session_date,
                           rows=AttendanceModel.for_course_date(course_id, session_date), statuses=STATUSES)


@bp.route("/me")
@roles_required("student")
def my_attendance():
    st = StudentModel.get_by_user(g.user["id"])
    return render_template("attendance/summary.html", student=st,
                           rows=AttendanceModel.summary_for_student(st["id"]))


@bp.route("/student/<int:student_id>")
@roles_required("admin")
def student_attendance(student_id):
    st = StudentModel.get(student_id) or abort(404)
    return render_template("attendance/summary.html", student=st,
                           rows=AttendanceModel.summary_for_student(student_id))
