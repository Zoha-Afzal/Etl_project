from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
import sys
import os

sys.path.insert(0, "/opt/airflow/etl_project")
os.chdir("/opt/airflow/etl_project")

default_args = {
    "owner": "airflow",
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}


def build_dim_date(**context):
    from load.dimension_loader import create_dim_date
    from load.db_connection import get_connection
    conn = get_connection()
    count = create_dim_date(conn)
    conn.close()
    print(f"[Production] dim_date built - {count} records")
    return count


def build_dim_customer(**context):
    from load.dimension_loader import create_dim_customer
    from load.db_connection import get_connection
    conn = get_connection()
    count = create_dim_customer(conn)
    conn.close()
    print(f"[Production] dim_customer built - {count} records")
    return count


def build_dim_product(**context):
    from load.dimension_loader import create_dim_product
    from load.db_connection import get_connection
    conn = get_connection()
    count = create_dim_product(conn)
    conn.close()
    print(f"[Production] dim_product built - {count} records")
    return count


def build_fact_orders(**context):
    from load.dimension_loader import create_fact_orders
    from load.db_connection import get_connection
    conn = get_connection()
    count = create_fact_orders(conn)
    conn.close()
    print(f"[Production] fact_orders built - {count} records")
    return count


with DAG(
    dag_id="3_production_modeling",
    default_args=default_args,
    description="Star schema data warehouse: dim_customer, dim_product, dim_date, fact_orders",
    schedule=None,
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["production", "modeling", "star-schema"],
) as dag:

    build_dim_date_task = PythonOperator(
        task_id="build_dim_date",
        python_callable=build_dim_date,
    )

    build_dim_customer_task = PythonOperator(
        task_id="build_dim_customer",
        python_callable=build_dim_customer,
    )

    build_dim_product_task = PythonOperator(
        task_id="build_dim_product",
        python_callable=build_dim_product,
    )

    build_fact_orders_task = PythonOperator(
        task_id="build_fact_orders",
        python_callable=build_fact_orders,
    )

    build_dim_date_task >> build_dim_customer_task >> build_dim_product_task >> build_fact_orders_task
