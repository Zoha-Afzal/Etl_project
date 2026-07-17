from load.db_connection import get_connection


def load_orders(orders):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM order_items")
    cur.execute("DELETE FROM orders")

    for o in orders:
        cur.execute(
            """INSERT INTO orders
            (order_id, customer_id, total_amount, discounted_amount,
             total_products, total_quantity)
            VALUES (%s, %s, %s, %s, %s, %s)""",
            (
                o["order_id"], o["customer_id"], o["total_amount"],
                o["discounted_amount"], o["total_products"], o["total_quantity"],
            ),
        )

        for item in o["products"]:
            cur.execute(
                """INSERT INTO order_items
                (order_id, product_id, title, price, quantity,
                 total, discount_percent, discounted_total)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (
                    o["order_id"], item["product_id"], item["title"],
                    item["price"], item["quantity"], item["total"],
                    item["discount_percent"], item["discounted_total"],
                ),
            )

    conn.commit()
    cur.close()
    conn.close()
    return len(orders)
