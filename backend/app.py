

from flask import Flask, jsonify, render_template
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

app = Flask(__name__)

DB_PATH = Path(__file__).resolve().parent / "snakebite.db"

HOSPITALS = {
    "SIRAHA_01": {
        "name": "Siraha Hospital",
        "district": "Siraha",
        "initial_stock": 10
    },
    "DHANUSHA_01": {
        "name": "Dhanusha Hospital",
        "district": "Dhanusha",
        "initial_stock": 15
    },
    "SAPTARI_01": {
        "name": "Saptari Hospital",
        "district": "Saptari",
        "initial_stock": 20
    }
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/hospitals")
def get_hospitals():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT hospital_id, stock, received_at
            FROM stock_updates
            WHERE id IN (
                SELECT MAX(id)
                FROM stock_updates
                GROUP BY hospital_id
            )
        """).fetchall()

    latest = {
        row["hospital_id"]: dict(row)
        for row in rows
    }

    result = []

    for hospital_id, info in HOSPITALS.items():
        record = latest.get(hospital_id)

        stock = record["stock"] if record else None
        last_updated = record["received_at"] if record else None

        if record is None:
            status = "UNKNOWN"
            alert = "No stock data received"
        else:
            # This is a data-receipt status, NOT a
            # verified live connection status.
            status = "DATA RECEIVED"

            if stock == 0:
                alert = "EMPTY STOCK"
            elif stock <= 2:
                alert = "LOW STOCK"
            else:
                alert = "No stock-level alert"

        result.append({
            "hospital_id": hospital_id,
            "hospital_name": info["name"],
            "district": info["district"],
            "stock": stock,
            "initial_stock": info["initial_stock"],
            "last_updated": last_updated,
            "status": status,
            "alert": alert,
            "heartbeat_status": "NOT IMPLEMENTED",
            "simulation": True
        })

    return jsonify(result)


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
