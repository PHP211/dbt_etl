import os
import pendulum
# from airflow.datasets import Dataset

from cosmos import DbtDag, ProjectConfig, ProfileConfig, ExecutionConfig
from cosmos.profiles import SnowflakeUserPasswordProfileMapping

# INGEST_DONE = Dataset("dataset://oms/ingest_done")

profile_config = ProfileConfig(
    profile_name="default",
    target_name="dev",
    profile_mapping=SnowflakeUserPasswordProfileMapping(
        conn_id="snowflake_conn",
        profile_args={
            "database": "WWI_DB",
            "schema": "RAW",
        },
    ),
)

dbt_snowflake_dag = DbtDag(
    dag_id="dbt_dag",
    start_date=pendulum.datetime(2025, 2, 1, tz="UTC"),  
    schedule=None,  
    catchup=False,
    project_config=ProjectConfig(
        "/usr/local/airflow/dbt/wwi_analytics"
    ),
    profile_config=profile_config,
    execution_config=ExecutionConfig(
        dbt_executable_path=f"{os.environ['AIRFLOW_HOME']}/dbt_venv/bin/dbt",
    ),
    operator_args={"install_deps": True},
)
