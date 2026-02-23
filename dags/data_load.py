from data_load.run import run
from airflow import DAG
from airflow.operators.python import PythonOperator
from data_load.connections import create_snowflake_engine
from data_load.config import SNOWFLAKE_CONFIG
# from airflow.datasets import Dataset
import pendulum

print(SNOWFLAKE_CONFIG)

engine = create_snowflake_engine(SNOWFLAKE_CONFIG)

with DAG(
    dag_id="data_load_dag",
    description="Load data to snowflake db",
    start_date=pendulum.datetime(2025, 2, 1, tz="UTC"),  # 👈 CỐ ĐỊNH
    schedule=None,      # 👈 chỉ chạy khi trigger
    catchup=False,
    max_active_runs=1,
    tags=["load", "db"],
) as dag:
    
    data_generator_task = PythonOperator(
        task_id="load_data",
        python_callable=run,
        op_kwargs={"engine": engine}
        # outlets=[INGEST_DONE],   # 👈 PUBLISH dataset khi SUCCESS
    )
