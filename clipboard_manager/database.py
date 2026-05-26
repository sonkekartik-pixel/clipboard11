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
        self.type = row[5] if len(row) > 5 else "Text"
        self.source_app = row[6] if len(row) > 6 else "Unknown"
        self.source_title = row[7] if len(row) > 7 else "Unknown"

    def to_dict(self):
        return {
            'id': self.id,
            'text': self.text,
            'copied_at': self.copied_at,
            'last_used_at': self.last_used_at,
            'is_favorite': self.is_favorite,
            'type': self.type,
            'source_app': self.source_app,
            'source_title': self.source_title
        }

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_tables()

    def _classify_text(self, text: str) -> str:
        text_stripped = text.strip()
        if text_stripped.startswith(("http://", "https://", "www.")) or (len(text_stripped.split()) == 1 and "." in text_stripped and "/" in text_stripped):
            return "URL"
        code_keywords = ["def ", "import ", "const ", "let ", "var ", "function ", "class ", "SELECT ", "INSERT ", "UPDATE ", "html", "public ", "private ", "void ", "return ", "{", "}", "constData"]
        if any(kw in text for kw in code_keywords) or len(text.split('\n')) > 3:
            return "Code"
        return "Text"

    def _init_tables(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL UNIQUE,
                copied_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_used_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_favorite BOOLEAN DEFAULT 0,
                type TEXT DEFAULT 'Text',
                source_app TEXT DEFAULT 'Unknown',
                source_title TEXT DEFAULT 'Unknown'
            )
        """)
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_copied_at ON entries(copied_at)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_last_used_at ON entries(last_used_at)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_is_favorite ON entries(is_favorite)")
        self.conn.commit()

        # Safely migrate existing databases to add 'type' column
        try:
            self.conn.execute("ALTER TABLE entries ADD COLUMN type TEXT DEFAULT 'Text'")
            self.conn.commit()
        except sqlite3.OperationalError:
            pass # Already exists

        # Safely migrate existing databases to add 'source_app' column
        try:
            self.conn.execute("ALTER TABLE entries ADD COLUMN source_app TEXT DEFAULT 'Unknown'")
            self.conn.commit()
        except sqlite3.OperationalError:
            pass # Already exists

        # Safely migrate existing databases to add 'source_title' column
        try:
            self.conn.execute("ALTER TABLE entries ADD COLUMN source_title TEXT DEFAULT 'Unknown'")
            self.conn.commit()
        except sqlite3.OperationalError:
            pass # Already exists

        # Backfill classifications for legacy entries
        cursor = self.conn.execute("SELECT id, text FROM entries WHERE type = 'Text' OR type IS NULL")
        rows = cursor.fetchall()
        if rows:
            for row_id, text in rows:
                resolved_type = self._classify_text(text)
                self.conn.execute("UPDATE entries SET type = ? WHERE id = ?", (resolved_type, row_id))
            self.conn.commit()

    def insert_entry(self, text: str, source_app: str = "Unknown", source_title: str = "Unknown") -> int:
        existing = self.conn.execute(
            "SELECT id FROM entries WHERE text = ?", (text,)
        ).fetchone()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if existing:
            # If the entry already exists, bump timestamps. We also preserve the original source application,
            # but if it is currently 'Unknown' and we now have a real one, we can fill it in.
            current = self.conn.execute(
                "SELECT source_app FROM entries WHERE id = ?", (existing[0],)
            ).fetchone()
            
            update_source = False
            if source_app != "Unknown" and source_app != "ClipVault":
                update_source = True
            elif current and current[0] == "Unknown":
                update_source = True
                
            if update_source:
                self.conn.execute(
                    "UPDATE entries SET last_used_at = ?, copied_at = ?, source_app = ?, source_title = ? WHERE id = ?",
                    (now, now, source_app, source_title, existing[0])
                )
            else:
                self.conn.execute(
                    "UPDATE entries SET last_used_at = ?, copied_at = ? WHERE id = ?",
                    (now, now, existing[0])
                )
            self.conn.commit()
            return existing[0]
            
        # Classify on insertion
        resolved_type = self._classify_text(text)
        cursor = self.conn.execute(
            "INSERT INTO entries (text, copied_at, last_used_at, type, source_app, source_title) VALUES (?, ?, ?, ?, ?, ?)",
            (text, now, now, resolved_type, source_app, source_title)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_all_entries(self, days: Optional[int] = None, type_filter: Optional[str] = None, limit: Optional[int] = 40) -> list:
        query = "SELECT id, text, copied_at, last_used_at, is_favorite, type, source_app, source_title FROM entries WHERE 1=1"
        params = []
        
        if days is not None:
            cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
            query += " AND last_used_at >= ?"
            params.append(cutoff)
            
        if type_filter is not None and type_filter != "All" and type_filter != "All Clips":
            query += " AND type = ?"
            params.append(type_filter)
            
        query += " ORDER BY last_used_at DESC"
        
        if limit is not None:
            query += " LIMIT ?"
            params.append(limit)
            
        cursor = self.conn.execute(query, params)
        return [Entry(row).to_dict() for row in cursor.fetchall()]

    def get_entry(self, entry_id: int) -> Optional[dict]:
        row = self.conn.execute(
            "SELECT id, text, copied_at, last_used_at, is_favorite, type, source_app, source_title FROM entries WHERE id = ?",
            (entry_id,)
        ).fetchone()
        return Entry(row).to_dict() if row else None

    def search_entries(self, query_text: str, days: Optional[int] = None, type_filter: Optional[str] = None, limit: Optional[int] = 40) -> list:
        query = "SELECT id, text, copied_at, last_used_at, is_favorite, type, source_app, source_title FROM entries WHERE text LIKE ?"
        params = [f"%{query_text}%"]
        
        if days is not None:
            cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
            query += " AND last_used_at >= ?"
            params.append(cutoff)
            
        if type_filter is not None and type_filter != "All" and type_filter != "All Clips":
            query += " AND type = ?"
            params.append(type_filter)
            
        query += " ORDER BY last_used_at DESC"
        
        if limit is not None:
            query += " LIMIT ?"
            params.append(limit)
            
        cursor = self.conn.execute(query, params)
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

    def count_expiring_entries(self, days: int) -> int:
        cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
        cursor = self.conn.execute(
            "SELECT COUNT(*) FROM entries WHERE copied_at < ? AND is_favorite = 0",
            (cutoff,)
        )
        return cursor.fetchone()[0]