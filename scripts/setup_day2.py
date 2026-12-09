from app.db.pool import pool

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    sku TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price NUMERIC(10, 2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    customer_email TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'completed',
    total_amount NUMERIC(10, 2) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS order_items (
    id SERIAL PRIMARY KEY,
    order_id INT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10, 2) NOT NULL
);

CREATE TABLE IF NOT EXISTS order_payments (
    id SERIAL PRIMARY KEY,
    order_id INT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    payment_method TEXT NOT NULL,
    amount_paid NUMERIC(10, 2) NOT NULL
);
"""

def init_and_seed():
    with pool.connection() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(SCHEMA_SQL)

                products = [
                    ("SKU-101", "Mechanical Keyboard", "Electronics", 75.00, 10),
                    ("SKU-102", "USB-C Hub", "Electronics", 35.00, 5),
                    ("SKU-103", "Desk Mat", "Accessories", 20.00, 2),
                ]
                for p in products:
                    cur.execute(
                        """
                        INSERT INTO products (sku, name, category, price, stock)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (sku) DO NOTHING;
                        """,
                        p
                    )

                cur.execute(
                    "SELECT id, name, stock FROM products WHERE sku = %s;",
                    ("SKU-101",),
                )
                print("Seed verified:", cur.fetchone())

if __name__ == "__main__":
    init_and_seed()