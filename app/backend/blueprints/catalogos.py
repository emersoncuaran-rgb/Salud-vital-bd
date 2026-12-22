from decimal import Decimal, InvalidOperation
from flask import Blueprint, request, jsonify
from psycopg2 import Error
from backend.auth import login_required, role_required
from backend.db import query_all, execute

catalogos_bp = Blueprint("catalogos", __name__, url_prefix="/api/catalogos")

ESTADOS_CAT = {"Activo", "Inactivo"}


@catalogos_bp.get("/especialidades")
@login_required
def listar_especialidades():
    return jsonify(query_all("SELECT id_especialidad, nombre, estado FROM especialidad ORDER BY nombre;"))


@catalogos_bp.post("/especialidades")
@role_required("administrador")
def crear_especialidad():
    data = request.get_json() or {}
    nombre = (data.get("nombre") or "").strip()
    if not nombre:
        return jsonify({"error": "El nombre de la especialidad es obligatorio."}), 400
    try:
        row = execute(
            "INSERT INTO especialidad (nombre, estado) VALUES (%s, 'Activo') RETURNING id_especialidad, nombre, estado;",
            (nombre,),
            returning=True,
        )
        return jsonify(row), 201
    except Error as e:
        return jsonify({"error": str(e)}), 400


@catalogos_bp.patch("/especialidades/<int:id_esp>")
@role_required("administrador")
def actualizar_especialidad(id_esp):
    data = request.get_json() or {}
    nombre = (data.get("nombre") or "").strip() or None
    estado = (data.get("estado") or "").strip() or None
    if estado and estado not in ESTADOS_CAT:
        return jsonify({"error": "Estado inválido. Use Activo o Inactivo."}), 400
    try:
        row = execute(
            """
            UPDATE especialidad
            SET nombre = COALESCE(%s, nombre),
                estado = COALESCE(%s, estado)
            WHERE id_especialidad = %s
            RETURNING id_especialidad, nombre, estado;
            """,
            (nombre, estado, id_esp),
            returning=True,
        )
        if not row:
            return jsonify({"error": "Especialidad no encontrada."}), 404
        return jsonify(row)
    except Error as e:
        return jsonify({"error": str(e)}), 400


@catalogos_bp.get("/tipos-consulta")
@login_required
def listar_tipos_consulta():
    return jsonify(query_all("SELECT id_tipo_consulta, nombre, costo_base, estado FROM tipo_consulta ORDER BY id_tipo_consulta;"))


@catalogos_bp.patch("/tipos-consulta/<int:id_tipo>")
@role_required("administrador")
def actualizar_tipo_consulta(id_tipo):
    data = request.get_json() or {}
    costo = None
    if "costo_base" in data and data["costo_base"] is not None:
        try:
            costo = Decimal(str(data["costo_base"]))
            if costo <= 0:
                return jsonify({"error": "El costo base debe ser mayor a cero."}), 400
        except (InvalidOperation, ValueError):
            return jsonify({"error": "Costo base inválido."}), 400

    estado = (data.get("estado") or "").strip() or None
    if estado and estado not in ESTADOS_CAT:
        return jsonify({"error": "Estado inválido."}), 400

    try:
        row = execute(
            """
            UPDATE tipo_consulta
            SET costo_base = COALESCE(%s, costo_base),
                estado = COALESCE(%s, estado)
            WHERE id_tipo_consulta = %s
            RETURNING id_tipo_consulta, nombre, costo_base, estado;
            """,
            (costo, estado, id_tipo),
            returning=True,
        )
        if not row:
            return jsonify({"error": "Tipo de consulta no encontrado."}), 404
        return jsonify(row)
    except Error as e:
        return jsonify({"error": str(e)}), 400


@catalogos_bp.get("/servicios")
@login_required
def listar_servicios():
    return jsonify(
        query_all("SELECT id_servicio, nombre, descripcion, costo_unitario, estado FROM servicio_adicional ORDER BY nombre;")
    )


@catalogos_bp.post("/servicios")
@role_required("administrador")
def crear_servicio():
    data = request.get_json() or {}
    nombre = (data.get("nombre") or "").strip()
    descripcion = (data.get("descripcion") or "").strip()
    try:
        costo = Decimal(str(data["costo_unitario"]))
        if not nombre or not descripcion or costo <= 0:
            return jsonify({"error": "Nombre, descripción y costo unitario positivo son obligatorios."}), 400
    except (KeyError, InvalidOperation, ValueError):
        return jsonify({"error": "Costo unitario inválido."}), 400

    try:
        row = execute(
            """
            INSERT INTO servicio_adicional (nombre, descripcion, costo_unitario, estado)
            VALUES (%s, %s, %s, 'Activo')
            RETURNING id_servicio, nombre, descripcion, costo_unitario, estado;
            """,
            (nombre, descripcion, costo),
            returning=True,
        )
        return jsonify(row), 201
    except Error as e:
        return jsonify({"error": str(e)}), 400


@catalogos_bp.patch("/servicios/<int:id_serv>")
@role_required("administrador")
def actualizar_servicio(id_serv):
    data = request.get_json() or {}
    nombre = (data.get("nombre") or "").strip() or None
    descripcion = (data.get("descripcion") or "").strip() or None
    estado = (data.get("estado") or "").strip() or None
    costo = None
    if "costo_unitario" in data and data["costo_unitario"] not in (None, ""):
        try:
            costo = Decimal(str(data["costo_unitario"]))
            if costo <= 0:
                return jsonify({"error": "El costo unitario debe ser mayor a cero."}), 400
        except (InvalidOperation, ValueError):
            return jsonify({"error": "Costo unitario inválido."}), 400
    if estado and estado not in ESTADOS_CAT:
        return jsonify({"error": "Estado inválido."}), 400

    try:
        row = execute(
            """
            UPDATE servicio_adicional
            SET nombre = COALESCE(%s, nombre),
                descripcion = COALESCE(%s, descripcion),
                costo_unitario = COALESCE(%s, costo_unitario),
                estado = COALESCE(%s, estado)
            WHERE id_servicio = %s
            RETURNING id_servicio, nombre, descripcion, costo_unitario, estado;
            """,
            (nombre, descripcion, costo, estado, id_serv),
            returning=True,
        )
        if not row:
            return jsonify({"error": "Servicio adicional no encontrado."}), 404
        return jsonify(row)
    except Error as e:
        return jsonify({"error": str(e)}), 400


@catalogos_bp.get("/convenios")
@login_required
def listar_convenios():
    return jsonify(query_all("SELECT id_convenio, empresa, pct_descuento, estado FROM convenio ORDER BY empresa;"))


@catalogos_bp.post("/convenios")
@role_required("administrador")
def crear_convenio():
    data = request.get_json() or {}
    empresa = (data.get("empresa") or "").strip()
    try:
        pct = Decimal(str(data["pct_descuento"]))
        if not empresa or pct < 0 or pct > 100:
            return jsonify({"error": "Empresa obligatoria y porcentaje entre 0 y 100."}), 400
    except (KeyError, InvalidOperation, ValueError):
        return jsonify({"error": "Porcentaje de descuento inválido."}), 400

    try:
        row = execute(
            """
            INSERT INTO convenio (empresa, pct_descuento, estado)
            VALUES (%s, %s, 'Activo')
            RETURNING id_convenio, empresa, pct_descuento, estado;
            """,
            (empresa, pct),
            returning=True,
        )
        return jsonify(row), 201
    except Error as e:
        return jsonify({"error": str(e)}), 400


@catalogos_bp.patch("/convenios/<int:id_conv>")
@role_required("administrador")
def actualizar_convenio(id_conv):
    data = request.get_json() or {}
    empresa = (data.get("empresa") or "").strip() or None
    estado = (data.get("estado") or "").strip() or None
    pct = None
    if "pct_descuento" in data and data["pct_descuento"] not in (None, ""):
        try:
            pct = Decimal(str(data["pct_descuento"]))
            if pct < 0 or pct > 100:
                return jsonify({"error": "El porcentaje debe estar entre 0 y 100."}), 400
        except (InvalidOperation, ValueError):
            return jsonify({"error": "Porcentaje inválido."}), 400
    if estado and estado not in ESTADOS_CAT:
        return jsonify({"error": "Estado inválido."}), 400

    try:
        row = execute(
            """
            UPDATE convenio
            SET empresa = COALESCE(%s, empresa),
                pct_descuento = COALESCE(%s, pct_descuento),
                estado = COALESCE(%s, estado)
            WHERE id_convenio = %s
            RETURNING id_convenio, empresa, pct_descuento, estado;
            """,
            (empresa, pct, estado, id_conv),
            returning=True,
        )
        if not row:
            return jsonify({"error": "Convenio no encontrado."}), 404
        return jsonify(row)
    except Error as e:
        return jsonify({"error": str(e)}), 400


@catalogos_bp.get("/aseguradoras")
@login_required
def listar_aseguradoras():
    return jsonify(query_all("SELECT id_aseguradora, nombre, nit, estado FROM aseguradora ORDER BY nombre;"))


@catalogos_bp.post("/aseguradoras")
@role_required("administrador")
def crear_aseguradora():
    data = request.get_json() or {}
    nombre = (data.get("nombre") or "").strip()
    nit = (data.get("nit") or "").strip()
    if not nombre or not nit:
        return jsonify({"error": "Nombre y NIT son obligatorios."}), 400
    try:
        row = execute(
            """
            INSERT INTO aseguradora (nombre, nit, estado)
            VALUES (%s, %s, 'Activo')
            RETURNING id_aseguradora, nombre, nit, estado;
            """,
            (nombre, nit),
            returning=True,
        )
        return jsonify(row), 201
    except Error as e:
        return jsonify({"error": str(e)}), 400


@catalogos_bp.patch("/aseguradoras/<int:id_aseg>")
@role_required("administrador")
def actualizar_aseguradora(id_aseg):
    data = request.get_json() or {}
    nombre = (data.get("nombre") or "").strip() or None
    nit = (data.get("nit") or "").strip() or None
    estado = (data.get("estado") or "").strip() or None
    if estado and estado not in ESTADOS_CAT:
        return jsonify({"error": "Estado inválido."}), 400
    try:
        row = execute(
            """
            UPDATE aseguradora
            SET nombre = COALESCE(%s, nombre),
                nit = COALESCE(%s, nit),
                estado = COALESCE(%s, estado)
            WHERE id_aseguradora = %s
            RETURNING id_aseguradora, nombre, nit, estado;
            """,
            (nombre, nit, estado, id_aseg),
            returning=True,
        )
        if not row:
            return jsonify({"error": "Aseguradora no encontrada."}), 404
        return jsonify(row)
    except Error as e:
        return jsonify({"error": str(e)}), 400
