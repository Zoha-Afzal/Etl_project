def transform_order(order):
    return {
        "order_id": order["id"],
        "customer_id": order["userId"],
        "total_amount": round(float(order["total"]), 2),
        "discounted_amount": round(float(order["discountedTotal"]), 2),
        "total_products": int(order["totalProducts"]),
        "total_quantity": int(order["totalQuantity"]),
        "products": [
            {
                "product_id": p["id"],
                "title": p["title"].strip(),
                "price": round(float(p["price"]), 2),
                "quantity": int(p["quantity"]),
                "total": round(float(p["total"]), 2),
                "discount_percent": round(float(p["discountPercentage"]), 2),
                "discounted_total": round(float(p["discountedTotal"]), 2),
            }
            for p in order["products"]
        ],
    }


def transform_orders(orders):
    return [transform_order(o) for o in orders]
