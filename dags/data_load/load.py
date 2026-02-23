import pandas as pd

def load_to_snowflake(
    df: pd.DataFrame,
    engine,
    table_name: str,
    schema: str = "RAW",
    if_exists: str = "replace"
):
    df.to_sql(
        name=table_name,
        con=engine,
        schema=schema,
        if_exists=if_exists,
        index=False,
        method="multi",
        chunksize=5000
    )
