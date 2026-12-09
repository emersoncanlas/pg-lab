from decimal import Decimal
from app.db.pool import pool


def _deduct_stock(cur,product_id: int, quantity: int) -> None:
    cur.execute(
        "UPDATE products SET stock = stock - %s WHERE id = %s;",
                (quantity, product_id),
    )


def create_order(
    customer_email: str,
    items: list[dict],
    tax_rate: float = 0.12,
) -> dict:
    with pool.connection() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO orders (customer_email, status, total_amount)
                    VALUES (%s, 'completed', 0.00) RETURNING id;
                    """,
                    (customer_email,),
                )
                order_id = cur.fetchone()["id"]
                subtotal = Decimal("0.00")

                for item in items:
                    cur.execute(
                        "SELECT id, name, price, stock FROM products WHERE id = %s FOR UPDATE;",
                        (item["product_id"],),
                    )
                    product = cur.fetchone()
                    if not product:
                        raise ValueError(f"Product {item['product_id']} not found")

                    if product["stock"] < item["quantity"]:
                        raise ValueError(f"Insufficient stock for {product['name']}")

                    subtotal += product["price"] * item["quantity"]

                    cur.execute(
                        """
                        INSERT INTO order_items (order_id, product_id, quantity, unit_price)
                        VALUES (%s, %s, %s, %s);
                        """,
                        (order_id, product["id"], item["quantity"], product["price"]),
                    )
                    _deduct_stock(cur,product["id"], item["quantity"])
                dec=Decimal(str(tax_rate))
                total_amount = subtotal + (subtotal * dec)
                cur.execute(
                    "UPDATE orders SET total_amount = %s WHERE id = %s;",
                    (total_amount, order_id),
                )

                return {
                    "order_id": order_id,
                    "customer_email": customer_email,
                    "total_amount": total_amount,
                }


if __name__ == "__main__":
    # Test 1: Valid order
    order = create_order("buyer@example.com", [{"product_id": 1, "quantity": 1}])
    print("Test 1 passed - Order created:", order)

    # Test 2: Second item out of stock must roll back item 1's stock deduction
    with pool.connection() as check_conn:
        stock_before = check_conn.execute(
            "SELECT stock FROM products WHERE id = 1;"
        ).fetchone()["stock"]

    try:
        create_order(
            "buyer2@example.com",
            [{"product_id": 1, "quantity": 1}, {"product_id": 3, "quantity": 99}],
        )
    except ValueError as err:
        print("Expected error caught:", err)

    with pool.connection() as check_conn:
        stock_after = check_conn.execute(
            "SELECT stock FROM products WHERE id = 1;"
        ).fetchone()["stock"]

    assert stock_after == stock_before, (
        f"ROLLBACK FAILED! Stock dropped from {stock_before} to {stock_after}"
    )
    print(f"Test 2 passed - Rollback verified (stock stayed {stock_after})")