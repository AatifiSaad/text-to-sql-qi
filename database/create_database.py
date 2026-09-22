"""Create a small store database for our Text-to-SQL project."""

from pathlib import Path
import sqlite3


# Keep the database beside this script, regardless of where we run it from.
DATABASE_PATH = Path(__file__).resolve().parent / "store.db"


def main():
    # Connecting creates the database file if it does not exist yet.
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        # Require orders to refer to customers and products that exist.
        connection.execute("PRAGMA foreign_keys = ON")

        # Commit all changes together, or undo them if something fails.
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    city TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    price_cents INTEGER NOT NULL CHECK (price_cents >= 0)
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY,
                    customer_id INTEGER NOT NULL REFERENCES customers(id),
                    product_id INTEGER NOT NULL REFERENCES products(id),
                    quantity INTEGER NOT NULL CHECK (quantity > 0),
                    order_date TEXT NOT NULL
                )
            """)

            # Fixed IDs prevent duplicate sample rows when we run this again.
            connection.executemany(
                "INSERT INTO customers VALUES (?, ?, ?) ON CONFLICT(id) DO NOTHING",
                [(1, "Aisha", "Denver"), (2, "Ben", "Austin"), (3, "Carlos", "Denver")],
            )
            connection.executemany(
                "INSERT INTO products VALUES (?, ?, ?) ON CONFLICT(id) DO NOTHING",
                [(1, "Keyboard", 5000), (2, "Mouse", 2500), (3, "Monitor", 20000)],
            )
            connection.executemany(
                "INSERT INTO orders VALUES (?, ?, ?, ?, ?) ON CONFLICT(id) DO NOTHING",
                [
                    (1, 1, 1, 1, "2026-09-01"),
                    (2, 1, 2, 2, "2026-09-02"),
                    (3, 2, 3, 1, "2026-09-03"),
                    (4, 3, 2, 1, "2026-09-04"),
                ],
            )

        print(f"Database ready: {DATABASE_PATH}")
        for table in ("customers", "products", "orders"):
            # Table names come only from the fixed list above.
            count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} rows")

        # JOIN combines related rows using their customer and product IDs.
        purchases = connection.execute("""
            SELECT customers.name, products.name, orders.quantity,
                   products.price_cents * orders.quantity AS total_cents
            FROM orders
            JOIN customers ON orders.customer_id = customers.id
            JOIN products ON orders.product_id = products.id
            ORDER BY orders.id
        """).fetchall()

        print("\nSaved purchases:")
        for customer, product, quantity, total_cents in purchases:
            print(f"{customer} | {product} | quantity {quantity} | ${total_cents / 100:.2f}")
    finally:
        connection.close()


# Run main only when this file is executed directly.
if __name__ == "__main__":
    main()
