import sqlite3

from app.database import get_db_path


def seed_data():
    path = get_db_path()
    conn = sqlite3.connect(path)
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM restaurants")
        if cur.fetchone()[0] > 0:
            return

        restaurants = [
            ("rest-1", "Joe's Pizza", 37.7749, -122.4194, 12),
            ("rest-2", "Sushi Palace", 37.7849, -122.4094, 18),
            ("rest-3", "Burger Haven", 37.7649, -122.4294, 10),
            ("rest-4", "Taco Fiesta", 37.7749, -122.4344, 8),
            ("rest-5", "Dragon Noodles", 37.7699, -122.4144, 15),
        ]
        for r in restaurants:
            cur.execute(
                "INSERT OR IGNORE INTO restaurants (id, name, lat, lng, avg_prep_mins) VALUES (?, ?, ?, ?, ?)",
                r,
            )

        menu_items = [
            ("item-1", "rest-1", "Margherita Pizza", 12, 1.0),
            ("item-2", "rest-1", "Pepperoni Pizza", 14, 1.1),
            ("item-3", "rest-1", "Caesar Salad", 5, 0.8),
            ("item-4", "rest-2", "Salmon Roll", 8, 1.0),
            ("item-5", "rest-2", "Dragon Roll", 12, 1.3),
            ("item-6", "rest-2", "Miso Soup", 3, 0.6),
            ("item-7", "rest-3", "Classic Burger", 10, 1.0),
            ("item-8", "rest-3", "Double Cheese Burger", 14, 1.2),
            ("item-9", "rest-3", "Onion Rings", 6, 0.9),
            ("item-10", "rest-4", "Beef Tacos", 6, 0.9),
            ("item-11", "rest-4", "Burrito Bowl", 8, 1.0),
            ("item-12", "rest-4", "Chips & Guac", 4, 0.7),
            ("item-13", "rest-5", "Kung Pao Chicken", 12, 1.2),
            ("item-14", "rest-5", "Beef Noodles", 14, 1.3),
            ("item-15", "rest-5", "Spring Rolls", 6, 0.8),
        ]
        for m in menu_items:
            cur.execute(
                "INSERT OR IGNORE INTO menu_items (id, restaurant_id, name, prep_mins, complexity) VALUES (?, ?, ?, ?, ?)",
                m,
            )

        drivers = [
            ("driver-1", 37.7759, -122.4184),
            ("driver-2", 37.7839, -122.4084),
            ("driver-3", 37.7639, -122.4284),
            ("driver-4", 37.7739, -122.4334),
            ("driver-5", 37.7689, -122.4134),
        ]
        for d in drivers:
            cur.execute("INSERT OR IGNORE INTO drivers (id, lat, lng) VALUES (?, ?, ?)", d)

        conn.commit()
        print("Seed data inserted successfully")
    finally:
        conn.close()
