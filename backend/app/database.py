import os
import json
import sqlite3
from contextlib import contextmanager
from typing import List, Optional, Any
from pathlib import Path

DB_PATH = os.environ.get("DB_PATH", "data/eta.db")


def get_db_path() -> str:
    path = Path(DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    return str(path)


@contextmanager
def get_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS restaurants (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                lat REAL NOT NULL,
                lng REAL NOT NULL,
                avg_prep_mins REAL NOT NULL DEFAULT 15,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS menu_items (
                id TEXT PRIMARY KEY,
                restaurant_id TEXT NOT NULL,
                name TEXT NOT NULL,
                prep_mins REAL NOT NULL DEFAULT 10,
                complexity REAL NOT NULL DEFAULT 1.0,
                FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
            );
            CREATE TABLE IF NOT EXISTS drivers (
                id TEXT PRIMARY KEY,
                lat REAL NOT NULL,
                lng REAL NOT NULL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                restaurant_id TEXT NOT NULL,
                customer_lat REAL NOT NULL,
                customer_lng REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                eta_minutes INTEGER NOT NULL,
                items_json TEXT NOT NULL,
                actual_delivery_minutes INTEGER,
                delivery_success INTEGER,
                delivered_on_time INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)
    _migrate_orders_schema()


def _migrate_orders_schema():
    """Add outcome columns to orders if they don't exist."""
    with get_connection() as conn:
        cur = conn.execute("PRAGMA table_info(orders)")
        cols = {row[1] for row in cur.fetchall()}
        for col in ("actual_delivery_minutes", "delivery_success", "delivered_on_time"):
            if col not in cols:
                conn.execute(f"ALTER TABLE orders ADD COLUMN {col} INTEGER")


def get_restaurant(id: str) -> Optional[dict]:
    with get_connection() as conn:
        cur = conn.execute(
            """
            SELECT r.id, r.name, r.lat, r.lng, r.avg_prep_mins,
                COALESCE((SELECT COUNT(*) FROM orders o WHERE o.restaurant_id = r.id AND o.status IN ('pending', 'preparing')), 0) as active_orders
            FROM restaurants r WHERE r.id = ?
            """,
            (id,),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def list_restaurants() -> List[dict]:
    with get_connection() as conn:
        cur = conn.execute(
            """
            SELECT r.id, r.name, r.lat, r.lng, r.avg_prep_mins,
                COALESCE((SELECT COUNT(*) FROM orders o WHERE o.restaurant_id = r.id AND o.status IN ('pending', 'preparing')), 0) as active_orders
            FROM restaurants r ORDER BY r.name
            """
        )
        return [dict(row) for row in cur.fetchall()]


def get_menu_item(id: str) -> Optional[dict]:
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT id, restaurant_id, name, prep_mins, complexity FROM menu_items WHERE id = ?",
            (id,),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def get_menu_items_by_restaurant(restaurant_id: str) -> List[dict]:
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT id, restaurant_id, name, prep_mins, complexity FROM menu_items WHERE restaurant_id = ? ORDER BY name",
            (restaurant_id,),
        )
        return [dict(row) for row in cur.fetchall()]


def get_nearest_driver(lat: float, lng: float) -> Optional[dict]:
    from app.geo import haversine

    with get_connection() as conn:
        cur = conn.execute("SELECT id, lat, lng FROM drivers")
        rows = cur.fetchall()

    min_dist = float("inf")
    nearest = None
    for row in rows:
        d = dict(row)
        dist = haversine(lat, lng, d["lat"], d["lng"])
        if dist < min_dist:
            min_dist = dist
            nearest = d

    return nearest


def create_order(restaurant_id: str, customer_lat: float, customer_lng: float, items: List[dict], eta: int) -> dict:
    import uuid

    order_id = str(uuid.uuid4())
    items_json = json.dumps(items)

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO orders (id, restaurant_id, customer_lat, customer_lng, status, eta_minutes, items_json)
            VALUES (?, ?, ?, ?, 'pending', ?, ?)
            """,
            (order_id, restaurant_id, customer_lat, customer_lng, eta, items_json),
        )

    return get_order(order_id)


def get_order(id: str) -> Optional[dict]:
    with get_connection() as conn:
        cur = conn.execute(
            """SELECT id, restaurant_id, customer_lat, customer_lng, status, eta_minutes, items_json,
               actual_delivery_minutes, delivery_success, delivered_on_time, created_at FROM orders WHERE id = ?""",
            (id,),
        )
        row = cur.fetchone()
        if not row:
            return None

        d = dict(row)
        d["items"] = json.loads(d["items_json"])
        del d["items_json"]
        return d


def get_restaurant_efficiency(restaurant_id: str) -> Optional[dict]:
    """Compute efficiency metrics from completed orders (delivery_success is not null)."""
    if get_restaurant(restaurant_id) is None:
        return None
    with get_connection() as conn:
        cur = conn.execute(
            """
            SELECT
                COUNT(*) as total_orders,
                SUM(CASE WHEN delivery_success = 1 THEN 1 ELSE 0 END) as successful_deliveries,
                SUM(CASE WHEN delivered_on_time = 1 THEN 1 ELSE 0 END) as on_time_deliveries,
                AVG(CASE WHEN actual_delivery_minutes IS NOT NULL THEN actual_delivery_minutes END) as avg_actual_mins
            FROM orders
            WHERE restaurant_id = ? AND delivery_success IS NOT NULL
            """,
            (restaurant_id,),
        )
        row = cur.fetchone()
        if not row:
            return None

        d = dict(row)
        total = d["total_orders"] or 0
        if total == 0:
            return {
                "restaurant_id": restaurant_id,
                "total_orders": 0,
                "success_rate": 0.0,
                "on_time_rate": 0.0,
                "avg_actual_delivery_minutes": None,
            }

        success = d["successful_deliveries"] or 0
        on_time = d["on_time_deliveries"] or 0
        return {
            "restaurant_id": restaurant_id,
            "total_orders": total,
            "success_rate": round(success / total, 4),
            "on_time_rate": round(on_time / total, 4),
            "avg_actual_delivery_minutes": round(d["avg_actual_mins"], 1) if d["avg_actual_mins"] else None,
        }


def get_all_completed_orders_for_ml() -> List[dict]:
    """Return completed orders with outcomes for ML training."""
    with get_connection() as conn:
        cur = conn.execute(
            """
            SELECT o.id, o.restaurant_id, o.eta_minutes, o.items_json, o.customer_lat, o.customer_lng,
                   o.actual_delivery_minutes, o.delivery_success, o.delivered_on_time,
                   r.lat as rest_lat, r.lng as rest_lng
            FROM orders o
            JOIN restaurants r ON o.restaurant_id = r.id
            WHERE o.delivery_success IS NOT NULL
            """
        )
        rows = cur.fetchall()
        return [dict(row) for row in rows]


def record_order_outcome(order_id: str, actual_minutes: int, success: bool, promised_eta: int) -> None:
    """Record delivery outcome for an order. delivered_on_time = 1 if actual <= promised."""
    on_time = 1 if success and actual_minutes <= promised_eta else 0
    with get_connection() as conn:
        conn.execute(
            "UPDATE orders SET status = 'delivered', actual_delivery_minutes = ?, delivery_success = ?, delivered_on_time = ? WHERE id = ?",
            (actual_minutes, 1 if success else 0, on_time, order_id),
        )
