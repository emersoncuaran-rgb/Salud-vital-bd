from decimal import Decimal


def calcular_descuento(subtotal, porcentaje=0):
    subtotal = Decimal(str(subtotal))
    porcentaje = Decimal(str(porcentaje))
    if subtotal <= 0 or porcentaje <= 0:
        return Decimal("0.00")
    descuento = (subtotal * porcentaje / Decimal("100")).quantize(Decimal("0.01"))
    return min(descuento, subtotal)


def calcular_total_factura(subtotal_consulta, descuento, total_servicios=0):
    subtotal = Decimal(str(subtotal_consulta))
    desc = min(Decimal(str(descuento)), subtotal)
    servicios = Decimal(str(total_servicios))
    return (subtotal - desc + servicios).quantize(Decimal("0.01"))


def calcular_saldo(total_factura, total_pagado):
    saldo = Decimal(str(total_factura)) - Decimal(str(total_pagado))
    return max(saldo, Decimal("0.00")).quantize(Decimal("0.01"))