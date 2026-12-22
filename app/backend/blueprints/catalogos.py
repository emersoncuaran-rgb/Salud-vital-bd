from flask import Blueprint, jsonify
from backend.db import query_all

catalogos_bp = Blueprint("catalogos", __name__, url_prefix="/api/catalogos")


@catalogos_bp.get("/especialidades")
def listar_especialidades():
    return jsonify(query_all("SELECT * FROM especialidad ORDER BY 1;"))


@catalogos_bp.get("/tipos-consulta")
def listar_tipos_consulta():
    return jsonify(query_all("SELECT * FROM tipo_consulta ORDER BY 1;"))


@catalogos_bp.get("/servicios")
def listar_servicios():
    return jsonify(query_all("SELECT * FROM servicio_adicional ORDER BY 1;"))


@catalogos_bp.get("/convenios")
def listar_convenios():
    return jsonify(query_all("SELECT * FROM convenio ORDER BY 1;"))


@catalogos_bp.get("/aseguradoras")
def listar_aseguradoras():
    return jsonify(query_all("SELECT * FROM aseguradora ORDER BY 1;"))