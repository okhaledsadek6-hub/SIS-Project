"""Module 2 (Controller): student management (admin) and own profile (student)."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..models.enrollment_model import EnrollmentModel
from ..models.grade_model import GradeModel
from ..models.student_model import StudentModel
from .auth import login_required, roles_required

bp = Blueprint("students", __name__, url_prefix="/students")

FIELDS = ("full_name", "email", "department", "level", "phone", "birth_date")


@bp.route("/")
@roles_required("admin")
def index():
    q = request.args.get("q", "")
    return render_template("students/list.html", students=StudentModel.list(q), q=q)


@bp.route("/new", methods=("GET", "POST"))
@roles_required("admin")
def create():
    form = request.form
    if request.method == "POST":
        try:
            StudentModel.create(form.get("username", "").strip(), form.get("password"),
                                form.get("full_name", ""), form.get("email", ""),
                                form.get("department", ""), form.get("level"),
                                form.get("phone", ""), form.get("birth_date", ""))
            flash("Student created.", "success")
            return redirect(url_for("students.index"))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("students/form.html", student=None, form=form)


@bp.route("/<int:student_id>/edit", methods=("GET", "POST"))
@roles_required("admin")
def edit(student_id):
    st = StudentModel.get(student_id) or abort(404)
    if request.method == "POST":
        try:
            StudentModel.update(student_id, *(request.form.get(f, "") for f in FIELDS))
            flash("Student updated.", "success")
            return redirect(url_for("students.index"))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("students/form.html", student=st, form=request.form if request.method == "POST" else dict(st))


@bp.route("/<int:student_id>/delete", methods=("POST",))
@roles_required("admin")
def delete(student_id):
    StudentModel.delete(student_id)
    flash("Student deleted.", "info")
    return redirect(url_for("students.index"))


@bp.route("/<int:student_id>")
@login_required
def profile(student_id):
    st = StudentModel.get(student_id) or abort(404)
    if g.user["role"] == "student" and st["user_id"] != g.user["id"]:
        abort(403)
    if g.user["role"] == "instructor":
        abort(403)
    return render_template("students/profile.html", student=st,
                           courses=EnrollmentModel.for_student(student_id),
                           gpa=GradeModel.gpa(student_id))


@bp.route("/me")
@roles_required("student")
def me():
    st = StudentModel.get_by_user(g.user["id"])
    return redirect(url_for("students.profile", student_id=st["id"]))
