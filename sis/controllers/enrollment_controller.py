"""Module 4 (Controller): course registration."""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from ..models.course_model import CourseModel
from ..models.enrollment_model import MAX_CREDITS, EnrollmentModel
from ..models.student_model import StudentModel
from .auth import roles_required

bp = Blueprint("enrollments", __name__, url_prefix="/enrollment")


def _student_for_request():
    """Students act on themselves; admins pick a student via the form/query string."""
    if g.user["role"] == "student":
        return StudentModel.get_by_user(g.user["id"])
    sid = request.values.get("student_id", type=int)
    return StudentModel.get(sid) if sid else None


@bp.route("/")
@roles_required("student", "admin")
def index():
    student = _student_for_request()
    enrolled_ids = set()
    mine = []
    if student:
        mine = EnrollmentModel.for_student(student["id"])
        enrolled_ids = {c["id"] for c in mine}
    return render_template("enrollments/index.html", student=student, mine=mine,
                           catalog=CourseModel.list(), enrolled_ids=enrolled_ids,
                           students=StudentModel.list() if g.user["role"] == "admin" else [],
                           credits=EnrollmentModel.total_credits(student["id"]) if student else 0,
                           max_credits=MAX_CREDITS)


@bp.route("/register", methods=("POST",))
@roles_required("student", "admin")
def register():
    student = _student_for_request()
    if not student:
        flash("Select a student first.", "warning")
        return redirect(url_for("enrollments.index"))
    try:
        EnrollmentModel.enroll(student["id"], request.form.get("course_id", type=int))
        flash("Registered successfully.", "success")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("enrollments.index", student_id=student["id"]))


@bp.route("/drop", methods=("POST",))
@roles_required("student", "admin")
def drop():
    student = _student_for_request()
    if student:
        EnrollmentModel.drop(student["id"], request.form.get("course_id", type=int))
        flash("Course dropped.", "info")
    return redirect(url_for("enrollments.index", student_id=student["id"] if student else None))
