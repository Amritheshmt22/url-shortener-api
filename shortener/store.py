"""SQLite-backed storage for links and click counts."""
import re
import sqlite3
import threading
from urllib.parse import urlparse

from . import codec

ALIAS_RE = re.compile(r"^[A-Za-z0-9_-]{3,32}$")


class StoreError(Exception):
    pass


def valid_url(url: str) -> bool:
    p = urlparse(url)
    return p.scheme in ("http", "https") and bool(p.netloc) and len(url) <= 2048


class LinkStore:
    def __init__(self, path=":memory:"):
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock:
            self._db.execute(
                "CREATE TABLE IF NOT EXISTS links ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT,"
                "code TEXT UNIQUE,"
                "url TEXT NOT NULL,"
                "clicks INTEGER NOT NULL DEFAULT 0)"
            )
            self._db.commit()

    def create(self, url, alias=None):
        if not valid_url(url):
            raise StoreError("url must be a valid http or https address")
        if alias is not None and not ALIAS_RE.match(alias):
            raise StoreError("alias must be 3-32 letters, digits, - or _")
        with self._lock:
            if alias:
                if self._db.execute("SELECT 1 FROM links WHERE code=?", (alias,)).fetchone():
                    raise StoreError("alias already taken")
                self._db.execute("INSERT INTO links(code, url) VALUES (?, ?)", (alias, url))
                self._db.commit()
                return alias
            cur = self._db.execute("INSERT INTO links(code, url) VALUES (NULL, ?)", (url,))
            code = codec.encode(cur.lastrowid + 1000)
            self._db.execute("UPDATE links SET code=? WHERE id=?", (code, cur.lastrowid))
            self._db.commit()
            return code

    def resolve(self, code):
        """Return the target url and count the click, or None."""
        with self._lock:
            row = self._db.execute("SELECT url FROM links WHERE code=?", (code,)).fetchone()
            if not row:
                return None
            self._db.execute("UPDATE links SET clicks=clicks+1 WHERE code=?", (code,))
            self._db.commit()
            return row[0]

    def stats(self, code):
        with self._lock:
            row = self._db.execute(
                "SELECT code, url, clicks FROM links WHERE code=?", (code,)
            ).fetchone()
        return None if not row else {"code": row[0], "url": row[1], "clicks": row[2]}

    def delete(self, code):
        with self._lock:
            cur = self._db.execute("DELETE FROM links WHERE code=?", (code,))
            self._db.commit()
            return cur.rowcount > 0
