from datetime import date
from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from db import get_connection

reportes_bp = Blueprint("reportes", __name__, url_prefix="/reportes")


def _requiere_direccion():
    rol = session.get("rol")
    if not rol:
        return redirect(url_for("login"))
    if rol != "direccion":
        flash("Acceso restringido al perfil de Dirección.", "error")
        return redirect(url_for("inicio_por_rol"))
    return None


@reportes_bp.route("/")
def panel_direccion():
    bloqueo = _requiere_direccion()
    if bloqueo:
        return bloqueo

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) AS total FROM paciente;")
        total_pacientes = cur.fetchone()["total"]

        cur.execute(
            """
            SELECT
                COUNT(*) AS total_citas,
                COUNT(*) FILTER (WHERE LOWER(estado) = 'finalizada') AS atendidas,
                COUNT(*) FILTER (WHERE LOWER(estado) = 'cancelada') AS canceladas
            FROM cita_medica;
            """
        )
        resumen_citas = cur.fetchone()

        cur.execute(
            """
            SELECT COALESCE(SUM(cantidad * precio_cobrado), 0) AS total_servicios
            FROM detalle_servicio;
            """
        )
        total_servicios = cur.fetchone()["total_servicios"]
    finally:
        cur.close()
        conn.close()

    total_citas = resumen_citas["total_citas"] or 0
    canceladas = resumen_citas["canceladas"] or 0
    tasa_cancelacion = round((canceladas * 100.0) / total_citas, 2) if total_citas > 0 else 0.0

    return render_template(
        "reportes/panel.html",
        total_pacientes=total_pacientes,
        total_citas=total_citas,
        citas_atendidas=resumen_citas["atendidas"] or 0,
        tasa_cancelacion=tasa_cancelacion,
        total_servicios=total_servicios,
    )


@reportes_bp.route("/servicios")
def reporte_servicios():
    bloqueo = _requiere_direccion()
    if bloqueo:
        return bloqueo

    estado = request.args.get("estado", "todos").strip().lower()

    conn = get_connection()
    cur = conn.cursor()
    try:
        if estado == "activo":
            cur.execute(
                """
                SELECT id_especialidad, nombre, estado
                FROM especialidad
                WHERE LOWER(estado) IN ('activa', 'activo')
                ORDER BY nombre;
                """
            )
            especialidades = cur.fetchall()

            cur.execute(
                """
                SELECT id_servicio, nombre, costo_unitario, estado
                FROM servicio_adicional
                WHERE LOWER(estado) IN ('activo', 'activa')
                ORDER BY nombre;
                """
            )
            servicios = cur.fetchall()
        elif estado == "inactivo":
            cur.execute(
                """
                SELECT id_especialidad, nombre, estado
                FROM especialidad
                WHERE LOWER(estado) IN ('inactiva', 'inactivo')
                ORDER BY nombre;
                """
            )
            especialidades = cur.fetchall()

            cur.execute(
                """
                SELECT id_servicio, nombre, costo_unitario, estado
                FROM servicio_adicional
                WHERE LOWER(estado) IN ('inactivo', 'inactiva')
                ORDER BY nombre;
                """
            )
            servicios = cur.fetchall()
        else:
            cur.execute(
                """
                SELECT id_especialidad, nombre, estado
                FROM especialidad
                ORDER BY nombre;
                """
            )
            especialidades = cur.fetchall()

            cur.execute(
                """
                SELECT id_servicio, nombre, costo_unitario, estado
                FROM servicio_adicional
                ORDER BY nombre;
                """
            )
            servicios = cur.fetchall()

        cur.execute(
            """
            SELECT id_tipo_consulta, nombre, costo_base
            FROM tipo_consulta
            ORDER BY nombre;
            """
        )
        tipos_consulta = cur.fetchall()
    finally:
        cur.close()
        conn.close()

    return render_template(
        "reportes/servicios.html",
        estado=estado,
        especialidades=especialidades,
        tipos_consulta=tipos_consulta,
        servicios=servicios,
    )


@reportes_bp.route("/citas-paciente")
def reporte_citas_paciente():
    bloqueo = _requiere_direccion()
    if bloqueo:
        return bloqueo

    busqueda = request.args.get("q", "").strip()
    estado = request.args.get("estado", "todos").strip()

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT id_paciente, documento, nombres, apellidos
            FROM paciente
            ORDER BY apellidos, nombres;
            """
        )
        pacientes = cur.fetchall()

        citas = []
        if busqueda or estado != "todos":
            patron = f"%{busqueda}%"
            sql = """
                SELECT
                    c.id_cita,
                    c.fecha_hora_prog,
                    c.hora_llegada,
                    c.estado,
                    c.sin_cita_previa,
                    c.motivo_cancelacion,
                    p.documento AS doc_paciente,
                    p.nombres || ' ' || p.apellidos AS nombre_paciente,
                    m.nombres || ' ' || m.apellidos AS nombre_medico,
                    tc.nombre AS tipo_consulta
                FROM cita_medica c
                JOIN paciente p ON c.id_paciente = p.id_paciente
                JOIN medico m ON c.id_medico = m.id_medico
                JOIN tipo_consulta tc ON c.id_tipo_consulta = tc.id_tipo_consulta
                WHERE (
                    p.documento ILIKE %s
                    OR (p.nombres || ' ' || p.apellidos) ILIKE %s
                )
            """
            params = [patron, patron]

            if estado != "todos":
                sql += " AND LOWER(c.estado) = LOWER(%s)"
                params.append(estado)

            sql += " ORDER BY c.fecha_hora_prog DESC;"
            cur.execute(sql, tuple(params))
            citas = cur.fetchall()
        else:
            cur.execute(
                """
                SELECT
                    c.id_cita,
                    c.fecha_hora_prog,
                    c.hora_llegada,
                    c.estado,
                    c.sin_cita_previa,
                    c.motivo_cancelacion,
                    p.documento AS doc_paciente,
                    p.nombres || ' ' || p.apellidos AS nombre_paciente,
                    m.nombres || ' ' || m.apellidos AS nombre_medico,
                    tc.nombre AS tipo_consulta
                FROM cita_medica c
                JOIN paciente p ON c.id_paciente = p.id_paciente
                JOIN medico m ON c.id_medico = m.id_medico
                JOIN tipo_consulta tc ON c.id_tipo_consulta = tc.id_tipo_consulta
                ORDER BY c.fecha_hora_prog DESC;
                """
            )
            citas = cur.fetchall()
    finally:
        cur.close()
        conn.close()

    return render_template(
        "reportes/citas_paciente.html",
        pacientes=pacientes,
        citas=citas,
        busqueda=busqueda,
        estado=estado,
    )


@reportes_bp.route("/ingresos-mensuales")
def reporte_ingresos_mensuales():
    bloqueo = _requiere_direccion()
    if bloqueo:
        return bloqueo

    anio = request.args.get("anio", "2026").strip()
    mes = request.args.get("mes", "12").strip()

    try:
        anio_num = int(anio)
    except ValueError:
        anio_num = date.today().year
        anio = str(anio_num)

    mes_num = None
    if mes and mes != "todos":
        try:
            mes_num = int(mes)
        except ValueError:
            mes_num = None
            mes = "todos"

    conn = get_connection()
    cur = conn.cursor()
    try:
        if mes_num is not None:
            cur.execute(
                """
                SELECT
                    sa.id_servicio,
                    sa.nombre AS servicio,
                    COUNT(*) AS registros,
                    SUM(ds.cantidad) AS cantidad_total,
                    SUM(ds.cantidad * ds.precio_cobrado) AS total_ingresos
                FROM detalle_servicio ds
                JOIN servicio_adicional sa ON ds.id_servicio = sa.id_servicio
                WHERE EXTRACT(YEAR FROM ds.fecha_hora) = %s
                  AND EXTRACT(MONTH FROM ds.fecha_hora) = %s
                GROUP BY sa.id_servicio, sa.nombre
                ORDER BY total_ingresos DESC, sa.nombre;
                """,
                (anio_num, mes_num),
            )
        else:
            cur.execute(
                """
                SELECT
                    sa.id_servicio,
                    sa.nombre AS servicio,
                    COUNT(*) AS registros,
                    SUM(ds.cantidad) AS cantidad_total,
                    SUM(ds.cantidad * ds.precio_cobrado) AS total_ingresos
                FROM detalle_servicio ds
                JOIN servicio_adicional sa ON ds.id_servicio = sa.id_servicio
                WHERE EXTRACT(YEAR FROM ds.fecha_hora) = %s
                GROUP BY sa.id_servicio, sa.nombre
                ORDER BY total_ingresos DESC, sa.nombre;
                """,
                (anio_num,),
            )
        filas = cur.fetchall()
    finally:
        cur.close()
        conn.close()

    gran_total = sum((f["total_ingresos"] or 0) for f in filas)
    total_cantidad = sum((f["cantidad_total"] or 0) for f in filas)

    return render_template(
        "reportes/ingresos_mensuales.html",
        filas=filas,
        gran_total=gran_total,
        total_cantidad=total_cantidad,
        anio=anio,
        mes=mes,
    )


@reportes_bp.route("/estadisticas")
def reporte_estadisticas():
    bloqueo = _requiere_direccion()
    if bloqueo:
        return bloqueo

    fecha_inicio = request.args.get("fecha_inicio", "2026-12-01").strip()
    fecha_fin = request.args.get("fecha_fin", "2026-12-31").strip()

    conn = get_connection()
    cur = conn.cursor()
    try:
        # Ocupación = horas con citas atendidas / horas disponibles en el rango.
        # Cada franja de horario_medico se cuenta una vez por cada fecha del rango
        # cuyo día de la semana coincide con h.dia.
        cur.execute(
            """
            SELECT
                m.id_medico,
                m.nombres || ' ' || m.apellidos AS nombre_medico,
                m.estado,
                COALESCE(h.horas_disponibles, 0) AS horas_disponibles,
                COALESCE(c.horas_atendidas, 0) AS horas_atendidas,
                COALESCE(c.citas_atendidas, 0) AS citas_atendidas,
                COALESCE(c.total_citas, 0) AS total_citas,
                CASE
                    WHEN COALESCE(h.horas_disponibles, 0) > 0 THEN
                        ROUND((COALESCE(c.horas_atendidas, 0) * 100.0) / h.horas_disponibles, 2)
                    ELSE 0
                END AS pct_ocupacion
            FROM medico m
            LEFT JOIN (
                SELECT
                    hm.id_medico,
                    ROUND(SUM(EXTRACT(EPOCH FROM (hm.hora_fin - hm.hora_inicio)) / 3600.0), 2) AS horas_disponibles
                FROM horario_medico hm
                JOIN generate_series(%s::date, %s::date, INTERVAL '1 day') AS d(fecha)
                  ON EXTRACT(ISODOW FROM d.fecha) = CASE hm.dia
                        WHEN 'Lunes' THEN 1
                        WHEN 'Martes' THEN 2
                        WHEN 'Miercoles' THEN 3
                        WHEN 'Jueves' THEN 4
                        WHEN 'Viernes' THEN 5
                        WHEN 'Sabado' THEN 6
                        WHEN 'Domingo' THEN 7
                    END
                GROUP BY hm.id_medico
            ) h ON m.id_medico = h.id_medico
            LEFT JOIN (
                SELECT
                    id_medico,
                    COUNT(*) AS total_citas,
                    COUNT(*) FILTER (WHERE LOWER(estado) IN ('finalizada', 'en curso')) AS citas_atendidas,
                    ROUND(COALESCE(SUM(duracion_min) FILTER (WHERE LOWER(estado) IN ('finalizada', 'en curso')), 0) / 60.0, 2) AS horas_atendidas
                FROM cita_medica
                WHERE fecha_hora_prog::date BETWEEN %s AND %s
                GROUP BY id_medico
            ) c ON m.id_medico = c.id_medico
            ORDER BY pct_ocupacion DESC, m.apellidos;
            """,
            (fecha_inicio, fecha_fin, fecha_inicio, fecha_fin),
        )
        ocupacion_medicos = cur.fetchall()

        cur.execute(
            """
            SELECT
                sa.id_servicio,
                sa.nombre AS servicio,
                SUM(ds.cantidad) AS veces_solicitado,
                SUM(ds.cantidad * ds.precio_cobrado) AS ingresos
            FROM detalle_servicio ds
            JOIN servicio_adicional sa ON ds.id_servicio = sa.id_servicio
            WHERE ds.fecha_hora::date BETWEEN %s AND %s
            GROUP BY sa.id_servicio, sa.nombre
            ORDER BY veces_solicitado DESC, ingresos DESC;
            """,
            (fecha_inicio, fecha_fin),
        )
        servicios_solicitados = cur.fetchall()

        cur.execute(
            """
            SELECT
                COUNT(*) AS total_citas,
                COUNT(*) FILTER (WHERE LOWER(estado) = 'finalizada') AS atendidas,
                COUNT(*) FILTER (WHERE LOWER(estado) = 'agendada') AS programadas,
                COUNT(*) FILTER (WHERE LOWER(estado) = 'cancelada') AS canceladas,
                COALESCE(
                    ROUND(
                        COUNT(*) FILTER (WHERE LOWER(estado) = 'cancelada') * 100.0
                        / NULLIF(COUNT(*), 0),
                        2
                    ),
                    0
                ) AS tasa_cancelacion
            FROM cita_medica
            WHERE fecha_hora_prog::date BETWEEN %s AND %s;
            """,
            (fecha_inicio, fecha_fin),
        )
        cancelaciones = cur.fetchone()
    finally:
        cur.close()
        conn.close()

    return render_template(
        "reportes/estadisticas.html",
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        ocupacion_medicos=ocupacion_medicos,
        servicios_solicitados=servicios_solicitados,
        cancelaciones=cancelaciones,
    )
