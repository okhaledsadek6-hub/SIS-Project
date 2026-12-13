"""Module 1 (Model): users and authentication."""
import re
import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ROLES = ("admin", "instructor", "student")


class UserModel:
    @staticmethod
    def get(user_id):
        return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    @staticmethod
    def get_by_username(username):
        return get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()

    @staticmethod
    def authenticate(username, password):
        user = UserModel.get_by_username((username or "").strip())
        if user and check_password_hash(user["password_hash"], password or ""):
            return user
        return None

    @staticmethod
    def validate(username, full_name, email, password=None, require_password=True):
        if not username or not full_name or not email:
            raise ValueError("Username, full name and email are required.")
        if not EMAIL_RE.match(email):
            raise ValueError("Email address is not valid.")
        if require_password and (not password or len(password) < 6):
            raise ValueError("Password must be at least 6 characters.")

    @staticmethod
    def create(username, password, role, full_name, email, commit=True):
        if role not in ROLES:
            raise ValueError("Invalid role.")
        UserModel.validate(username, full_name, email, password)
        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO users (username, password_hash, role, full_name, email) VALUES (?,?,?,?,?)",
                (username.strip(), generate_password_hash(password), role, full_name.strip(), email.strip()),
            )
        except sqlite3.IntegrityError:
            raise ValueError("Username or email already exists.")
        if commit:
            db.commit()
        return cur.lastrowid

    @staticmethod
    def list_by_role(role):
        return get_db().execute(
            "SELECT * FROM users WHERE role = ? ORDER BY full_name", (role,)
        ).fetchall()

    @staticmethod
    def change_password(user_id, old, new):
        user = UserModel.get(user_id)
        if not user or not check_password_hash(user["password_hash"], old or ""):
            raise ValueError("Current password is incorrect.")
        if not new or len(new) < 6:
            raise ValueError("New password must be at least 6 characters.")
        db = get_db()
        db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(new), user_id))
        db.commit()
