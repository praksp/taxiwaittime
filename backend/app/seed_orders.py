"""
Seed sample completed orders with delivery outcomes for ML training.
Creates historical data: success/failure, on-time/late.
"""
import sqlite3
import random
import uuid
from datetime import datetime, timedelta

from app.database import get_db_path
from app.geo import haversine


def seed_order_history():
    """Insert ~100+ completed orders with outcomes across all restaurants."""
    path = get_db_path()
    conn = sqlite3.connect(path)
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM orders WHERE delivery_success IS NOT NULL")
        if cur.fetchone()[0] > 0:
            print("Order history already seeded")
            return

        restaurants = [
            ("rest-1", 37.7749, -122.4194),
            ("rest-2", 37.7849, -122.4094),
            ("rest-3", 37.7649, -122.4294),
            ("rest-4", 37.7749, -122.4344),
            ("rest-5", 37.7699, -122.4144),
        ]

        # Menu items per restaurant: (rest_id, [(item_id, prep_mins)])
        menu_by_rest = {
            "rest-1": [("item-1", 12), ("item-2", 14), ("item-3", 5)],
            "rest-2": [("item-4", 8), ("item-5", 12), ("item-6", 3)],
            "rest-3": [("item-7", 10), ("item-8", 14), ("item-9", 6)],
            "rest-4": [("item-10", 6), ("item-11", 8), ("item-12", 4)],
            "rest-5": [("item-13", 12), ("item-14", 14), ("item-15", 6)],
        }

        base_time = datetime.now() - timedelta(days=30)
        orders_created = 0

        for rest_id, rest_lat, rest_lng in restaurants:
            items = menu_by_rest[rest_id]
            # Vary outcomes per restaurant to create distinct efficiency profiles
            # rest-1: 92% success, 88% on-time (best)
            # rest-2: 85% success, 82% on-time
            # rest-3: 78% success, 75% on-time
            # rest-4: 95% success, 90% on-time (fast tacos)
            # rest-5: 82% success, 70% on-time (noodles can be late)
            success_rates = {"rest-1": 0.92, "rest-2": 0.85, "rest-3": 0.78, "rest-4": 0.95, "rest-5": 0.82}
            on_time_rates = {"rest-1": 0.88, "rest-2": 0.82, "rest-3": 0.75, "rest-4": 0.90, "rest-5": 0.70}

            success_rate = success_rates[rest_id]
            on_time_rate = on_time_rates[rest_id]

            for _ in range(25):  # 25 orders per restaurant = 125 total
                order_id = str(uuid.uuid4())
                # Random customer location within ~5km
                cust_lat = rest_lat + random.uniform(-0.04, 0.04)
                cust_lng = rest_lng + random.uniform(-0.04, 0.04)

                # Random items
                num_items = random.randint(1, 3)
                selected = random.sample(items, min(num_items, len(items)))
                order_items = [{"menu_item_id": s[0], "quantity": random.randint(1, 2)} for s in selected]

                # Promised ETA: 15-45 min based on distance
                dist = haversine(rest_lat, rest_lng, cust_lat, cust_lng)
                base_eta = 15 + int(dist * 8) + random.randint(0, 10)
                promised_eta = min(45, max(15, base_eta))

                # Outcome
                success = random.random() < success_rate
                if success:
                    # Actual delivery: on-time or late based on on_time_rate
                    on_time = random.random() < on_time_rate
                    if on_time:
                        actual = promised_eta - random.randint(0, 5)  # delivered early or on time
                    else:
                        actual = promised_eta + random.randint(2, 15)  # late
                    actual = max(10, min(60, actual))
                    actual_delivery = actual
                    delivery_success = 1
                    delivered_on_time = 1 if actual <= promised_eta else 0
                else:
                    actual_delivery = None
                    delivery_success = 0
                    delivered_on_time = None

                items_json = __import__("json").dumps(order_items)
                created = (base_time + timedelta(days=random.randint(0, 28), hours=random.randint(8, 21))).strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                cur.execute(
                    """
                    INSERT INTO orders (id, restaurant_id, customer_lat, customer_lng, status, eta_minutes, items_json,
                                       actual_delivery_minutes, delivery_success, delivered_on_time, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        order_id,
                        rest_id,
                        cust_lat,
                        cust_lng,
                        "delivered" if success else "failed",
                        promised_eta,
                        items_json,
                        actual_delivery,
                        delivery_success,
                        delivered_on_time,
                        created,
                    ),
                )
                orders_created += 1

        conn.commit()
        print(f"Seeded {orders_created} historical orders with delivery outcomes")
    finally:
        conn.close()
