"""Application factory (Design pattern: Factory Method)."""
import os
import secrets

from flask import Flask, abort, request, session

from .models import db


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SIS_SECRET", "dev-secret-change-me"),
        DATABASE=os.path.join(app.instance_path, "sis.sqlite"),
    )
    if config:
        app.config.update(config)
    os.makedirs(app.instance_path, exist_ok=True)

    app.teardown_appcontext(db.close_db)

    @app.before_request
    def csrf_protect():
        if "_csrf" not in session:
            session["_csrf"] = secrets.token_hex(16)
        if request.method == "POST" and not app.config.get("TESTING_NO_CSRF"):
            if request.form.get("_csrf") != session["_csrf"]:
                abort(400, "Invalid CSRF token")

    @app.context_processor
    def inject_globals():
        return {"csrf_token": session.get("_csrf", ""), "current_user": _current_user()}

    from .controllers import (attendance_controller, auth_controller, course_controller,
                              dashboard_controller, enrollment_controller, grade_controller,
                              student_controller)
    for module in (auth_controller, dashboard_controller, student_controller, course_controller,
                   enrollment_controller, grade_controller, attendance_controller):
        app.register_blueprint(module.bp)

    @app.errorhandler(403)
    def forbidden(_e):
        return app.jinja_env.get_template("error.html").render(code=403, message="You do not have permission to view this page.", **inject_globals()), 403

    @app.errorhandler(404)
    def not_found(_e):
        return app.jinja_env.get_template("error.html").render(code=404, message="Page not found.", **inject_globals()), 404

    @app.errorhandler(400)
    def bad_request(e):
        return app.jinja_env.get_template("error.html").render(code=400, message=str(e.description), **inject_globals()), 400

    @app.cli.command("init-db")
    def init_db_command():
        """Create tables and load demo data."""
        from .seed import seed
        db.init_db()
        seed()
        print("Database initialised with demo data.")

    return app


def _current_user():
    from .models.user_model import UserModel
    uid = session.get("user_id")
    return UserModel.get(uid) if uid else None
