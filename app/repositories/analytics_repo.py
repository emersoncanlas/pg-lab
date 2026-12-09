from decimal import Decimal
from app.db.pool import pool


def get_order_revenue_summary(customer_email: str) -> dict | None:
    sql = """
    WITH order_summary AS (
    -- Step 1: Shrink 'tasks' down to 1 row per project_id
    SELECT
        order_id,
        SUM(quantity) AS total_units
    FROM order_items
    GROUP BY order_id
),
expense_summary AS (
    -- Step 2: Shrink 'expenses' down to 1 row per project_id
    SELECT
        order_id,
        SUM(amount_paid) AS total_paid
    FROM order_payments
    GROUP BY order_id
)
    SELECT
        o.id AS order_id,
        COALESCE(oi.total_units,0) AS total_units,
        COALESCE(op.total_paid,0) AS total_paid
    FROM orders o
    LEFT JOIN order_summary oi ON oi.order_id = o.id
    LEFT JOIN expense_summary op ON op.order_id = o.id
    WHERE o.customer_email = %s
    """
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (customer_email,))
            return cur.fetchone()


def _seed_fanout_test_order() -> str:
    test_email = "fanout_test@example.com"
    with pool.connection() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                # Reset previous test run if it exists
                cur.execute("DELETE FROM orders WHERE customer_email = %s;", (test_email,))

                cur.execute(
                    """
                    INSERT INTO orders (customer_email, status, total_amount)
                    VALUES (%s, 'completed', 110.00)
                    RETURNING id;
                    """,
                    (test_email,),
                )
                order_id = cur.fetchone()["id"]

                # 2 line items (total = 2 units)
                cur.execute(
                    """
                    INSERT INTO order_items (order_id, product_id, quantity, unit_price)
                    VALUES
                        (%s, 1, 1, 75.00),
                        (%s, 2, 1, 35.00);
                    """,
                    (order_id, order_id),
                )

                # 2 split payments (total = $110.00)
                cur.execute(
                    """
                    INSERT INTO order_payments (order_id, payment_method, amount_paid)
                    VALUES
                        (%s, 'gcash', 60.00),
                        (%s, 'card', 50.00);
                    """,
                    (order_id, order_id),
                )
    return test_email


if __name__ == "__main__":
    try:
        print("[STEP 1] Seeding 1 order with 2 items (2 units) and 2 split payments ($60 + $50 = $110.00)...")
        email = _seed_fanout_test_order()

        print("[STEP 2] Running get_order_revenue_summary()...")
        row = get_order_revenue_summary(email)
        print(f"[RESULT] Returned row: {row}")

        expected_units = 2
        expected_paid = Decimal("110.00")

        if row["total_units"] != expected_units or row["total_paid"] != expected_paid:
            raise AssertionError(
                f"\n[FAIL] Join Fan-Out Bug in get_order_revenue_summary()!\n"
                f"  -> Column 'total_units': expected {expected_units}, got {row['total_units']}\n"
                f"  -> Column 'total_paid' : expected {expected_paid}, got {row['total_paid']}\n"
                f"  -> Root Cause: Joining orders directly to both order_items (2 rows) and "
                f"order_payments (2 rows) created 4 joined rows before SUM() ran."
            )

        print("[PASS] Revenue and unit totals match exactly (no join fan-out)!")
    finally:
        pool.close()