import secrets
import string
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse

from db import get_conn, init_db, row_to_stats
from shemas import ShortenRequest, ShortenResponse, StatsResponse

init_db()

app = FastAPI(title="Short URL Service", version="1.0.0")

ALPHABET = string.ascii_letters + string.digits


def generate_short_id(length: int = 7) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


@app.post("/shorten", response_model=ShortenResponse, status_code=201)
def shorten(payload: ShortenRequest, request: Request):
    full_url = str(payload.url)
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT short_id FROM short_links WHERE full_url = ?", (full_url,)
        ).fetchone()

        if row is not None:
            short_id = row["short_id"]
        else:
            short_id = generate_short_id()
            while conn.execute(
                "SELECT 1 FROM short_links WHERE short_id = ?", (short_id,)
            ).fetchone():
                short_id = generate_short_id()

            conn.execute(
                "INSERT INTO short_links (short_id, full_url, created_at) "
                "VALUES (?, ?, ?)",
                (short_id, full_url, datetime.now(timezone.utc).isoformat()),
            )
            conn.commit()

        base = str(request.base_url).rstrip("/")
        return {
            "short_id": short_id,
            "short_url": f"{base}/{short_id}",
            "full_url": full_url,
        }
    finally:
        conn.close()


@app.get("/stats/{short_id}", response_model=StatsResponse)
def stats(short_id: str):
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT short_id, full_url, created_at FROM short_links "
            "WHERE short_id = ?",
            (short_id,),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Short link not found")
        return row_to_stats(row)
    finally:
        conn.close()


@app.get("/{short_id}")
def redirect(short_id: str):
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT full_url FROM short_links WHERE short_id = ?", (short_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Short link not found")
        return RedirectResponse(url=row["full_url"], status_code=307)
    finally:
        conn.close()