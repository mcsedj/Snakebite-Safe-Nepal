
from flask import Flask, jsonify, render_template
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

app = Flask(__name__)

DB_PATH = Path(__file__).resolve().parent / "snakebite.db"

# Heartbeat timeout: 90 seconds
HEARTBEAT_TIMEOUT = 90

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

        # Get latest stock for each hospital
        stock_rows = conn.execute("""
            SELECT hospital_id, stock, received_at
            FROM stock_updates
            WHERE id IN (
                SELECT MAX(id)
                FROM stock_updates
                GROUP BY hospital_id
            )
        """).fetchall()

        # Get latest heartbeat for each hospital
        heartbeat_rows = conn.execute("""
            SELECT hospital_id, MAX(received_at) AS last_heartbeat
            FROM heartbeats
            GROUP BY hospital_id
        """).fetchall()

    latest_stock = {
        row["hospital_id"]: dict(row)
        for row in stock_rows
    }

    latest_heartbeat = {
        row["hospital_id"]: row["last_heartbeat"]
        for row in heartbeat_rows
    }

    result = []
    now = datetime.now(timezone.utc)

    for hospital_id, info in HOSPITALS.items():

        record = latest_stock.get(hospital_id)

        stock = record["stock"] if record else None
        last_updated = record["received_at"] if record else None

        # Check heartbeat
        last_heartbeat = latest_heartbeat.get(hospital_id)
        heartbeat_status = "UNKNOWN"
        heartbeat_age_seconds = None

        if last_heartbeat:
            try:
                heartbeat_time = datetime.fromisoformat(
                    last_heartbeat
                )

                if heartbeat_time.tzinfo is None:
                    heartbeat_time = heartbeat_time.replace(
                        tzinfo=timezone.utc
                    )

                heartbeat_age_seconds = (
                    now - heartbeat_time
                ).total_seconds()

                if 0 <= heartbeat_age_seconds <= HEARTBEAT_TIMEOUT:
                    heartbeat_status = "ONLINE"

            except ValueError:
                heartbeat_status = "UNKNOWN"

        # Hospital connection status
        status = heartbeat_status

           # Stock alerts based on communication status
        if record is None:
            alert = "NO STOCK DATA"

        elif heartbeat_status != "ONLINE":
            alert = "STOCK UNVERIFIED"

        elif stock == 0:
            alert = "EMPTY STOCK"

        elif stock <= 2:
            alert = "LOW STOCK"

        else:
            alert = "STOCK AVAILABLE"

        result.append({
            "hospital_id": hospital_id,
            "hospital_name": info["name"],
            "district": info["district"],
            "stock": stock,
            "initial_stock": info["initial_stock"],
            "last_updated": last_updated,
            "status": status,
            "alert": alert,
            "heartbeat_status": heartbeat_status,
            "last_heartbeat": last_heartbeat,
            "heartbeat_age_seconds": heartbeat_age_seconds,
            "simulation": True
        })

    return jsonify(result)


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
