from data_gen.data_gen import generate_data
from airflow import DAG
from airflow.operators.python import PythonOperator
from data_load.connections import create_sqlserver_engine
from data_load.config import SQLSERVER_CONN
# from airflow.datasets import Dataset
import pendulum

print(SQLSERVER_CONN)

engine = create_sqlserver_engine(SQLSERVER_CONN)
# Dataset báo hiệu ingest DONE
# INGEST_DONE = Dataset("dataset://oms/ingest_done")

with DAG(
    dag_id="data_generator_dag",
    description="Generate fake data & import to db",
    start_date=pendulum.datetime(2025, 2, 1, tz="UTC"),  # 👈 CỐ ĐỊNH
    schedule=None,      # 👈 chỉ chạy khi trigger
    catchup=False,
    max_active_runs=1,
    tags=["generate", "fake"],
) as dag:
    
    data_generator_task = PythonOperator(
        task_id="generate_data",
        python_callable=generate_data,
        op_kwargs={"engine": engine}

        # outlets=[INGEST_DONE],   # 👈 PUBLISH dataset khi SUCCESS
    )
