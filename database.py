import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional
from models import AlertRecord


class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        self.db_path = Path(__file__).parent / "data" / "alerts.db"
        self.db_path.parent.mkdir(exist_ok=True)
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(str(self.db_path))

    def _init_db(self):
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS alert_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    stock_code TEXT NOT NULL,
                    stock_name TEXT NOT NULL,
                    signal_type TEXT NOT NULL,
                    message TEXT NOT NULL,
                    price REAL DEFAULT 0,
                    volume_ratio REAL DEFAULT 0,
                    sent INTEGER DEFAULT 0,
                    sent_at TEXT,
                    created_at TEXT NOT NULL
                )
            """)
            conn.commit()

    def add_alert(self, record: AlertRecord) -> int:
        with self._get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO alert_records 
                (stock_code, stock_name, signal_type, message, price, volume_ratio, sent, sent_at, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record.stock_code,
                record.stock_name,
                record.signal_type,
                record.message,
                record.price,
                record.volume_ratio,
                1 if record.sent else 0,
                record.sent_at.isoformat() if record.sent_at else None,
                record.created_at.isoformat()
            ))
            conn.commit()
            return cursor.lastrowid

    def mark_sent(self, alert_id: int):
        with self._get_connection() as conn:
            conn.execute("""
                UPDATE alert_records 
                SET sent = 1, sent_at = ? 
                WHERE id = ?
            """, (datetime.now().isoformat(), alert_id))
            conn.commit()

    def get_alerts(self, limit: int = 50) -> list[AlertRecord]:
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM alert_records 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
            return [self._row_to_record(row) for row in rows]

    def _row_to_record(self, row) -> AlertRecord:
        return AlertRecord(
            id=row["id"],
            stock_code=row["stock_code"],
            stock_name=row["stock_name"],
            signal_type=row["signal_type"],
            message=row["message"],
            price=row["price"],
            volume_ratio=row["volume_ratio"],
            sent=bool(row["sent"]),
            sent_at=datetime.fromisoformat(row["sent_at"]) if row["sent_at"] else None,
            created_at=datetime.fromisoformat(row["created_at"])
        )
