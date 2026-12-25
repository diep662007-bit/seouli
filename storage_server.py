from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
import sqlite3
from pathlib import Path
from typing import Any, Literal, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from exceptions import DuplicateEntityError, EntityNotFoundError, InvalidEntityError

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "seouly_storage.db"

app = FastAPI(title="Seouly Storage Server - Customers, Orders & Staff")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS staff (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'STAFF', -- ADMIN | CASHIER | WAITER | CHEF
                phone TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_code TEXT NOT NULL UNIQUE,
                customer_name TEXT NOT NULL,
                customer_phone TEXT,
                table_code TEXT,
                staff_id INTEGER REFERENCES staff(id) ON DELETE SET NULL,
                status TEXT NOT NULL DEFAULT 'PENDING', -- PENDING | COOKING | SERVED | PAID | CANCELLED
                note TEXT,
                total_amount TEXT NOT NULL DEFAULT '0',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
                product_id INTEGER,
                product_name TEXT NOT NULL,
                spice_level TEXT,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                unit_price TEXT NOT NULL,
                subtotal TEXT NOT NULL
            );
            """
        )


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.exception_handler(EntityNotFoundError)
async def handle_not_found(_: Any, exc: EntityNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(DuplicateEntityError)
async def handle_duplicate(_: Any, exc: DuplicateEntityError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(InvalidEntityError)
async def handle_invalid(_: Any, exc: InvalidEntityError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# --- Schemas ---
class StaffCreate(BaseModel):
    code: str = Field(..., min_length=1)
    full_name: str = Field(..., min_length=1)
    role: Literal["ADMIN", "CASHIER", "WAITER", "CHEF"] = "WAITER"
    phone: Optional[str] = None
    is_active: bool = True


class StaffUpdate(BaseModel):
    full_name: Optional[str] = None
    role: Optional[Literal["ADMIN", "CASHIER", "WAITER", "CHEF"]] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None


class OrderItemInput(BaseModel):
    product_id: Optional[int] = None
    product_name: str = Field(..., min_length=1)
    spice_level: Optional[str] = None
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(..., ge=0)


class OrderCreate(BaseModel):
    order_code: str = Field(..., min_length=1)
    customer_name: str = Field(..., min_length=1)
    customer_phone: Optional[str] = None
    table_code: Optional[str] = None
    staff_id: Optional[int] = None
    note: Optional[str] = None
    items: list[OrderItemInput] = Field(..., min_length=1)


class OrderStatusUpdate(BaseModel):
    status: Literal["PENDING", "COOKING", "SERVED", "PAID", "CANCELLED"]
    staff_id: Optional[int] = None


# --- Staff Endpoints ---
@app.post("/api/staff", status_code=201)
def create_staff(payload: StaffCreate) -> dict[str, Any]:
    ts = now_iso()
    try:
        with get_conn() as conn:
            cur = conn.execute(
                """
                INSERT INTO staff (code, full_name, role, phone, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    payload.code.strip(),
                    payload.full_name.strip(),
                    payload.role,
                    payload.phone,
                    1 if payload.is_active else 0,
                    ts,
                ),
            )
            staff_id = cur.lastrowid
            row = conn.execute("SELECT * FROM staff WHERE id = ?", (staff_id,)).fetchone()
    except sqlite3.IntegrityError as exc:
        raise DuplicateEntityError(f"Mã nhân viên '{payload.code}' đã tồn tại.") from exc

    return dict(row)


@app.get("/api/staff")
def list_staff(only_active: bool = False) -> list[dict[str, Any]]:
    sql = "SELECT * FROM staff"
    params: tuple[Any, ...] = ()
    if only_active:
        sql += " WHERE is_active = 1"
    sql += " ORDER BY id DESC"
    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


@app.patch("/api/staff/{staff_id}")
def update_staff(staff_id: int, payload: StaffUpdate) -> dict[str, Any]:
    with get_conn() as conn:
        existing = conn.execute("SELECT * FROM staff WHERE id = ?", (staff_id,)).fetchone()
        if existing is None:
            raise EntityNotFoundError(f"Không tìm thấy nhân viên id={staff_id}.")

        full_name = payload.full_name if payload.full_name is not None else existing["full_name"]
        role = payload.role if payload.role is not None else existing["role"]
        phone = payload.phone if payload.phone is not None else existing["phone"]
        is_active = (
            (1 if payload.is_active else 0)
            if payload.is_active is not None
            else existing["is_active"]
        )

        conn.execute(
            """
            UPDATE staff
            SET full_name = ?, role = ?, phone = ?, is_active = ?
            WHERE id = ?
            """,
            (full_name, role, phone, is_active, staff_id),
        )
        row = conn.execute("SELECT * FROM staff WHERE id = ?", (staff_id,)).fetchone()
    return dict(row)


# --- Customer Orders Endpoints ---
def _fetch_order_with_items(conn: sqlite3.Connection, order_id: int) -> dict[str, Any]:
    order_row = conn.execute(
        """
        SELECT o.*, s.full_name AS staff_name, s.code AS staff_code
        FROM orders o
        LEFT JOIN staff s ON o.staff_id = s.id
        WHERE o.id = ?
        """,
        (order_id,),
    ).fetchone()
    if order_row is None:
        raise EntityNotFoundError(f"Không tìm thấy đơn hàng id={order_id}.")

    items = conn.execute(
        "SELECT * FROM order_items WHERE order_id = ? ORDER BY id ASC",
        (order_id,),
    ).fetchall()

    data = dict(order_row)
    data["total_amount"] = float(data["total_amount"])
    data["items"] = [
        {
            **dict(it),
            "unit_price": float(it["unit_price"]),
            "subtotal": float(it["subtotal"]),
        }
        for it in items
    ]
    return data


@app.post("/api/orders", status_code=201)
def create_order(payload: OrderCreate) -> dict[str, Any]:
    ts = now_iso()
    total = Decimal("0")
    computed_items: list[tuple[Any, ...]] = []

    for it in payload.items:
        subtotal = it.unit_price * it.quantity
        total += subtotal
        computed_items.append(
            (
                it.product_id,
                it.product_name.strip(),
                it.spice_level,
                it.quantity,
                str(it.unit_price),
                str(subtotal),
            )
        )

    try:
        with get_conn() as conn:
            if payload.staff_id is not None:
                staff_row = conn.execute("SELECT id FROM staff WHERE id = ?", (payload.staff_id,)).fetchone()
                if staff_row is None:
                    raise EntityNotFoundError(f"Không tìm thấy nhân viên phụ trách id={payload.staff_id}.")

            cur = conn.execute(
                """
                INSERT INTO orders (
                    order_code, customer_name, customer_phone, table_code,
                    staff_id, status, note, total_amount, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, 'PENDING', ?, ?, ?, ?)
                """,
                (
                    payload.order_code.strip(),
                    payload.customer_name.strip(),
                    payload.customer_phone,
                    payload.table_code,
                    payload.staff_id,
                    payload.note,
                    str(total),
                    ts,
                    ts,
                ),
            )
            order_id = cur.lastrowid

            conn.executemany(
                """
                INSERT INTO order_items (
                    order_id, product_id, product_name, spice_level,
                    quantity, unit_price, subtotal
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [(order_id, *row) for row in computed_items],
            )
            return _fetch_order_with_items(conn, order_id)
    except sqlite3.IntegrityError as exc:
        raise DuplicateEntityError(f"Mã đơn '{payload.order_code}' đã tồn tại.") from exc


@app.get("/api/orders")
def list_orders(
    status: Optional[str] = None,
    customer_phone: Optional[str] = Query(default=None),
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []

    if status:
        clauses.append("o.status = ?")
        params.append(status)
    if customer_phone:
        clauses.append("o.customer_phone LIKE ?")
        params.append(f"%{customer_phone.strip()}%")

    where_sql = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    with get_conn() as conn:
        rows = conn.execute(
            f"""
            SELECT o.id
            FROM orders o
            {where_sql}
            ORDER BY o.id DESC
            """,
            params,
        ).fetchall()
        return [_fetch_order_with_items(conn, r["id"]) for r in rows]


@app.patch("/api/orders/{order_id}/status")
def update_order_status(order_id: int, payload: OrderStatusUpdate) -> dict[str, Any]:
    ts = now_iso()
    with get_conn() as conn:
        existing = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        if existing is None:
            raise EntityNotFoundError(f"Không tìm thấy đơn hàng id={order_id}.")

        staff_id = payload.staff_id if payload.staff_id is not None else existing["staff_id"]
        if staff_id is not None:
            staff_row = conn.execute("SELECT id FROM staff WHERE id = ?", (staff_id,)).fetchone()
            if staff_row is None:
                raise EntityNotFoundError(f"Không tìm thấy nhân viên id={staff_id}.")

        conn.execute(
            "UPDATE orders SET status = ?, staff_id = ?, updated_at = ? WHERE id = ?",
            (payload.status, staff_id, ts, order_id),
        )
        return _fetch_order_with_items(conn, order_id)