import psycopg2
import os


DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "database": os.getenv("POSTGRES_DB", "etl_project"),
    "user": os.getenv("POSTGRES_USER", "zoha"),
    "password": os.getenv("POSTGRES_PASSWORD", "password"),
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)
