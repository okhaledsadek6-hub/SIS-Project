"""Access-control helpers shared by controllers."""
from functools import wraps

from flask import abort, g, redirect, session, url_for

from ..models.user_model import UserModel


def current_user():
    uid = session.get("user_id")
    return UserModel.get(uid) if uid else None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if user is None:
            return redirect(url_for("auth.login"))
        g.user = user
        return view(*args, **kwargs)
    return wrapped


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if g.user["role"] not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator
