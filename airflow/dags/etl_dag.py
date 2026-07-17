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


def extract_products():
    from extract.csv_extractor import extract
    data = extract()
    print(f"Extracted {len(data)} products")
    return data


def transform_products(**context):
    from transform.product_transform import transform_products
    raw = context["task_instance"].xcom_pull(task_ids="extract_products")
    transformed = transform_products(raw)
    print(f"Transformed {len(transformed)} products")
    return transformed


def load_products(**context):
    from load.product_loader import load_products
    data = context["task_instance"].xcom_pull(task_ids="transform_products")
    count = load_products(data)
    print(f"Loaded {count} products into PostgreSQL")
    return count


def extract_users():
    from extract.mongodb_extractor import extract
    data = extract()
    print(f"Extracted {len(data)} users")
    return data


def transform_users(**context):
    from transform.user_transform import transform_users
    raw = context["task_instance"].xcom_pull(task_ids="extract_users")
    transformed = transform_users(raw)
    print(f"Transformed {len(transformed)} users")
    return transformed


def load_users(**context):
    from load.user_loader import load_users
    data = context["task_instance"].xcom_pull(task_ids="transform_users")
    count = load_users(data)
    print(f"Loaded {count} users into PostgreSQL")
    return count


def extract_orders():
    from extract.api_extractor import extract
    response = extract()
    data = response.get("carts", response) if isinstance(response, dict) else response
    print(f"Extracted {len(data)} orders")
    return data


def transform_orders(**context):
    from transform.order_transform import transform_orders
    raw = context["task_instance"].xcom_pull(task_ids="extract_orders")
    transformed = transform_orders(raw)
    print(f"Transformed {len(transformed)} orders")
    return transformed


def load_orders(**context):
    from load.order_loader import load_orders
    data = context["task_instance"].xcom_pull(task_ids="transform_orders")
    count = load_orders(data)
    print(f"Loaded {count} orders into PostgreSQL")
    return count


with DAG(
    dag_id="2_etl_pipeline",
    default_args=default_args,
    description="Multi-source ETL: CSV + MongoDB + API -> PostgreSQL",
    schedule="@daily",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["etl", "multi-source"],
) as dag:

    # Products pipeline
    extract_products_task = PythonOperator(
        task_id="extract_products",
        python_callable=extract_products,
    )
    transform_products_task = PythonOperator(
        task_id="transform_products",
        python_callable=transform_products,
    )
    load_products_task = PythonOperator(
        task_id="load_products",
        python_callable=load_products,
    )

    # Users pipeline
    extract_users_task = PythonOperator(
        task_id="extract_users",
        python_callable=extract_users,
    )
    transform_users_task = PythonOperator(
        task_id="transform_users",
        python_callable=transform_users,
    )
    load_users_task = PythonOperator(
        task_id="load_users",
        python_callable=load_users,
    )

    # Orders pipeline
    extract_orders_task = PythonOperator(
        task_id="extract_orders",
        python_callable=extract_orders,
    )
    transform_orders_task = PythonOperator(
        task_id="transform_orders",
        python_callable=transform_orders,
    )
    load_orders_task = PythonOperator(
        task_id="load_orders",
        python_callable=load_orders,
    )

    # Pipeline dependencies
    extract_products_task >> transform_products_task >> load_products_task
    extract_users_task >> transform_users_task >> load_users_task
    extract_orders_task >> transform_orders_task >> load_orders_task
