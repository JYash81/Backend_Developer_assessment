from flask import Flask, jsonify, request
import json
from pathlib import Path

app = Flask(__name__)

DATA_FILE = Path(__file__).resolve().parent / "data" / "customers.json"


def load_customers():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.get("/api/customers")
def get_customers():
    customers = load_customers()
    page = max(int(request.args.get("page", 1)), 1)
    limit = max(int(request.args.get("limit", 10)), 1)

    total = len(customers)
    start = (page - 1) * limit
    end = start + limit
    paginated = customers[start:end]

    return jsonify({
        "data": paginated,
        "total": total,
        "page": page,
        "limit": limit
    }), 200


@app.get("/api/customers/<customer_id>")
def get_customer(customer_id):
    customers = load_customers()
    customer = next((c for c in customers if c["customer_id"] == customer_id), None)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404
    return jsonify(customer), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
