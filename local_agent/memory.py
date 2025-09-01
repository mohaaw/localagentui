from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional, Iterable, Tuple


class Memory:
    """
    Simple SQLite-backed memory for long-term context, plans, and decisions.

    Tables:
      - conversations(id INTEGER PK, conversation_id TEXT, role TEXT, content TEXT, ts DATETIME DEFAULT CURRENT_TIMESTAMP)
      - facts(id INTEGER PK, key TEXT, value TEXT)
    """

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.conn = sqlite3.connect(str(db_path))
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT,
                    role TEXT,
                    content TEXT,
                    ts DATETIME DEFAULT CURRENT_TIMESTAMP
               )"""
        )
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS facts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT,
                    value TEXT
               )"""
        )
        self.conn.commit()

    def add_conversation(self, conversation_id: str, role: str, content: str) -> None:
        self.conn.execute(
            "INSERT INTO conversations(conversation_id, role, content) VALUES (?, ?, ?)",
            (conversation_id, role, content),
        )
        self.conn.commit()

    def get_conversation(self, conversation_id: str, limit: int = 50) -> Iterable[Tuple[str, str]]:
        cur = self.conn.execute(
            "SELECT role, content FROM conversations WHERE conversation_id=? ORDER BY id DESC LIMIT ?",
            (conversation_id, limit),
        )
        yield from cur.fetchall()

    def set_fact(self, key: str, value: str) -> None:
        self.conn.execute("DELETE FROM facts WHERE key=?", (key,))
        self.conn.execute("INSERT INTO facts(key, value) VALUES (?, ?)", (key, value))
        self.conn.commit()

    def get_fact(self, key: str) -> Optional[str]:
        cur = self.conn.execute("SELECT value FROM facts WHERE key=? ORDER BY id DESC LIMIT 1", (key,))
        row = cur.fetchone()
        return row[0] if row else None

    def close(self) -> None:
        try:
            self.conn.close()
        except Exception:
            pass

