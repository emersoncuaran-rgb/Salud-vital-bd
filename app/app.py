import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from dotenv import load_dotenv
from routes.reportes import reportes_bp


from backend.blueprints.catalogos import catalogos_bp
from backend.blueprints.citas import citas_bp
from backend.blueprints.facturacion import facturacion_bp


load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "salud_vital_clave_local")

# Perfiles de acceso definidos en la capa de aplicacion (HU-23)
CUENTAS_DEMO = {
    "recepcion": {"clave": "1234", "rol": "recepcionista", "nombre": "Recepción"},
    "admin": {"clave": "1234", "rol": "administrador", "nombre": "Administrador"},
    "direccion": {"clave": "1234", "rol": "direccion", "nombre": "Dirección"},
}

app.register_blueprint(reportes_bp)
app.register_blueprint(catalogos_bp)
app.register_blueprint(citas_bp)
app.register_blueprint(facturacion_bp)

@app.route("/")
def inicio_por_rol():
    rol = session.get("rol")
    if rol == "recepcionista":
        return redirect(url_for("panel_recepcion"))
    if rol == "administrador":
        return redirect(url_for("panel_admin"))
    if rol == "direccion":
        return redirect(url_for("reportes.panel_direccion"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip().lower()
        clave = request.form.get("clave", "").strip()
        cuenta = CUENTAS_DEMO.get(usuario)

        if cuenta and cuenta["clave"] == clave:
            session["usuario"] = usuario
            session["rol"] = cuenta["rol"]
            session["nombre_perfil"] = cuenta["nombre"]
            flash(f"Sesión iniciada como {cuenta['nombre']}.", "ok")
            return redirect(url_for("inicio_por_rol"))

        flash("Usuario o contraseña incorrectos.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "ok")
    return redirect(url_for("login"))


@app.route("/recepcion")
def panel_recepcion():
    if not session.get("rol"):
        return redirect(url_for("login"))
    if session.get("rol") != "recepcionista":
        flash("Acceso restringido al perfil de Recepción.", "error")
        return redirect(url_for("inicio_por_rol"))
    return render_template("recepcion/panel.html")


@app.route("/admin")
def panel_admin():
    if not session.get("rol"):
        return redirect(url_for("login"))
    if session.get("rol") != "administrador":
        flash("Acceso restringido al perfil de Administración.", "error")
        return redirect(url_for("inicio_por_rol"))
    return render_template("admin/panel.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
