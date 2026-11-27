"""SQLite access + a tiny versioned migration runner.

Why stdlib sqlite3 instead of SQLAlchemy: one user, one process, plain SQL is
easier to read and costs no extra RAM. Migrations are numbered .sql files in
app/migrations; applied versions are recorded in schema_version.
"""
from contextlib import contextmanager
from pathlib import Path
import sqlite3

MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def migrate(conn: sqlite3.Connection) -> list[int]:
    """Apply pending migrations in order. Returns the versions applied."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS schema_version ("
        "version INTEGER PRIMARY KEY, applied_at TEXT DEFAULT CURRENT_TIMESTAMP)"
    )
    done = {r[0] for r in conn.execute("SELECT version FROM schema_version")}
    applied = []
    for f in sorted(MIGRATIONS_DIR.glob("*.sql")):
        version = int(f.name.split("_", 1)[0])
        if version in done:
            continue
        with conn:  # one transaction per migration
            conn.executescript(f.read_text())
            conn.execute("INSERT INTO schema_version(version) VALUES (?)", (version,))
        applied.append(version)
    return applied


@contextmanager
def tx(conn: sqlite3.Connection):
    with conn:
        yield conn
