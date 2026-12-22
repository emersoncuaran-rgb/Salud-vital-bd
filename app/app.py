from flask import Flask, render_template, request, redirect, url_for, session, flash
from backend.config import Config
from backend.auth import iniciar_sesion, cerrar_sesion, role_required
from backend.db import query_all
from routes.reportes import reportes_bp
from backend.blueprints.catalogos import catalogos_bp
from backend.blueprints.citas import citas_bp
from backend.blueprints.facturacion import facturacion_bp
from backend.blueprints.pacientes import pacientes_bp
from backend.blueprints.medicos import medicos_bp

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

# Perfiles de acceso en la capa de aplicacion (HU-23; sin tabla USUARIO en el MER)
CUENTAS_DEMO = {
    "recepcion": {"clave": "1234", "rol": "recepcionista", "nombre": "Recepción"},
    "admin": {"clave": "1234", "rol": "administrador", "nombre": "Administrador"},
    "direccion": {"clave": "1234", "rol": "direccion", "nombre": "Dirección"},
}

app.register_blueprint(reportes_bp)
app.register_blueprint(catalogos_bp)
app.register_blueprint(citas_bp)
app.register_blueprint(facturacion_bp)
app.register_blueprint(pacientes_bp)
app.register_blueprint(medicos_bp)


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
            iniciar_sesion(usuario, cuenta["rol"], cuenta["nombre"])
            flash(f"Sesión iniciada como {cuenta['nombre']}.", "ok")
            return redirect(url_for("inicio_por_rol"))

        flash("Usuario o contraseña incorrectos.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    cerrar_sesion()
    flash("Sesión cerrada correctamente.", "ok")
    return redirect(url_for("login"))


@app.route("/recepcion")
@role_required("recepcionista")
def panel_recepcion():
    especialidades = query_all("SELECT id_especialidad, nombre FROM especialidad WHERE estado = 'Activo' ORDER BY nombre;")
    tipos_consulta = query_all("SELECT id_tipo_consulta, nombre, costo_base FROM tipo_consulta WHERE estado = 'Activo' ORDER BY id_tipo_consulta;")
    aseguradoras = query_all("SELECT id_aseguradora, nombre FROM aseguradora WHERE estado = 'Activo' ORDER BY nombre;")
    convenios = query_all("SELECT id_convenio, empresa, pct_descuento FROM convenio WHERE estado = 'Activo' ORDER BY empresa;")
    servicios = query_all("SELECT id_servicio, nombre, costo_unitario FROM servicio_adicional WHERE estado = 'Activo' ORDER BY nombre;")
    return render_template(
        "recepcion/panel.html",
        especialidades=especialidades,
        tipos_consulta=tipos_consulta,
        aseguradoras=aseguradoras,
        convenios=convenios,
        servicios=servicios,
    )


@app.route("/admin")
@role_required("administrador")
def panel_admin():
    especialidades = query_all("SELECT id_especialidad, nombre, estado FROM especialidad ORDER BY nombre;")
    return render_template("admin/panel.html", especialidades=especialidades)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
