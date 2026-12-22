from flask import Blueprint, request, jsonify
from psycopg2 import Error
from backend.auth import role_required
from backend.db import query_all, transaction

pacientes_bp = Blueprint("pacientes", __name__, url_prefix="/api/pacientes")


@pacientes_bp.get("/")
@role_required("recepcionista", "direccion")
def listar_pacientes():
    sql = """
        SELECT
            p.id_paciente,
            p.documento,
            p.nombres,
            p.apellidos,
            TO_CHAR(p.fecha_nac, 'YYYY-MM-DD') AS fecha_nac,
            p.calle,
            p.ciudad,
            p.codeudor_id,
            cod.nombres || ' ' || cod.apellidos AS nombre_codeudor,
            CASE
                WHEN af.id_paciente IS NOT NULL THEN 'Afiliado'
                WHEN ce.id_paciente IS NOT NULL THEN 'Convenio empresarial'
                ELSE 'Particular'
            END AS categoria,
            COALESCE(aseg.nombre, conv.empresa, part.observaciones, '—') AS detalle_categoria,
            COALESCE(conv.pct_descuento, 0) AS pct_descuento,
            COALESCE(
                (SELECT STRING_AGG(tp.telefono, ', ' ORDER BY tp.telefono)
                 FROM telefono_paciente tp
                 WHERE tp.id_paciente = p.id_paciente),
                '—'
            ) AS telefonos
        FROM paciente p
        LEFT JOIN paciente cod ON p.codeudor_id = cod.id_paciente
        LEFT JOIN afiliado af ON af.id_paciente = p.id_paciente
        LEFT JOIN aseguradora aseg ON aseg.id_aseguradora = af.id_aseguradora
        LEFT JOIN particular part ON part.id_paciente = p.id_paciente
        LEFT JOIN convenio_empresarial ce ON ce.id_paciente = p.id_paciente
        LEFT JOIN convenio conv ON conv.id_convenio = ce.id_convenio
        ORDER BY p.id_paciente DESC;
    """
    return jsonify(query_all(sql))


@pacientes_bp.post("/")
@role_required("recepcionista")
def crear_paciente():
    data = request.get_json() or {}
    categoria = (data.get("categoria") or "").strip().lower()
    if categoria not in ("afiliado", "particular", "convenio"):
        return jsonify({"error": "Categoría inválida. Use afiliado, particular o convenio."}), 400

    campos = ["documento", "nombres", "apellidos", "fecha_nac", "calle", "ciudad", "telefono"]
    for c in campos:
        if not (data.get(c) or "").strip():
            return jsonify({"error": f"El campo {c} es obligatorio."}), 400

    codeudor_id = data.get("codeudor_id")
    if codeudor_id in ("", None):
        codeudor_id = None
    else:
        try:
            codeudor_id = int(codeudor_id)
        except (ValueError, TypeError):
            return jsonify({"error": "codeudor_id inválido."}), 400

    try:
        with transaction() as cur:
            cur.execute(
                """
                INSERT INTO paciente (documento, nombres, apellidos, fecha_nac, calle, ciudad, codeudor_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id_paciente, documento, nombres, apellidos;
                """,
                (
                    data["documento"].strip(),
                    data["nombres"].strip(),
                    data["apellidos"].strip(),
                    data["fecha_nac"].strip(),
                    data["calle"].strip(),
                    data["ciudad"].strip(),
                    codeudor_id,
                ),
            )
            pac = cur.fetchone()
            id_pac = pac["id_paciente"]

            cur.execute(
                "INSERT INTO telefono_paciente (id_paciente, telefono) VALUES (%s, %s);",
                (id_pac, data["telefono"].strip()),
            )

            if categoria == "afiliado":
                num_afi = (data.get("num_afiliacion") or "").strip()
                regimen = (data.get("tipo_regimen") or "Contributivo").strip()
                id_aseg = int(data["id_aseguradora"])
                if not num_afi:
                    return jsonify({"error": "num_afiliacion es obligatorio para afiliados."}), 400
                cur.execute(
                    """
                    INSERT INTO afiliado (id_paciente, num_afiliacion, tipo_regimen, id_aseguradora)
                    VALUES (%s, %s, %s, %s);
                    """,
                    (id_pac, num_afi, regimen, id_aseg),
                )
            elif categoria == "convenio":
                id_conv = int(data["id_convenio"])
                cod_emp = (data.get("codigo_empleado") or "").strip()
                if not cod_emp:
                    return jsonify({"error": "codigo_empleado es obligatorio para convenios."}), 400
                cur.execute(
                    """
                    INSERT INTO convenio_empresarial (id_paciente, id_convenio, codigo_empleado)
                    VALUES (%s, %s, %s);
                    """,
                    (id_pac, id_conv, cod_emp),
                )
            else:
                obs = (data.get("observaciones") or "").strip() or None
                cur.execute(
                    "INSERT INTO particular (id_paciente, observaciones) VALUES (%s, %s);",
                    (id_pac, obs),
                )

            return jsonify(pac), 201
    except (KeyError, ValueError, TypeError, Error) as e:
        return jsonify({"error": str(e)}), 400


@pacientes_bp.patch("/<int:id_paciente>/codeudor")
@role_required("recepcionista")
def asignar_codeudor(id_paciente):
    data = request.get_json() or {}
    codeudor_id = data.get("codeudor_id")
    if codeudor_id in ("", None):
        codeudor_id = None
    else:
        try:
            codeudor_id = int(codeudor_id)
        except (ValueError, TypeError):
            return jsonify({"error": "codeudor_id inválido."}), 400
        if codeudor_id == id_paciente:
            return jsonify({"error": "Un paciente no puede ser su propio codeudor."}), 400

    try:
        with transaction() as cur:
            cur.execute(
                """
                UPDATE paciente
                SET codeudor_id = %s
                WHERE id_paciente = %s
                RETURNING id_paciente, codeudor_id;
                """,
                (codeudor_id, id_paciente),
            )
            row = cur.fetchone()
            if not row:
                return jsonify({"error": "Paciente no encontrado."}), 404
            return jsonify(row)
    except Error as e:
        return jsonify({"error": str(e)}), 400
