import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "database": "etl_project",
    "user": "postgres",
    "password": "password"
}

try:
    conn = psycopg2.connect(**DB_CONFIG)
    print("✅ Connected Successfully!")

    cur = conn.cursor()

    cur.execute("SELECT version();")

    print(cur.fetchone())

    cur.close()
    conn.close()

except Exception as e:
    print("Connection Failed")
    print(e)