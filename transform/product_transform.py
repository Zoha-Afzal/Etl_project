def transform_product(product):
    return {
        "product_id": product["product_id"],
        "sku": product["sku"].strip(),
        "product_name": product["product_name"].strip().title(),
        "brand": product["brand"].strip().title(),
        "category": product["category"].strip().title(),
        "supplier": product["supplier"].strip(),
        "cost_price": round(float(product["cost_price"]), 2),
        "selling_price": round(float(product["selling_price"]), 2),
        "discount_percent": int(product["discount_percent"]),
        "stock_quantity": int(product["stock_quantity"]),
        "warehouse": product["warehouse"].strip().title(),
        "weight_kg": round(float(product["weight_kg"]), 2),
        "color": product["color"].strip().title(),
        "warranty_months": int(product["warranty_months"]),
        "rating": round(float(product["rating"]), 1),
        "review_count": int(product["review_count"]),
        "created_at": product["created_at"].strip(),
        "updated_at": product["updated_at"].strip(),
    }


def transform_products(products):
    return [transform_product(p) for p in products]
