"""SQLite storage for documents and review history."""
import sqlite3
from datetime import date
from pathlib import Path

from .practice import Review
from .text import chunk

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (name TEXT PRIMARY KEY, text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS reviews (card TEXT PRIMARY KEY, repetitions INT, interval INT, ease REAL, due TEXT);
"""


class Store:
    def __init__(self, path: str | Path):
        self.path = str(path)
        with self._open() as c:
            c.executescript(SCHEMA)

    def _open(self):
        return sqlite3.connect(self.path)

    def add(self, name: str, text: str):
        with self._open() as c:
            c.execute("INSERT INTO documents VALUES (?, ?) ON CONFLICT(name) DO UPDATE SET text = excluded.text", (name, text))

    def names(self) -> list[str]:
        with self._open() as c:
            return [r[0] for r in c.execute("SELECT name FROM documents ORDER BY name")]

    def chunks(self):
        with self._open() as c:
            rows = c.execute("SELECT name, text FROM documents ORDER BY name").fetchall()
        out = []
        for name, text in rows:
            out += chunk(name, text, len(out))
        return out

    def review(self, card: str) -> Review:
        with self._open() as c:
            r = c.execute("SELECT repetitions, interval, ease, due FROM reviews WHERE card = ?", (card,)).fetchone()
        return Review(r[0], r[1], r[2], date.fromisoformat(r[3])) if r else Review()

    def save(self, card: str, r: Review):
        with self._open() as c:
            c.execute("INSERT OR REPLACE INTO reviews VALUES (?, ?, ?, ?, ?)", (card, r.repetitions, r.interval, r.ease, r.due.isoformat()))
