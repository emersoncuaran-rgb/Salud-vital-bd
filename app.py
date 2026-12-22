from flask import Flask, jsonify
from backend.config import Config
from backend.db import query_one
from backend.blueprints.catalogos import catalogos_bp
from backend.blueprints.citas import citas_bp
from backend.blueprints.facturacion import facturacion_bp

app = Flask(__name__)
app.config.from_object(Config)

from datetime import date, datetime, time
from decimal import Decimal

def _json_default(obj):
    if isinstance(obj, (datetime, date, time)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return str(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")

app.json.default = _json_default

app.register_blueprint(catalogos_bp)
app.register_blueprint(citas_bp)
app.register_blueprint(facturacion_bp)


@app.get("/health")
def health():
    row = query_one("SELECT 1 AS ok;")
    return jsonify({"status": "ok", "db": row["ok"]})


if __name__ == "__main__":
    app.run(debug=True)