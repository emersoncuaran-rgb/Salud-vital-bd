from flask import Blueprint, request, jsonify
from psycopg2 import Error
from backend.auth import login_required, role_required
from backend.db import query_all, transaction

medicos_bp = Blueprint("medicos", __name__, url_prefix="/api/medicos")

DIAS_VALIDOS = {"Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"}


@medicos_bp.get("/")
@login_required
def listar_medicos():
    solo_activos = request.args.get("solo_activos") == "1"
    filtro = "WHERE m.estado = 'Activo'" if solo_activos else ""
    sql = f"""
        SELECT
            m.id_medico,
            m.documento,
            m.reg_profesional,
            m.nombres,
            m.apellidos,
            m.estado,
            m.supervisor_id,
            sup.nombres || ' ' || sup.apellidos AS nombre_supervisor,
            COALESCE(
                (SELECT STRING_AGG(e.nombre, ', ' ORDER BY e.nombre)
                 FROM medico_especialidad me
                 JOIN especialidad e ON me.id_especialidad = e.id_especialidad
                 WHERE me.id_medico = m.id_medico),
                'Sin especialidad'
            ) AS especialidades,
            COALESCE(
                (SELECT STRING_AGG(
                    hm.dia || ' ' || TO_CHAR(hm.hora_inicio, 'HH24:MI') || '-' || TO_CHAR(hm.hora_fin, 'HH24:MI'),
                    ' | '
                 )
                 FROM horario_medico hm
                 WHERE hm.id_medico = m.id_medico),
                'Sin horario'
            ) AS horarios,
            COALESCE(
                (SELECT STRING_AGG(tm.telefono, ', ' ORDER BY tm.telefono)
                 FROM telefono_medico tm
                 WHERE tm.id_medico = m.id_medico),
                '—'
            ) AS telefonos
        FROM medico m
        LEFT JOIN medico sup ON m.supervisor_id = sup.id_medico
        {filtro}
        ORDER BY m.id_medico;
    """
    return jsonify(query_all(sql))


@medicos_bp.post("/")
@role_required("administrador")
def crear_medico():
    data = request.get_json() or {}
    for c in ("documento", "reg_profesional", "nombres", "apellidos", "telefono"):
        if not (data.get(c) or "").strip():
            return jsonify({"error": f"El campo {c} es obligatorio."}), 400

    especialidades = data.get("especialidades") or []
    if isinstance(especialidades, (int, str)):
        especialidades = [especialidades]
    try:
        esp_ids = [int(x) for x in especialidades if str(x).strip()]
    except ValueError:
        return jsonify({"error": "IDs de especialidades inválidos."}), 400
    if not esp_ids:
        return jsonify({"error": "Todo médico debe tener al menos una especialidad."}), 400

    supervisor_id = data.get("supervisor_id")
    supervisor_id = int(supervisor_id) if supervisor_id not in (None, "") else None

    try:
        with transaction() as cur:
            cur.execute(
                """
                INSERT INTO medico (documento, reg_profesional, nombres, apellidos, estado, supervisor_id)
                VALUES (%s, %s, %s, %s, 'Activo', %s)
                RETURNING id_medico, documento, reg_profesional, nombres, apellidos, estado, supervisor_id;
                """,
                (
                    data["documento"].strip(),
                    data["reg_profesional"].strip(),
                    data["nombres"].strip(),
                    data["apellidos"].strip(),
                    supervisor_id,
                ),
            )
            med = cur.fetchone()
            id_med = med["id_medico"]

            cur.execute(
                "INSERT INTO telefono_medico (id_medico, telefono) VALUES (%s, %s);",
                (id_med, data["telefono"].strip()),
            )

            for esp_id in set(esp_ids):
                cur.execute(
                    "INSERT INTO medico_especialidad (id_medico, id_especialidad) VALUES (%s, %s);",
                    (id_med, esp_id),
                )

            dia = (data.get("dia") or "").strip()
            h_ini = (data.get("hora_inicio") or "").strip()
            h_fin = (data.get("hora_fin") or "").strip()
            if dia and h_ini and h_fin:
                if dia not in DIAS_VALIDOS:
                    return jsonify({"error": "Día de horario inválido."}), 400
                cur.execute(
                    """
                    INSERT INTO horario_medico (id_medico, dia, hora_inicio, hora_fin)
                    VALUES (%s, %s, %s, %s);
                    """,
                    (id_med, dia, h_ini, h_fin),
                )

            return jsonify(med), 201
    except (ValueError, Error) as e:
        return jsonify({"error": str(e)}), 400


@medicos_bp.patch("/<int:id_medico>")
@role_required("administrador")
def actualizar_medico(id_medico):
    data = request.get_json() or {}
    estado = (data.get("estado") or "").strip() or None
    if estado and estado not in ("Activo", "Inactivo"):
        return jsonify({"error": "Estado inválido. Use Activo o Inactivo."}), 400

    actualizar_sup = "supervisor_id" in data
    sup_val = None
    if actualizar_sup and data["supervisor_id"] not in (None, ""):
        try:
            sup_val = int(data["supervisor_id"])
        except (ValueError, TypeError):
            return jsonify({"error": "supervisor_id inválido."}), 400
        if sup_val == id_medico:
            return jsonify({"error": "Un médico no puede supervisarse a sí mismo."}), 400

    try:
        with transaction() as cur:
            if actualizar_sup:
                cur.execute(
                    """
                    UPDATE medico
                    SET estado = COALESCE(%s, estado),
                        supervisor_id = %s
                    WHERE id_medico = %s
                    RETURNING id_medico, estado, supervisor_id;
                    """,
                    (estado, sup_val, id_medico),
                )
            else:
                cur.execute(
                    """
                    UPDATE medico
                    SET estado = COALESCE(%s, estado)
                    WHERE id_medico = %s
                    RETURNING id_medico, estado, supervisor_id;
                    """,
                    (estado, id_medico),
                )
            row = cur.fetchone()
            if not row:
                return jsonify({"error": "Médico no encontrado."}), 404
            return jsonify(row)
    except Error as e:
        return jsonify({"error": str(e)}), 400
