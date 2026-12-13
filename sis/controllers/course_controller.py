"""Module 3 (Controller): course management."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..models.course_model import CourseModel
from ..models.enrollment_model import EnrollmentModel
from ..models.user_model import UserModel
from .auth import login_required, roles_required

bp = Blueprint("courses", __name__, url_prefix="/courses")


def _args(form):
    instructor = form.get("instructor_id")
    return (form.get("code", ""), form.get("title", ""), form.get("credits"), form.get("capacity"),
            form.get("semester", ""), int(instructor) if instructor else None)


@bp.route("/")
@login_required
def index():
    q = request.args.get("q", "")
    inst = g.user["id"] if g.user["role"] == "instructor" else None
    return render_template("courses/list.html", courses=CourseModel.list(q, inst), q=q)


@bp.route("/new", methods=("GET", "POST"))
@roles_required("admin")
def create():
    if request.method == "POST":
        try:
            CourseModel.create(*_args(request.form))
            flash("Course created.", "success")
            return redirect(url_for("courses.index"))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("courses/form.html", course=None, form=request.form,
                           instructors=UserModel.list_by_role("instructor"))


@bp.route("/<int:course_id>/edit", methods=("GET", "POST"))
@roles_required("admin")
def edit(course_id):
    course = CourseModel.get(course_id) or abort(404)
    if request.method == "POST":
        try:
            CourseModel.update(course_id, *_args(request.form))
            flash("Course updated.", "success")
            return redirect(url_for("courses.index"))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("courses/form.html", course=course,
                           form=request.form if request.method == "POST" else dict(course),
                           instructors=UserModel.list_by_role("instructor"))


@bp.route("/<int:course_id>/delete", methods=("POST",))
@roles_required("admin")
def delete(course_id):
    CourseModel.delete(course_id)
    flash("Course deleted.", "info")
    return redirect(url_for("courses.index"))


@bp.route("/<int:course_id>")
@login_required
def detail(course_id):
    course = CourseModel.get(course_id) or abort(404)
    if g.user["role"] == "instructor" and course["instructor_id"] != g.user["id"]:
        abort(403)
    roster = EnrollmentModel.for_course(course_id) if g.user["role"] != "student" else []
    return render_template("courses/detail.html", course=course, roster=roster)
