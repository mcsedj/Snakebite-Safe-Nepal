
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent / "snakebite.db"


def create_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS stock_updates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hospital_id TEXT NOT NULL,
                stock INTEGER NOT NULL,
                received_at TEXT NOT NULL
            )
        """)


def save_stock(hospital_id, stock):
    if not isinstance(stock, int) or stock < 0:
        raise ValueError("Stock must be a non-negative integer")

    received_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO stock_updates
                (hospital_id, stock, received_at)
            VALUES (?, ?, ?)
            """,
            (hospital_id, stock, received_at)
        )

    print("Saved to database:", hospital_id, stock)


if __name__ == "__main__":
    create_database()
    print("Database created successfully!")
