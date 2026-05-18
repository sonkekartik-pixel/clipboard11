# clipboard_manager/database.py
import sqlite3
import time
from datetime import datetime, timedelta
from typing import Optional

class Entry:
    def __init__(self, row: tuple):
        self.id = row[0]
        self.text = row[1]
        self.copied_at = row[2]
        self.last_used_at = row[3]
        self.is_favorite = bool(row[4])

    def to_dict(self):
        return {
            'id': self.id,
            'text': self.text,
            'copied_at': self.copied_at,
            'last_used_at': self.last_used_at,
            'is_favorite': self.is_favorite,
        }

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self._init_tables()

    def _init_tables(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL UNIQUE,
                copied_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_used_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_favorite BOOLEAN DEFAULT 0
            )
        """)
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_copied_at ON entries(copied_at)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_last_used_at ON entries(last_used_at)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_is_favorite ON entries(is_favorite)")
        self.conn.commit()

    def insert_entry(self, text: str) -> int:
        existing = self.conn.execute(
            "SELECT id FROM entries WHERE text = ?", (text,)
        ).fetchone()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if existing:
            self.conn.execute(
                "UPDATE entries SET last_used_at = ?, copied_at = ? WHERE id = ?",
                (now, now, existing[0])
            )
            self.conn.commit()
            return existing[0]
        cursor = self.conn.execute(
            "INSERT INTO entries (text, copied_at, last_used_at) VALUES (?, ?, ?)",
            (text, now, now)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_all_entries(self) -> list:
        cursor = self.conn.execute(
            "SELECT id, text, copied_at, last_used_at, is_favorite FROM entries ORDER BY last_used_at DESC"
        )
        return [Entry(row).to_dict() for row in cursor.fetchall()]

    def get_entry(self, entry_id: int) -> Optional[dict]:
        row = self.conn.execute(
            "SELECT id, text, copied_at, last_used_at, is_favorite FROM entries WHERE id = ?",
            (entry_id,)
        ).fetchone()
        return Entry(row).to_dict() if row else None

    def search_entries(self, query: str) -> list:
        cursor = self.conn.execute(
            "SELECT id, text, copied_at, last_used_at, is_favorite FROM entries WHERE text LIKE ? ORDER BY last_used_at DESC",
            (f"%{query}%",)
        )
        return [Entry(row).to_dict() for row in cursor.fetchall()]

    def toggle_favorite(self, entry_id: int):
        self.conn.execute(
            "UPDATE entries SET is_favorite = NOT is_favorite WHERE id = ?",
            (entry_id,)
        )
        self.conn.commit()

    def cleanup_old_entries(self, days: int = 30):
        cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
        self.conn.execute(
            "DELETE FROM entries WHERE copied_at < ? AND is_favorite = 0",
            (cutoff,)
        )
        self.conn.commit()