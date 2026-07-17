from load.db_connection import get_connection


def load_products(products):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM products")

    for p in products:
        cur.execute(
            """INSERT INTO products
            (product_id, sku, product_name, brand, category, supplier,
             cost_price, selling_price, discount_percent, stock_quantity,
             warehouse, weight_kg, color, warranty_months, rating,
             review_count, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                p["product_id"], p["sku"], p["product_name"], p["brand"],
                p["category"], p["supplier"], p["cost_price"], p["selling_price"],
                p["discount_percent"], p["stock_quantity"], p["warehouse"],
                p["weight_kg"], p["color"], p["warranty_months"], p["rating"],
                p["review_count"], p["created_at"], p["updated_at"],
            ),
        )

    conn.commit()
    cur.close()
    conn.close()
    return len(products)
