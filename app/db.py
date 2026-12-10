"""SQLite database wrapper: repeatable migrations and transaction-safe sessions."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

MIGRATIONS = Path(__file__).resolve().parent / "migrations"


class Database:
    def __init__(self, path: str):
        self.path = path
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            self.path, timeout=10, check_same_thread=False, isolation_level=None
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA busy_timeout = 5000")
        if self.path != ":memory:":
            conn.execute("PRAGMA journal_mode = WAL")
        return conn

    @contextmanager
    def session(self, write: bool = False) -> Iterator[sqlite3.Connection]:
        """Commit if the block succeeds, roll back on any error."""
        conn = self._connect()
        try:
            # BEGIN IMMEDIATE takes the write lock upfront to avoid SQLite writer deadlocks.
            conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield conn
            if conn.in_transaction:
                conn.execute("COMMIT")
        except BaseException:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def migrate(self) -> list[str]:
        """Apply any unapplied SQL migrations once and return their filenames."""
        applied_now: list[str] = []
        with self.session(write=True) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS schema_version (name TEXT PRIMARY KEY)")
            seen = {
                row["name"]
                for row in conn.execute("SELECT name FROM schema_version").fetchall()
            }
            for path in sorted(MIGRATIONS.glob("*.sql")):
                if path.name in seen:
                    continue
                conn.executescript(path.read_text(encoding="utf-8"))
                conn.execute("BEGIN IMMEDIATE")
                conn.execute(
                    "INSERT INTO schema_version (name) VALUES (?)",
                    (path.name,),
                )
                applied_now.append(path.name)
        return applied_now
