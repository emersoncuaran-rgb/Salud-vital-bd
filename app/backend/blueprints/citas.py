from datetime import datetime
from flask import Blueprint, request, jsonify
from psycopg2 import Error
from backend.auth import role_required
from backend.db import query_all, transaction

citas_bp = Blueprint("citas", __name__, url_prefix="/api/citas")

ESTADOS_VALIDOS = {"Agendada", "En curso", "Finalizada", "Cancelada"}

TRANSICIONES_VALIDAS = {
    "Agendada": {"En curso", "Cancelada"},
    "En curso": {"Finalizada"},
    "Finalizada": set(),
    "Cancelada": set(),
}

DIAS_SEMANA = {
    1: "Lunes",
    2: "Martes",
    3: "Miercoles",
    4: "Jueves",
    5: "Viernes",
    6: "Sabado",
    7: "Domingo",
}


def _parsear_fecha_hora(valor):
    texto = (valor or "").strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(texto, fmt)
        except ValueError:
            continue
    raise ValueError("Formato de fecha_hora_prog inválido. Use YYYY-MM-DD HH:MM.")


@citas_bp.get("/")
@role_required("recepcionista", "direccion")
def listar_citas():
    sql = """
        SELECT
            c.id_cita,
            TO_CHAR(c.fecha_hora_prog, 'YYYY-MM-DD HH24:MI') AS fecha_hora_prog,
            c.duracion_min,
            TO_CHAR(c.hora_llegada, 'HH24:MI:SS') AS hora_llegada,
            c.estado,
            c.sin_cita_previa,
            c.motivo_cancelacion,
            c.id_paciente,
            p.documento AS doc_paciente,
            p.nombres || ' ' || p.apellidos AS nombre_paciente,
            c.id_medico,
            m.nombres || ' ' || m.apellidos AS nombre_medico,
            c.id_tipo_consulta,
            tc.nombre AS tipo_consulta,
            f.id_factura
        FROM cita_medica c
        JOIN paciente p ON c.id_paciente = p.id_paciente
        JOIN medico m ON c.id_medico = m.id_medico
        JOIN tipo_consulta tc ON c.id_tipo_consulta = tc.id_tipo_consulta
        LEFT JOIN factura f ON f.id_cita = c.id_cita
        ORDER BY c.fecha_hora_prog DESC, c.id_cita DESC;
    """
    return jsonify(query_all(sql))


@citas_bp.get("/disponibilidad")
@role_required("recepcionista", "administrador", "direccion")
def consultar_disponibilidad():
    id_especialidad = request.args.get("id_especialidad", type=int)
    fecha_hora = request.args.get("fecha_hora", "").strip()

    params = []
    filtro_esp = ""
    if id_especialidad:
        filtro_esp = """
            AND EXISTS (
                SELECT 1
                FROM medico_especialidad me2
                WHERE me2.id_medico = m.id_medico
                  AND me2.id_especialidad = %s
            )
        """
        params.append(id_especialidad)

    sql = f"""
        SELECT
            m.id_medico,
            m.documento,
            m.reg_profesional,
            m.nombres || ' ' || m.apellidos AS nombre_medico,
            m.estado,
            COALESCE(
                STRING_AGG(DISTINCT e.nombre, ', ' ORDER BY e.nombre),
                'Sin especialidad'
            ) AS especialidades,
            COALESCE(
                STRING_AGG(
                    DISTINCT hm.dia || ' ' ||
                    TO_CHAR(hm.hora_inicio, 'HH24:MI') || '-' ||
                    TO_CHAR(hm.hora_fin, 'HH24:MI'),
                    ' | '
                ),
                'Sin horario'
            ) AS horarios
        FROM medico m
        LEFT JOIN medico_especialidad me ON m.id_medico = me.id_medico
        LEFT JOIN especialidad e ON me.id_especialidad = e.id_especialidad
        LEFT JOIN horario_medico hm ON m.id_medico = hm.id_medico
        WHERE m.estado = 'Activo'
        {filtro_esp}
        GROUP BY m.id_medico, m.documento, m.reg_profesional, m.nombres, m.apellidos, m.estado
        ORDER BY m.apellidos, m.nombres;
    """
    medicos = query_all(sql, tuple(params))

    if fecha_hora:
        try:
            dt = _parsear_fecha_hora(fecha_hora)
        except ValueError as err:
            return jsonify({"error": str(err)}), 400

        dia_nombre = DIAS_SEMANA[dt.isoweekday()]
        disponibles = []
        for med in medicos:
            en_horario = query_all(
                """
                SELECT 1
                FROM horario_medico
                WHERE id_medico = %s
                  AND dia = %s
                  AND %s::time >= hora_inicio
                  AND (%s::time + INTERVAL '30 minutes') <= hora_fin;
                """,
                (med["id_medico"], dia_nombre, dt.strftime("%H:%M:%S"), dt.strftime("%H:%M:%S")),
            )
            ocupado = query_all(
                """
                SELECT 1
                FROM cita_medica
                WHERE id_medico = %s
                  AND estado <> 'Cancelada'
                  AND fecha_hora_prog < (%s::timestamp + INTERVAL '30 minutes')
                  AND (fecha_hora_prog + make_interval(mins => duracion_min)) > %s::timestamp;
                """,
                (med["id_medico"], dt.strftime("%Y-%m-%d %H:%M:%S"), dt.strftime("%Y-%m-%d %H:%M:%S")),
            )
            med["disponible_en_fecha"] = bool(en_horario) and not bool(ocupado)
            disponibles.append(med)
        return jsonify(disponibles)

    return jsonify(medicos)


@citas_bp.post("/")
@role_required("recepcionista")
def crear_cita():
    data = request.get_json() or {}
    try:
        dt = _parsear_fecha_hora(data.get("fecha_hora_prog"))
        duracion = int(data.get("duracion_min", 30))
        if duracion <= 0:
            return jsonify({"error": "La duración debe ser mayor a cero."}), 400
        id_paciente = int(data["id_paciente"])
        id_medico = int(data["id_medico"])
        id_tipo_consulta = int(data["id_tipo_consulta"])
    except (KeyError, ValueError, TypeError) as err:
        return jsonify({"error": f"Datos inválidos: {err}"}), 400

    sin_cita_previa = bool(data.get("sin_cita_previa", False))
    estado_inicial = "En curso" if sin_cita_previa else "Agendada"
    hora_llegada = (
        (data.get("hora_llegada") or dt.strftime("%H:%M:%S"))
        if sin_cita_previa
        else None
    )
    dia_nombre = DIAS_SEMANA[dt.isoweekday()]
    ts_str = dt.strftime("%Y-%m-%d %H:%M:%S")
    hora_str = dt.strftime("%H:%M:%S")

    try:
        with transaction() as cur:
            # 1. Validar paciente
            cur.execute("SELECT id_paciente FROM paciente WHERE id_paciente = %s;", (id_paciente,))
            if not cur.fetchone():
                return jsonify({"error": "Paciente no encontrado."}), 404

            # 2. Validar tipo de consulta activo
            cur.execute(
                "SELECT id_tipo_consulta FROM tipo_consulta WHERE id_tipo_consulta = %s AND estado = 'Activo';",
                (id_tipo_consulta,),
            )
            if not cur.fetchone():
                return jsonify({"error": "Tipo de consulta no existe o está inactivo."}), 400

            # 3. Bloquear fila del médico para evitar reservas simultáneas y verificar estado
            cur.execute(
                "SELECT id_medico, estado FROM medico WHERE id_medico = %s FOR UPDATE;",
                (id_medico,),
            )
            medico = cur.fetchone()
            if not medico:
                return jsonify({"error": "Médico no encontrado."}), 404
            if medico["estado"] != "Activo":
                return jsonify({"error": "El médico seleccionado está inactivo."}), 400

            # 4. Verificar horario real del médico
            cur.execute(
                """
                SELECT 1
                FROM horario_medico
                WHERE id_medico = %s
                  AND dia = %s
                  AND %s::time >= hora_inicio
                  AND (%s::time + make_interval(mins => %s)) <= hora_fin;
                """,
                (id_medico, dia_nombre, hora_str, hora_str, duracion),
            )
            if not cur.fetchone():
                return jsonify({
                    "error": f"El médico no atiende los {dia_nombre} a las {dt.strftime('%H:%M')}."
                }), 400

            # 5. Verificar que no exista solapamiento con otra cita no cancelada
            cur.execute(
                """
                SELECT id_cita
                FROM cita_medica
                WHERE id_medico = %s
                  AND estado <> 'Cancelada'
                  AND fecha_hora_prog < (%s::timestamp + make_interval(mins => %s))
                  AND (fecha_hora_prog + make_interval(mins => duracion_min)) > %s::timestamp;
                """,
                (id_medico, ts_str, duracion, ts_str),
            )
            if cur.fetchone():
                return jsonify({
                    "error": "El médico ya tiene una cita programada en ese horario."
                }), 409

            cur.execute(
                """
                INSERT INTO cita_medica (
                    fecha_hora_prog, duracion_min, hora_llegada, estado,
                    sin_cita_previa, id_paciente, id_medico, id_tipo_consulta
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING
                    id_cita,
                    TO_CHAR(fecha_hora_prog, 'YYYY-MM-DD HH24:MI') AS fecha_hora_prog,
                    TO_CHAR(hora_llegada, 'HH24:MI:SS') AS hora_llegada,
                    estado,
                    sin_cita_previa;
                """,
                (
                    ts_str,
                    duracion,
                    hora_llegada,
                    estado_inicial,
                    sin_cita_previa,
                    id_paciente,
                    id_medico,
                    id_tipo_consulta,
                ),
            )
            cita = cur.fetchone()
            return jsonify(cita), 201
    except Error as e:
        return jsonify({"error": str(e)}), 400


@citas_bp.patch("/<int:id_cita>/estado")
@role_required("recepcionista")
def actualizar_estado(id_cita):
    data = request.get_json() or {}
    nuevo_estado = (data.get("estado") or "").strip()
    hora_llegada = (data.get("hora_llegada") or "").strip() or None
    motivo = (data.get("motivo_cancelacion") or "").strip() or None

    if nuevo_estado not in ESTADOS_VALIDOS:
        return jsonify({"error": "Estado no válido."}), 400

    try:
        with transaction() as cur:
            cur.execute(
                """
                SELECT id_cita, estado, TO_CHAR(hora_llegada, 'HH24:MI:SS') AS hora_llegada
                FROM cita_medica
                WHERE id_cita = %s
                FOR UPDATE;
                """,
                (id_cita,),
            )
            actual = cur.fetchone()
            if not actual:
                return jsonify({"error": "Cita no encontrada."}), 404

            estado_actual = actual["estado"]
            if nuevo_estado not in TRANSICIONES_VALIDAS.get(estado_actual, set()):
                return jsonify({
                    "error": f"Transición no permitida: no se puede pasar de '{estado_actual}' a '{nuevo_estado}'."
                }), 400

            if nuevo_estado == "Cancelada" and not motivo:
                return jsonify({"error": "El motivo de cancelación es obligatorio."}), 400

            if nuevo_estado == "En curso":
                hora_final = hora_llegada or datetime.now().strftime("%H:%M:%S")
                motivo_final = None
            elif nuevo_estado == "Finalizada":
                hora_final = actual["hora_llegada"] or hora_llegada or datetime.now().strftime("%H:%M:%S")
                motivo_final = None
            else:  # Cancelada
                hora_final = None
                motivo_final = motivo

            cur.execute(
                """
                UPDATE cita_medica
                SET estado = %s,
                    hora_llegada = %s,
                    motivo_cancelacion = %s
                WHERE id_cita = %s
                RETURNING
                    id_cita,
                    estado,
                    TO_CHAR(hora_llegada, 'HH24:MI:SS') AS hora_llegada,
                    motivo_cancelacion;
                """,
                (nuevo_estado, hora_final, motivo_final, id_cita),
            )
            cita = cur.fetchone()
            return jsonify(cita), 200
    except Error as e:
        return jsonify({"error": str(e)}), 400
