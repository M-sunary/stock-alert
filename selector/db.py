import sqlite3
from datetime import datetime, timedelta
from pathlib import Path


class SelectorDB:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_dir = Path(__file__).parent.parent / "data"
            db_dir.mkdir(exist_ok=True)
            db_path = db_dir / "selector.db"
        self.db_path = str(db_path)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS limit_up_stocks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trade_date TEXT NOT NULL,
                    code TEXT NOT NULL,
                    name TEXT,
                    price REAL,
                    change_pct REAL,
                    amount REAL,
                    market_cap REAL,
                    turnover_rate REAL,
                    first_limit_time TEXT,
                    last_limit_time TEXT,
                    break_times INTEGER,
                    limit_stats TEXT,
                    board_count INTEGER,
                    industry TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(trade_date, code)
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS selected_stocks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trade_date TEXT NOT NULL,
                    code TEXT NOT NULL,
                    name TEXT,
                    reason TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(trade_date, code)
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_limit_up_date ON limit_up_stocks(trade_date)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_limit_up_code ON limit_up_stocks(code)
            """)

    def save_limit_up_stocks(self, trade_date: str, stocks: list):
        with sqlite3.connect(self.db_path) as conn:
            for s in stocks:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO limit_up_stocks 
                    (trade_date, code, name, price, change_pct, amount, market_cap, 
                     turnover_rate, first_limit_time, last_limit_time, break_times,
                     limit_stats, board_count, industry)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        trade_date,
                        s.get("code"),
                        s.get("name"),
                        s.get("price"),
                        s.get("change_pct"),
                        s.get("amount"),
                        s.get("market_cap"),
                        s.get("turnover_rate"),
                        s.get("first_limit_time"),
                        s.get("last_limit_time"),
                        s.get("break_times"),
                        s.get("limit_stats"),
                        s.get("board_count"),
                        s.get("industry"),
                    ),
                )

    def has_limit_up_in_days(self, code: str, days: int = 20) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*) FROM limit_up_stocks
                WHERE code = ? AND trade_date >= date('now', '-' || ? || ' days')
            """,
                (code, days),
            )
            return cursor.fetchone()[0] > 0

    def get_recent_limit_up_codes(self, days: int = 20) -> set:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT DISTINCT code FROM limit_up_stocks
                WHERE trade_date >= date('now', '-' || ? || ' days')
            """,
                (days,),
            )
            return {row[0] for row in cursor.fetchall()}

    def save_selected_stocks(self, trade_date: str, stocks: list):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "DELETE FROM selected_stocks WHERE trade_date = ?", (trade_date,)
            )
            for s in stocks:
                conn.execute(
                    """
                    INSERT INTO selected_stocks (trade_date, code, name, reason)
                    VALUES (?, ?, ?, ?)
                """,
                    (trade_date, s.get("code"), s.get("name"), s.get("reason")),
                )

    def get_trading_days(self, days: int = 30) -> list:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT DISTINCT trade_date FROM limit_up_stocks
                ORDER BY trade_date DESC LIMIT ?
            """,
                (days,),
            )
            return [row[0] for row in cursor.fetchall()]
