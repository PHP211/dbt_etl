from data_load.load import load_to_snowflake
from data_load.config import SQLSERVER_CONN, SNOWFLAKE_CONFIG, WWI_TABLE_CONFIG
from data_load.connections import create_sqlserver_engine, create_snowflake_engine
from data_load.extract import extract_table

# def run_table_etl(
#     sql_engine,
#     snowflake_engine,
#     table_cfg: dict
# ):
#     df = extract_table(
#         engine=sql_engine,
#         schema=table_cfg["source_schema"],
#         table_name=table_cfg["source_table"],
#         keep_columns=table_cfg.get("columns")
#     )

#     load_to_snowflake(
#         df=df,
#         engine=snowflake_engine,
#         table_name=table_cfg["target_table"],
#     )


def run_table_etl(
    sql_engine,
    snowflake_engine,
    table_cfg: dict
):
    df = extract_table(
        engine=sql_engine,
        schema=table_cfg["source_schema"],
        table_name=table_cfg["source_table"],
        keep_columns=table_cfg.get("columns"),
        incremental=table_cfg.get("incremental"),
        target_engine=snowflake_engine,
        target_table=table_cfg["target_table"]
    )
    
    print(df)

    if df.empty:
        print("⚠️ No new data")
        return

    load_to_snowflake(
        df=df,
        engine=snowflake_engine,
        table_name=table_cfg["target_table"],
        if_exists="append" 
    )


def run():
    sql_engine = create_sqlserver_engine(SQLSERVER_CONN)
    snowflake_engine = create_snowflake_engine(SNOWFLAKE_CONFIG)
    
    # generate_data(sql_engine)

    for table_name, cfg in WWI_TABLE_CONFIG.items():
        print(f"🚀 Loading {table_name}")
        run_table_etl(sql_engine, snowflake_engine, cfg)
        print(f"✅ Loaded {table_name}")


# if __name__ == "__main__":
#     run()