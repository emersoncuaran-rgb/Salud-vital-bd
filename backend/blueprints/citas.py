from flask import Blueprint, request, jsonify
from psycopg2 import Error
from backend.db import query_all, query_one, execute

citas_bp = Blueprint("citas", __name__, url_prefix="/api/citas")

ESTADOS_VALIDOS = {"Agendada", "En curso", "Finalizada", "Cancelada"}


@citas_bp.get("/")
def listar_citas():
    sql = """
        SELECT id_cita, fecha_hora_prog, duracion_min,
               TO_CHAR(hora_llegada, 'HH24:MI:SS') AS hora_llegada,
               estado, sin_cita_previa, motivo_cancelacion,
               id_paciente, id_medico, id_tipo_consulta
        FROM cita_medica
        ORDER BY fecha_hora_prog DESC;
    """
    return jsonify(query_all(sql))


@citas_bp.post("/")
def crear_cita():
    data = request.get_json() or {}
    sql = """
        INSERT INTO cita_medica (
            fecha_hora_prog, duracion_min, sin_cita_previa,
            id_paciente, id_medico, id_tipo_consulta
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id_cita, estado;
    """
    try:
        cita = execute(
            sql,
            (
                data["fecha_hora_prog"],
                data.get("duracion_min", 30),
                bool(data.get("sin_cita_previa", False)),
                data["id_paciente"],
                data["id_medico"],
                data["id_tipo_consulta"],
            ),
            returning=True,
        )
        return jsonify(cita), 201
    except (KeyError, Error) as e:
        return jsonify({"error": str(e)}), 400


@citas_bp.patch("/<int:id_cita>/estado")
def actualizar_estado(id_cita):
    data = request.get_json() or {}
    nuevo_estado = data.get("estado")
    hora_llegada = data.get("hora_llegada")
    motivo = data.get("motivo_cancelacion")

    if nuevo_estado not in ESTADOS_VALIDOS:
        return jsonify({"error": "Estado no válido."}), 400
    if nuevo_estado in ("En curso", "Finalizada") and not hora_llegada:
        return jsonify({"error": "hora_llegada es obligatoria para ese estado."}), 400
    if nuevo_estado == "Cancelada" and not motivo:
        return jsonify({"error": "motivo_cancelacion es obligatorio al cancelar."}), 400

    sql = """
        UPDATE cita_medica
        SET estado = %s,
            hora_llegada = COALESCE(%s, hora_llegada),
            motivo_cancelacion = %s
        WHERE id_cita = %s
        RETURNING id_cita, estado, hora_llegada, motivo_cancelacion;
    """
    try:
        cita = execute(
            sql,
            (nuevo_estado, hora_llegada, motivo if nuevo_estado == "Cancelada" else None, id_cita),
            returning=True,
        )
        if not cita:
            return jsonify({"error": "Cita no encontrada."}), 404
        return jsonify(cita)
    except Error as e:
        return jsonify({"error": str(e)}), 400