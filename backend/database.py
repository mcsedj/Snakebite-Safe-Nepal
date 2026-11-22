
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

# SQLite database location
DB_PATH = Path(__file__).resolve().parent / "snakebite.db"


# Create database tables
def create_database():
    with sqlite3.connect(DB_PATH) as conn:

        # Store hospital stock updates
        conn.execute("""
            CREATE TABLE IF NOT EXISTS stock_updates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hospital_id TEXT NOT NULL,
                stock INTEGER NOT NULL,
                received_at TEXT NOT NULL
            )
        """)

        # Store hospital heartbeat history
        conn.execute("""
            CREATE TABLE IF NOT EXISTS heartbeats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hospital_id TEXT NOT NULL,
                received_at TEXT NOT NULL
            )
        """)


# Save stock received from ESP32
def save_stock(hospital_id, stock):
    if not isinstance(stock, int) or stock < 0:
        raise ValueError("Stock must be a non-negative integer")

    received_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO stock_updates
                (hospital_id, stock, received_at)
            VALUES (?, ?, ?)
        """, (hospital_id, stock, received_at))

    print("Saved to database:", hospital_id, stock)


# Save heartbeat received from ESP32
def save_heartbeat(hospital_id):
    received_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO heartbeats
                (hospital_id, received_at)
            VALUES (?, ?)
        """, (hospital_id, received_at))

    print("Heartbeat saved:", hospital_id, received_at)


# Run database setup
if __name__ == "__main__":
    create_database()
    print("Database and heartbeat table created successfully!")
