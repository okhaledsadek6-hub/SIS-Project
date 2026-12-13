"""Module 1 (Controller): login, logout, change password."""
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from ..models.user_model import UserModel
from .auth import login_required

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        selected_role = (request.form.get("role") or "").strip()
        user = UserModel.authenticate(request.form.get("username"), request.form.get("password"))
        if user and (not selected_role or user["role"] == selected_role):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard.index"))
        flash("Invalid username, password, or selected role.", "danger")
    return render_template("auth/login.html")


@bp.route("/logout", methods=("POST",))
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@bp.route("/password", methods=("GET", "POST"))
@login_required
def change_password():
    if request.method == "POST":
        try:
            UserModel.change_password(g.user["id"], request.form.get("old"), request.form.get("new"))
            flash("Password changed.", "success")
            return redirect(url_for("dashboard.index"))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("auth/password.html")