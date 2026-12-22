from datetime import date, datetime
from flask import Blueprint, request, jsonify
from psycopg2 import Error
from backend.db import query_one, query_all, execute
from backend.services.pricing import calcular_total_factura, calcular_saldo

facturacion_bp = Blueprint("facturacion", __name__, url_prefix="/api/facturacion")

METODOS_PAGO = {"Efectivo", "Tarjeta", "Transferencia"}


@facturacion_bp.post("/facturas")
def crear_factura():
    data = request.get_json() or {}
    sql = """
        INSERT INTO factura (fecha_emision, subtotal_consulta, descuento, id_cita)
        VALUES (%s, %s, %s, %s)
        RETURNING id_factura, estado_pago;
    """
    try:
        factura = execute(
            sql,
            (
                data.get("fecha_emision", date.today().isoformat()),
                data["subtotal_consulta"],
                data.get("descuento", 0),
                data["id_cita"],
            ),
            returning=True,
        )
        return jsonify(factura), 201
    except (KeyError, Error) as e:
        return jsonify({"error": str(e)}), 400


@facturacion_bp.post("/facturas/<int:id_factura>/servicios")
def agregar_servicio(id_factura):
    data = request.get_json() or {}
    row = query_one(
        "SELECT COALESCE(MAX(num_item), 0) + 1 AS next_item FROM detalle_servicio WHERE id_factura = %s;",
        (id_factura,),
    )
    sql = """
        INSERT INTO detalle_servicio (
            id_factura, num_item, fecha_hora, cantidad, precio_cobrado, id_servicio
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id_factura, num_item;
    """
    try:
        item = execute(
            sql,
            (
                id_factura,
                row["next_item"],
                data.get("fecha_hora", datetime.now().isoformat(sep=" ", timespec="seconds")),
                data["cantidad"],
                data["precio_cobrado"],
                data["id_servicio"],
            ),
            returning=True,
        )
        return jsonify(item), 201
    except (KeyError, Error) as e:
        return jsonify({"error": str(e)}), 400


@facturacion_bp.post("/facturas/<int:id_factura>/pagos")
def registrar_pago(id_factura):
    data = request.get_json() or {}
    metodo = data.get("metodo_pago")
    if metodo not in METODOS_PAGO:
        return jsonify({"error": "Método de pago no válido."}), 400

    sql = """
        INSERT INTO pago (fecha_pago, monto_pagado, metodo_pago, id_factura)
        VALUES (%s, %s, %s, %s)
        RETURNING id_pago, monto_pagado, metodo_pago;
    """
    try:
        pago = execute(
            sql,
            (data.get("fecha_pago", date.today().isoformat()), data["monto_pagado"], metodo, id_factura),
            returning=True,
        )

        # Recalcular si ya quedó pagada
        f = query_one("SELECT subtotal_consulta, descuento FROM factura WHERE id_factura = %s;", (id_factura,))
        serv = query_one(
            "SELECT COALESCE(SUM(cantidad * precio_cobrado), 0) AS total FROM detalle_servicio WHERE id_factura = %s;",
            (id_factura,),
        )
        pag = query_one(
            "SELECT COALESCE(SUM(monto_pagado), 0) AS total FROM pago WHERE id_factura = %s;",
            (id_factura,),
        )
        total = calcular_total_factura(f["subtotal_consulta"], f["descuento"], serv["total"])
        saldo = calcular_saldo(total, pag["total"])

        if saldo == 0:
            execute("UPDATE factura SET estado_pago = 'Pagada' WHERE id_factura = %s;", (id_factura,))

        return jsonify({"pago": pago, "total_factura": str(total), "saldo_pendiente": str(saldo)}), 201
    except (KeyError, Error) as e:
        return jsonify({"error": str(e)}), 400