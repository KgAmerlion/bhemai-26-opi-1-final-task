import os
import sqlite3

DATA_DIR = os.getenv("DATA_DIR", "/app/data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "shorturl.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS short_links (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                short_id   TEXT NOT NULL UNIQUE,
                full_url   TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS ix_short_links_short_id "
            "ON short_links(short_id)"
        )
        conn.commit()


def row_to_stats(row: sqlite3.Row) -> dict:
    return {
        "short_id": row["short_id"],
        "full_url": row["full_url"],
        "created_at": row["created_at"],
    }