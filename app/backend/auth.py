from functools import wraps
from flask import session, redirect, url_for, flash, jsonify, request


def _es_api():
    return request.path.startswith("/api/")


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("rol"):
            if _es_api():
                return jsonify({"error": "Autenticación requerida."}), 401
            flash("Debes iniciar sesión para continuar.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            rol = session.get("rol")
            if not rol:
                if _es_api():
                    return jsonify({"error": "Autenticación requerida."}), 401
                flash("Debes iniciar sesión para continuar.", "error")
                return redirect(url_for("login"))
            if rol not in roles:
                if _es_api():
                    return jsonify({"error": "No tienes permisos para realizar esta acción."}), 403
                flash("No tienes permisos para acceder a esa sección.", "error")
                return redirect(url_for("inicio_por_rol"))
            return f(*args, **kwargs)
        return wrapper
    return decorator


def iniciar_sesion(usuario, rol, nombre_perfil=None):
    session["usuario"] = usuario
    session["rol"] = rol
    session["nombre_perfil"] = nombre_perfil or rol.capitalize()


def cerrar_sesion():
    session.clear()
