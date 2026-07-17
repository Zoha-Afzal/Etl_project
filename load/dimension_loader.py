from load.db_connection import get_connection
from datetime import datetime, timedelta


def create_dim_date(conn, start_date="2026-01-01", end_date="2026-12-31"):
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS fact_orders CASCADE")
    cur.execute("DROP TABLE IF EXISTS dim_date CASCADE")
    cur.execute("DROP TABLE IF EXISTS dim_customer CASCADE")
    cur.execute("DROP TABLE IF EXISTS dim_product CASCADE")

    cur.execute("""
        CREATE TABLE dim_date (
            date_key SERIAL PRIMARY KEY,
            full_date DATE UNIQUE NOT NULL,
            day INTEGER NOT NULL,
            day_of_week VARCHAR(10) NOT NULL,
            month INTEGER NOT NULL,
            month_name VARCHAR(10) NOT NULL,
            quarter INTEGER NOT NULL,
            year INTEGER NOT NULL
        )
    """)

    from datetime import date
    d = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)
    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    month_names = ["January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]

    while d <= end:
        cur.execute(
            """INSERT INTO dim_date (full_date, day, day_of_week, month, month_name, quarter, year)
            VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (d, d.day, day_names[d.weekday()], d.month, month_names[d.month - 1], (d.month - 1) // 3 + 1, d.year),
        )
        d += timedelta(days=1)

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM dim_date")
    count = cur.fetchone()[0]
    cur.close()
    print(f"[Dim Date] Created {count} date records")
    return count


def create_dim_customer(conn):
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS dim_customer CASCADE")
    cur.execute("""
        CREATE TABLE dim_customer (
            customer_key SERIAL PRIMARY KEY,
            user_id INTEGER UNIQUE NOT NULL,
            first_name VARCHAR(100),
            last_name VARCHAR(100),
            email VARCHAR(200),
            phone VARCHAR(50),
            gender VARCHAR(20),
            date_of_birth DATE,
            city VARCHAR(100),
            country VARCHAR(100),
            signup_date DATE,
            is_active BOOLEAN,
            start_date TIMESTAMP NOT NULL,
            end_date TIMESTAMP,
            is_current BOOLEAN NOT NULL DEFAULT TRUE
        )
    """)

    cur.execute("""
        INSERT INTO dim_customer
        (user_id, first_name, last_name, email, phone, gender,
         date_of_birth, city, country, signup_date, is_active,
         start_date, end_date, is_current)
        SELECT
            user_id, first_name, last_name, email, phone, gender,
            date_of_birth::date, city, country, signup_date::date, is_active,
            NOW(), NULL, TRUE
        FROM users
    """)

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM dim_customer")
    count = cur.fetchone()[0]
    cur.close()
    print(f"[Dim Customer] Created {count} customer records")
    return count


def create_dim_product(conn):
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS dim_product CASCADE")
    cur.execute("""
        CREATE TABLE dim_product (
            product_key SERIAL PRIMARY KEY,
            product_id INTEGER UNIQUE NOT NULL,
            sku VARCHAR(50),
            product_name VARCHAR(200),
            brand VARCHAR(100),
            category VARCHAR(100),
            supplier VARCHAR(100),
            cost_price DECIMAL(10,2),
            selling_price DECIMAL(10,2),
            discount_percent INTEGER,
            stock_quantity INTEGER,
            warehouse VARCHAR(100),
            weight_kg DECIMAL(10,2),
            color VARCHAR(50),
            warranty_months INTEGER,
            rating DECIMAL(3,1),
            review_count INTEGER,
            start_date TIMESTAMP NOT NULL,
            end_date TIMESTAMP,
            is_current BOOLEAN NOT NULL DEFAULT TRUE
        )
    """)

    cur.execute("""
        INSERT INTO dim_product
        (product_id, sku, product_name, brand, category, supplier,
         cost_price, selling_price, discount_percent, stock_quantity,
         warehouse, weight_kg, color, warranty_months, rating,
         review_count, start_date, end_date, is_current)
        SELECT
            product_id, sku, product_name, brand, category, supplier,
            cost_price, selling_price, discount_percent, stock_quantity,
            warehouse, weight_kg, color, warranty_months, rating,
            review_count, NOW(), NULL, TRUE
        FROM products
    """)

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM dim_product")
    count = cur.fetchone()[0]
    cur.close()
    print(f"[Dim Product] Created {count} product records")
    return count


def create_fact_orders(conn):
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS fact_orders CASCADE")
    cur.execute("""
        CREATE TABLE fact_orders (
            fact_key SERIAL PRIMARY KEY,
            order_id INTEGER NOT NULL,
            customer_key INTEGER REFERENCES dim_customer(customer_key),
            order_date_key INTEGER REFERENCES dim_date(date_key),
            product_key INTEGER REFERENCES dim_product(product_key),
            title VARCHAR(200),
            price DECIMAL(10,2),
            quantity INTEGER,
            total DECIMAL(10,2),
            discount_percent DECIMAL(5,2),
            discounted_total DECIMAL(10,2),
            order_total_amount DECIMAL(10,2),
            order_discounted_amount DECIMAL(10,2)
        )
    """)

    cur.execute("""
        INSERT INTO fact_orders
        (order_id, customer_key, order_date_key, product_key, title,
         price, quantity, total, discount_percent, discounted_total,
         order_total_amount, order_discounted_amount)
        SELECT
            oi.order_id,
            dc.customer_key,
            dd.date_key,
            dp.product_key,
            oi.title,
            oi.price,
            oi.quantity,
            oi.total,
            oi.discount_percent,
            oi.discounted_total,
            o.total_amount,
            o.discounted_amount
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        LEFT JOIN dim_customer dc ON o.customer_id = dc.user_id AND dc.is_current = TRUE
        LEFT JOIN dim_date dd ON dd.full_date = CURRENT_DATE
        LEFT JOIN dim_product dp ON oi.product_id = dp.product_id AND dp.is_current = TRUE
    """)

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM fact_orders")
    count = cur.fetchone()[0]
    cur.close()
    print(f"[Fact Orders] Created {count} order item records")
    return count
