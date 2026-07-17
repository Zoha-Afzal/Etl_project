CREATE TABLE IF NOT EXISTS products (
    product_id INT PRIMARY KEY,
    sku VARCHAR(50),
    product_name VARCHAR(200),
    brand VARCHAR(100),
    category VARCHAR(100),
    supplier VARCHAR(100),
    cost_price DECIMAL(10, 2),
    selling_price DECIMAL(10, 2),
    discount_percent INT,
    stock_quantity INT,
    warehouse VARCHAR(100),
    weight_kg DECIMAL(5, 2),
    color VARCHAR(50),
    warranty_months INT,
    rating DECIMAL(3, 1),
    review_count INT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(200),
    phone VARCHAR(50),
    gender VARCHAR(20),
    date_of_birth DATE,
    city VARCHAR(100),
    country VARCHAR(100),
    signup_date DATE,
    is_active BOOLEAN
);

CREATE TABLE IF NOT EXISTS orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    total_amount DECIMAL(10, 2),
    discounted_amount DECIMAL(10, 2),
    total_products INT,
    total_quantity INT
);

CREATE TABLE IF NOT EXISTS order_items (
    id SERIAL PRIMARY KEY,
    order_id INT,
    product_id INT,
    title VARCHAR(200),
    price DECIMAL(10, 2),
    quantity INT,
    total DECIMAL(10, 2),
    discount_percent DECIMAL(5, 2),
    discounted_total DECIMAL(10, 2),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);
