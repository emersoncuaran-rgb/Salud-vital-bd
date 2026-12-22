from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from flask import Blueprint, request, jsonify
from psycopg2 import Error
from backend.auth import role_required
from backend.db import query_one, query_all, transaction
from backend.services.pricing import (
    calcular_descuento,
    calcular_total_factura,
    calcular_saldo,
)

facturacion_bp = Blueprint("facturacion", __name__, url_prefix="/api/facturacion")

METODOS_PAGO = {"Efectivo", "Tarjeta", "Transferencia"}


def _calcular_tarifa_paciente(cur, id_paciente, id_tipo_consulta):
    cur.execute(
        """
        SELECT
            p.id_paciente,
            p.documento,
            p.nombres || ' ' || p.apellidos AS nombre_paciente,
            tc.id_tipo_consulta,
            tc.nombre AS tipo_consulta,
            tc.costo_base,
            CASE
                WHEN af.id_paciente IS NOT NULL THEN 'Afiliado'
                WHEN ce.id_paciente IS NOT NULL THEN 'Convenio empresarial'
                ELSE 'Particular'
            END AS categoria,
            conv.empresa AS convenio_empresa,
            CASE
                WHEN conv.estado = 'Activo' THEN conv.pct_descuento
                ELSE 0
            END AS pct_descuento
        FROM paciente p
        JOIN tipo_consulta tc ON tc.id_tipo_consulta = %s
        LEFT JOIN afiliado af ON af.id_paciente = p.id_paciente
        LEFT JOIN convenio_empresarial ce ON ce.id_paciente = p.id_paciente
        LEFT JOIN convenio conv ON conv.id_convenio = ce.id_convenio
        WHERE p.id_paciente = %s;
        """,
        (id_tipo_consulta, id_paciente),
    )
    return cur.fetchone()


@facturacion_bp.get("/calcular-costo")
@role_required("recepcionista", "administrador", "direccion")
def calcular_costo_consulta():
    documento = (request.args.get("documento") or "").strip()
    id_paciente = request.args.get("id_paciente", type=int)
    id_tipo_consulta = request.args.get("id_tipo_consulta", type=int)

    if not id_tipo_consulta or (not documento and not id_paciente):
        return jsonify({"error": "Debe indicar documento (o id_paciente) e id_tipo_consulta."}), 400

    with transaction() as cur:
        if not id_paciente:
            cur.execute("SELECT id_paciente FROM paciente WHERE documento = %s;", (documento,))
            row = cur.fetchone()
            if not row:
                return jsonify({"error": "Paciente no encontrado con ese documento."}), 404
            id_paciente = row["id_paciente"]

        info = _calcular_tarifa_paciente(cur, id_paciente, id_tipo_consulta)
        if not info:
            return jsonify({"error": "No se encontró el paciente o el tipo de consulta."}), 404

    subtotal = Decimal(str(info["costo_base"]))
    pct = Decimal(str(info["pct_descuento"] or 0))
    descuento = calcular_descuento(subtotal, pct)
    total = calcular_total_factura(subtotal, descuento, 0)

    return jsonify({
        "id_paciente": info["id_paciente"],
        "documento": info["documento"],
        "nombre_paciente": info["nombre_paciente"],
        "categoria": info["categoria"],
        "convenio_empresa": info["convenio_empresa"],
        "tipo_consulta": info["tipo_consulta"],
        "subtotal_consulta": float(subtotal),
        "pct_descuento": float(pct),
        "descuento": float(descuento),
        "total_consulta": float(total),
    })


@facturacion_bp.get("/facturas")
@role_required("recepcionista", "direccion")
def listar_facturas():
    sql = """
        SELECT
            f.id_factura,
            TO_CHAR(f.fecha_emision, 'YYYY-MM-DD') AS fecha_emision,
            f.subtotal_consulta,
            f.descuento,
            f.estado_pago,
            f.id_cita,
            p.id_paciente,
            p.documento AS doc_paciente,
            p.nombres || ' ' || p.apellidos AS nombre_paciente,
            cod.nombres || ' ' || cod.apellidos AS nombre_codeudor,
            tc.nombre AS tipo_consulta,
            COALESCE(s.total_servicios, 0) AS total_servicios,
            (f.subtotal_consulta - f.descuento + COALESCE(s.total_servicios, 0)) AS total_factura,
            COALESCE(pg.total_pagado, 0) AS total_pagado,
            GREATEST(
                (f.subtotal_consulta - f.descuento + COALESCE(s.total_servicios, 0)) - COALESCE(pg.total_pagado, 0),
                0
            ) AS saldo_pendiente
        FROM factura f
        JOIN cita_medica c ON f.id_cita = c.id_cita
        JOIN paciente p ON c.id_paciente = p.id_paciente
        LEFT JOIN paciente cod ON p.codeudor_id = cod.id_paciente
        JOIN tipo_consulta tc ON c.id_tipo_consulta = tc.id_tipo_consulta
        LEFT JOIN (
            SELECT id_factura, SUM(cantidad * precio_cobrado) AS total_servicios
            FROM detalle_servicio
            GROUP BY id_factura
        ) s ON s.id_factura = f.id_factura
        LEFT JOIN (
            SELECT id_factura, SUM(monto_pagado) AS total_pagado
            FROM pago
            GROUP BY id_factura
        ) pg ON pg.id_factura = f.id_factura
        ORDER BY f.id_factura DESC;
    """
    return jsonify(query_all(sql))


@facturacion_bp.get("/facturas/<int:id_factura>")
@role_required("recepcionista", "direccion")
def detalle_factura(id_factura):
    factura = query_one(
        """
        SELECT
            f.id_factura,
            TO_CHAR(f.fecha_emision, 'YYYY-MM-DD') AS fecha_emision,
            f.subtotal_consulta,
            f.descuento,
            f.estado_pago,
            f.id_cita,
            p.nombres || ' ' || p.apellidos AS nombre_paciente,
            p.documento AS doc_paciente
        FROM factura f
        JOIN cita_medica c ON f.id_cita = c.id_cita
        JOIN paciente p ON c.id_paciente = p.id_paciente
        WHERE f.id_factura = %s;
        """,
        (id_factura,),
    )
    if not factura:
        return jsonify({"error": "Factura no encontrada."}), 404

    servicios = query_all(
        """
        SELECT
            ds.num_item,
            TO_CHAR(ds.fecha_hora, 'YYYY-MM-DD HH24:MI') AS fecha_hora,
            sa.nombre AS servicio,
            ds.cantidad,
            ds.precio_cobrado,
            (ds.cantidad * ds.precio_cobrado) AS subtotal
        FROM detalle_servicio ds
        JOIN servicio_adicional sa ON ds.id_servicio = sa.id_servicio
        WHERE ds.id_factura = %s
        ORDER BY ds.num_item;
        """,
        (id_factura,),
    )
    pagos = query_all(
        """
        SELECT
            id_pago,
            TO_CHAR(fecha_pago, 'YYYY-MM-DD') AS fecha_pago,
            monto_pagado,
            metodo_pago
        FROM pago
        WHERE id_factura = %s
        ORDER BY id_pago;
        """,
        (id_factura,),
    )
    total_serv = sum(Decimal(str(s["subtotal"])) for s in servicios)
    total_pag = sum(Decimal(str(p["monto_pagado"])) for p in pagos)
    total = calcular_total_factura(factura["subtotal_consulta"], factura["descuento"], total_serv)
    saldo = calcular_saldo(total, total_pag)

    return jsonify({
        "factura": factura,
        "servicios": servicios,
        "pagos": pagos,
        "total_servicios": float(total_serv),
        "total_factura": float(total),
        "total_pagado": float(total_pag),
        "saldo_pendiente": float(saldo),
    })


@facturacion_bp.post("/facturas")
@role_required("recepcionista")
def crear_factura():
    data = request.get_json() or {}
    try:
        id_cita = int(data["id_cita"])
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Debe especificar un id_cita válido."}), 400

    fecha_emision = data.get("fecha_emision") or date.today().isoformat()

    try:
        with transaction() as cur:
            cur.execute(
                """
                SELECT id_cita, estado, id_paciente, id_tipo_consulta
                FROM cita_medica
                WHERE id_cita = %s
                FOR UPDATE;
                """,
                (id_cita,),
            )
            cita = cur.fetchone()
            if not cita:
                return jsonify({"error": "Cita no encontrada."}), 404
            if cita["estado"] not in ("En curso", "Finalizada"):
                return jsonify({
                    "error": f"Solo se pueden facturar citas en estado 'En curso' o 'Finalizada' (actual: '{cita['estado']}')."
                }), 400

            cur.execute("SELECT id_factura FROM factura WHERE id_cita = %s;", (id_cita,))
            if cur.fetchone():
                return jsonify({"error": "Esta cita ya tiene una factura generada."}), 409

            # Cálculo 100% en backend usando tarifas y convenios vigentes en BD
            info = _calcular_tarifa_paciente(cur, cita["id_paciente"], cita["id_tipo_consulta"])
            subtotal = Decimal(str(info["costo_base"]))
            pct = Decimal(str(info["pct_descuento"] or 0))
            descuento = calcular_descuento(subtotal, pct)

            if cita["estado"] == "En curso":
                cur.execute(
                    "UPDATE cita_medica SET estado = 'Finalizada' WHERE id_cita = %s;",
                    (id_cita,),
                )

            cur.execute(
                """
                INSERT INTO factura (fecha_emision, subtotal_consulta, descuento, estado_pago, id_cita)
                VALUES (%s, %s, %s, 'Pendiente de pago', %s)
                RETURNING
                    id_factura,
                    TO_CHAR(fecha_emision, 'YYYY-MM-DD') AS fecha_emision,
                    subtotal_consulta,
                    descuento,
                    estado_pago,
                    id_cita;
                """,
                (fecha_emision, subtotal, descuento, id_cita),
            )
            factura = cur.fetchone()
            return jsonify(factura), 201
    except Error as e:
        return jsonify({"error": str(e)}), 400


@facturacion_bp.post("/facturas/<int:id_factura>/servicios")
@role_required("recepcionista")
def agregar_servicio(id_factura):
    data = request.get_json() or {}
    try:
        id_servicio = int(data["id_servicio"])
        cantidad = int(data.get("cantidad", 1))
        if cantidad <= 0:
            return jsonify({"error": "La cantidad debe ser mayor a cero."}), 400
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Debe indicar id_servicio y cantidad válidos."}), 400

    fecha_hora = data.get("fecha_hora") or datetime.now().isoformat(sep=" ", timespec="seconds")

    try:
        with transaction() as cur:
            # Bloqueo FOR UPDATE sobre la factura: evita colisión concurrente de MAX(num_item)+1
            cur.execute(
                """
                SELECT id_factura, estado_pago, subtotal_consulta, descuento
                FROM factura
                WHERE id_factura = %s
                FOR UPDATE;
                """,
                (id_factura,),
            )
            factura = cur.fetchone()
            if not factura:
                return jsonify({"error": "Factura no encontrada."}), 404
            if factura["estado_pago"] == "Pagada":
                return jsonify({"error": "No se pueden cargar servicios a una factura ya pagada."}), 400

            # Tarifa oficial tomada siempre desde el catálogo en BD
            cur.execute(
                """
                SELECT id_servicio, nombre, costo_unitario
                FROM servicio_adicional
                WHERE id_servicio = %s AND estado = 'Activo';
                """,
                (id_servicio,),
            )
            servicio = cur.fetchone()
            if not servicio:
                return jsonify({"error": "Servicio adicional no encontrado o inactivo."}), 400

            cur.execute(
                "SELECT COALESCE(MAX(num_item), 0) + 1 AS next_item FROM detalle_servicio WHERE id_factura = %s;",
                (id_factura,),
            )
            next_item = cur.fetchone()["next_item"]

            cur.execute(
                """
                INSERT INTO detalle_servicio (
                    id_factura, num_item, fecha_hora, cantidad, precio_cobrado, id_servicio
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING
                    id_factura,
                    num_item,
                    cantidad,
                    precio_cobrado,
                    id_servicio;
                """,
                (
                    id_factura,
                    next_item,
                    fecha_hora,
                    cantidad,
                    servicio["costo_unitario"],
                    id_servicio,
                ),
            )
            item = cur.fetchone()
            return jsonify(item), 201
    except Error as e:
        return jsonify({"error": str(e)}), 400


@facturacion_bp.post("/facturas/<int:id_factura>/pagos")
@role_required("recepcionista")
def registrar_pago(id_factura):
    data = request.get_json() or {}
    metodo = (data.get("metodo_pago") or "").strip()
    if metodo not in METODOS_PAGO:
        return jsonify({"error": "Método de pago no válido. Use Efectivo, Tarjeta o Transferencia."}), 400

    try:
        monto = Decimal(str(data["monto_pagado"])).quantize(Decimal("0.01"))
        if monto <= 0:
            return jsonify({"error": "El monto del pago debe ser mayor a cero."}), 400
    except (KeyError, InvalidOperation, ValueError):
        return jsonify({"error": "Monto de pago inválido."}), 400

    fecha_pago = data.get("fecha_pago") or date.today().isoformat()

    try:
        with transaction() as cur:
            # Bloquear la factura para validar saldo y evitar pagos duplicados o mayores al saldo
            cur.execute(
                """
                SELECT id_factura, subtotal_consulta, descuento, estado_pago
                FROM factura
                WHERE id_factura = %s
                FOR UPDATE;
                """,
                (id_factura,),
            )
            factura = cur.fetchone()
            if not factura:
                return jsonify({"error": "Factura no encontrada."}), 404
            if factura["estado_pago"] == "Pagada":
                return jsonify({"error": "La factura ya se encuentra pagada."}), 400

            cur.execute(
                "SELECT COALESCE(SUM(cantidad * precio_cobrado), 0) AS total FROM detalle_servicio WHERE id_factura = %s;",
                (id_factura,),
            )
            total_serv = cur.fetchone()["total"]

            cur.execute(
                "SELECT COALESCE(SUM(monto_pagado), 0) AS total FROM pago WHERE id_factura = %s;",
                (id_factura,),
            )
            pagado_previo = cur.fetchone()["total"]

            total_factura = calcular_total_factura(factura["subtotal_consulta"], factura["descuento"], total_serv)
            saldo_actual = calcular_saldo(total_factura, pagado_previo)

            if saldo_actual <= 0:
                cur.execute("UPDATE factura SET estado_pago = 'Pagada' WHERE id_factura = %s;", (id_factura,))
                return jsonify({"error": "La factura no tiene saldo pendiente."}), 400

            if monto > saldo_actual:
                return jsonify({
                    "error": f"El monto (${monto:,.0f}) supera el saldo pendiente (${saldo_actual:,.0f})."
                }), 400

            cur.execute(
                """
                INSERT INTO pago (fecha_pago, monto_pagado, metodo_pago, id_factura)
                VALUES (%s, %s, %s, %s)
                RETURNING
                    id_pago,
                    TO_CHAR(fecha_pago, 'YYYY-MM-DD') AS fecha_pago,
                    monto_pagado,
                    metodo_pago;
                """,
                (fecha_pago, monto, metodo, id_factura),
            )
            pago = cur.fetchone()

            nuevo_saldo = calcular_saldo(total_factura, Decimal(str(pagado_previo)) + monto)
            nuevo_estado = "Pagada" if nuevo_saldo == 0 else "Pendiente de pago"
            if nuevo_estado == "Pagada":
                cur.execute("UPDATE factura SET estado_pago = 'Pagada' WHERE id_factura = %s;", (id_factura,))

            return jsonify({
                "pago": pago,
                "total_factura": str(total_factura),
                "saldo_pendiente": str(nuevo_saldo),
                "estado_pago": nuevo_estado,
            }), 201
    except Error as e:
        return jsonify({"error": str(e)}), 400
