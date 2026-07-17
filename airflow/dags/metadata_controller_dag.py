from datetime import datetime
from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from airflow.providers.standard.operators.trigger_dagrun import TriggerDagRunOperator
from airflow.utils.types import DagRunType
from airflow.utils.trigger_rule import TriggerRule
import psycopg2
import os


def get_etl_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "etl-postgres"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.getenv("POSTGRES_DB", "etl_project"),
        user=os.getenv("POSTGRES_USER", "zoha"),
        password=os.getenv("POSTGRES_PASSWORD", "password"),
    )


def insert_running_metadata(**context):
    dag_run = context["dag_run"]
    start_time = datetime.now()

    if dag_run.run_type == DagRunType.SCHEDULED:
        trigger_type = "Scheduled"
    elif dag_run.run_type == DagRunType.MANUAL:
        trigger_type = "Manual"
    else:
        trigger_type = str(dag_run.run_type.value)

    conn = get_etl_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO pipeline_metadata
        (pipeline_name, airflow_dag_run_id, execution_date, start_time, trigger_type, status, retry_count)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING run_id""",
        (
            "2_etl_pipeline",
            dag_run.run_id,
            dag_run.logical_date or start_time,
            start_time,
            trigger_type,
            "Running",
            dag_run.conf.get("retry_count", 0) if dag_run.conf else 0,
        ),
    )
    run_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()

    context["ti"].xcom_push(key="metadata_run_id", value=run_id)
    context["ti"].xcom_push(key="start_time", value=start_time.isoformat())
    context["ti"].xcom_push(key="trigger_type", value=trigger_type)

    print(f"[Metadata] Run {run_id} created - Status: Running - Trigger: {trigger_type}")
    return run_id


def update_success_metadata(**context):
    ti = context["ti"]
    run_id = ti.xcom_pull(task_ids="insert_running_metadata", key="metadata_run_id")
    trigger_type = ti.xcom_pull(task_ids="insert_running_metadata", key="trigger_type")
    start_time_str = ti.xcom_pull(task_ids="insert_running_metadata", key="start_time")
    start_time = datetime.fromisoformat(start_time_str)
    end_time = datetime.now()
    duration = int((end_time - start_time).total_seconds())

    conn = get_etl_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM products")
    products_loaded = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM users")
    users_loaded = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM orders")
    orders_loaded = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM order_items")
    order_items_loaded = cur.fetchone()[0]

    total = users_loaded + products_loaded + orders_loaded + order_items_loaded

    cur.execute(
        """UPDATE pipeline_metadata
        SET end_time = %s,
            duration_seconds = %s,
            status = %s,
            csv_rows_extracted = %s,
            mongodb_rows_extracted = %s,
            api_rows_extracted = %s,
            users_loaded = %s,
            products_loaded = %s,
            orders_loaded = %s,
            order_items_loaded = %s,
            total_rows_processed = %s
        WHERE run_id = %s""",
        (end_time, duration, "Success",
         products_loaded, users_loaded, orders_loaded,
         users_loaded, products_loaded, orders_loaded, order_items_loaded,
         total, run_id),
    )
    conn.commit()
    cur.close()
    conn.close()

    print(f"[Metadata] Run {run_id} completed - Status: Success - Trigger: {trigger_type}")
    print(f"  CSV Extracted: {products_loaded} | MongoDB Extracted: {users_loaded} | API Extracted: {orders_loaded}")
    print(f"  Loaded - Users: {users_loaded} | Products: {products_loaded} | Orders: {orders_loaded} | Order Items: {order_items_loaded}")
    print(f"  Total Rows: {total} | Duration: {duration}s")

    summary = {
        "run_id": run_id,
        "pipeline": "2_etl_pipeline",
        "status": "Success",
        "trigger": trigger_type,
        "start_time": start_time_str,
        "end_time": end_time.isoformat(),
        "duration_seconds": duration,
        "csv_extracted": products_loaded,
        "mongodb_extracted": users_loaded,
        "api_extracted": orders_loaded,
        "users_loaded": users_loaded,
        "products_loaded": products_loaded,
        "orders_loaded": orders_loaded,
        "order_items_loaded": order_items_loaded,
        "total_rows": total,
    }
    context["ti"].xcom_push(key="pipeline_summary", value=summary)
    return run_id


def update_failed_metadata(**context):
    ti = context["ti"]
    run_id = ti.xcom_pull(task_ids="insert_running_metadata", key="metadata_run_id")
    start_time_str = ti.xcom_pull(task_ids="insert_running_metadata", key="start_time")
    start_time = datetime.fromisoformat(start_time_str)
    end_time = datetime.now()
    duration = int((end_time - start_time).total_seconds())
    error_msg = str(context.get("exception", "Unknown error"))[:500]

    conn = get_etl_connection()
    cur = conn.cursor()
    cur.execute(
        """UPDATE pipeline_metadata
        SET end_time = %s,
            duration_seconds = %s,
            status = %s,
            error_message = %s
        WHERE run_id = %s""",
        (end_time, duration, "Failed", error_msg, run_id),
    )
    conn.commit()
    cur.close()
    conn.close()

    print(f"[Metadata] Run {run_id} completed - Status: Failed - Duration: {duration}s")
    print(f"  Error: {error_msg[:200]}")
    return run_id


with DAG(
    dag_id="1_metadata_controller",
    default_args={
        "owner": "airflow",
        "retries": 0,
    },
    description="Pipeline controller - manages ETL execution and tracks all operational metadata",
    schedule="@daily",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["metadata", "controller"],
) as dag:

    insert_running_task = PythonOperator(
        task_id="insert_running_metadata",
        python_callable=insert_running_metadata,
    )

    trigger_etl_task = TriggerDagRunOperator(
        task_id="trigger_etl_pipeline",
        trigger_dag_id="2_etl_pipeline",
        wait_for_completion=True,
        poke_interval=10,
        allowed_states=["success"],
        failed_states=["failed"],
    )

    trigger_production_task = TriggerDagRunOperator(
        task_id="trigger_production_modeling",
        trigger_dag_id="3_production_modeling",
        wait_for_completion=True,
        poke_interval=10,
        allowed_states=["success"],
        failed_states=["failed"],
    )

    update_success_task = PythonOperator(
        task_id="update_success_metadata",
        python_callable=update_success_metadata,
        trigger_rule=TriggerRule.ALL_SUCCESS,
    )

    update_failed_task = PythonOperator(
        task_id="update_failed_metadata",
        python_callable=update_failed_metadata,
        trigger_rule=TriggerRule.ONE_FAILED,
    )

    insert_running_task >> trigger_etl_task >> trigger_production_task >> update_success_task
    trigger_etl_task >> update_failed_task
    trigger_production_task >> update_failed_task
