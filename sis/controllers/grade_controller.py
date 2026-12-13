"""Module 5 (Controller): grade entry (instructor/admin) and transcript (student)."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..models.course_model import CourseModel
from ..models.enrollment_model import EnrollmentModel
from ..models.grade_model import GradeModel
from ..models.student_model import StudentModel
from .auth import login_required, roles_required

bp = Blueprint("grades", __name__, url_prefix="/grades")


def _authorised_course(course_id):
    course = CourseModel.get(course_id) or abort(404)
    if g.user["role"] == "instructor" and course["instructor_id"] != g.user["id"]:
        abort(403)
    return course


@bp.route("/course/<int:course_id>", methods=("GET", "POST"))
@roles_required("instructor", "admin")
def course_grades(course_id):
    course = _authorised_course(course_id)
    if request.method == "POST":
        errors = 0
        for row in EnrollmentModel.for_course(course_id):
            eid = row["enrollment_id"]
            try:
                GradeModel.save(eid, request.form.get(f"cw_{eid}"), request.form.get(f"mid_{eid}"),
                                request.form.get(f"fin_{eid}"))
            except ValueError as e:
                errors += 1
                flash(f"{row['full_name']}: {e}", "danger")
        if not errors:
            flash("Grades saved.", "success")
        return redirect(url_for("grades.course_grades", course_id=course_id))
    return render_template("grades/course.html", course=course, rows=GradeModel.for_course(course_id))


@bp.route("/transcript")
@roles_required("student")
def my_transcript():
    st = StudentModel.get_by_user(g.user["id"])
    return render_template("grades/transcript.html", student=st,
                           rows=GradeModel.transcript(st["id"]), gpa=GradeModel.gpa(st["id"]))


@bp.route("/transcript/<int:student_id>")
@roles_required("admin")
def student_transcript(student_id):
    st = StudentModel.get(student_id) or abort(404)
    return render_template("grades/transcript.html", student=st,
                           rows=GradeModel.transcript(student_id), gpa=GradeModel.gpa(student_id))
