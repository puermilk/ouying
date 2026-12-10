"""SQLite 缓存 —— 只存 JSON，不存业务逻辑。"""

from __future__ import annotations

import json
import sqlite3
import threading
import time


class Cache:
    def __init__(self, path: str):
        self.path = path
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(path, check_same_thread=False, timeout=10)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=NORMAL")
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS cache ("
            " key TEXT PRIMARY KEY,"
            " value TEXT NOT NULL,"
            " expires REAL NOT NULL)"
        )
        self._conn.commit()

    def get(self, key: str):
        now = time.time()
        with self._lock:
            row = self._conn.execute(
                "SELECT value, expires FROM cache WHERE key = ?", (key,)
            ).fetchone()
            if row is None:
                return None
            if row[1] <= now:
                self._conn.execute("DELETE FROM cache WHERE key = ?", (key,))
                self._conn.commit()
                return None
        try:
            return json.loads(row[0])
        except (TypeError, ValueError):
            return None

    def set(self, key: str, value, ttl: float):
        payload = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        expires = time.time() + max(1.0, ttl)
        with self._lock:
            self._conn.execute(
                "INSERT INTO cache (key, value, expires) VALUES (?, ?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value, expires = excluded.expires",
                (key, payload, expires),
            )
            self._conn.commit()

    def delete(self, key: str):
        with self._lock:
            self._conn.execute("DELETE FROM cache WHERE key = ?", (key,))
            self._conn.commit()

    def clear(self) -> int:
        with self._lock:
            n = self._conn.execute("DELETE FROM cache").rowcount
            self._conn.commit()
            return n

    def size(self) -> int:
        with self._lock:
            row = self._conn.execute(
                "SELECT COALESCE(SUM(LENGTH(value)), 0) FROM cache"
            ).fetchone()
            return int(row[0] or 0)

    def close(self):
        with self._lock:
            self._conn.close()
