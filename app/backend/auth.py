from functools import wraps
from flask import session, redirect, url_for, flash, abort


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_role" not in session:
            flash("Debes iniciar sesión.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if session.get("user_role") not in roles:
                abort(403)
            return f(*args, **kwargs)
        return wrapper
    return decorator


def iniciar_sesion(usuario, rol):
    session["user_name"] = usuario
    session["user_role"] = rol


def cerrar_sesion():
    session.clear()