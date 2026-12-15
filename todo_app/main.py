from fastapi import FastAPI, HTTPException

from db import get_conn, init_db, row_to_item
from schemas import ItemCreate, ItemUpdate, ItemOut

init_db()

app = FastAPI(title="ToDo Service", version="1.0.0")


@app.post("/items", response_model=ItemOut, status_code=201)
def create_item(payload: ItemCreate):
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (payload.title, payload.description, int(payload.completed)),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM items WHERE id = ?", (cur.lastrowid,)).fetchone()
        return row_to_item(row)
    finally:
        conn.close()


@app.get("/items", response_model=list[ItemOut])
def list_items():
    conn = get_conn()
    try:
        rows = conn.execute("SELECT * FROM items ORDER BY id").fetchall()
        return [row_to_item(r) for r in rows]
    finally:
        conn.close()


@app.get("/items/{item_id}", response_model=ItemOut)
def get_item(item_id: int):
    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Item not found")
        return row_to_item(row)
    finally:
        conn.close()


@app.put("/items/{item_id}", response_model=ItemOut)
def update_item(item_id: int, patch: ItemUpdate):
    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Item not found")

        fields, values = [], []
        for name, value in patch.model_dump(exclude_unset=True).items():
            fields.append(f"{name} = ?")
            values.append(int(value) if name == "completed" else value)

        if fields:
            values.append(item_id)
            conn.execute(f"UPDATE items SET {', '.join(fields)} WHERE id = ?", values)
            conn.commit()

        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        return row_to_item(row)
    finally:
        conn.close()


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    conn = get_conn()
    try:
        cur = conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Item not found")
        return None
    finally:
        conn.close()