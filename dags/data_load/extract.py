from sqlalchemy import MetaData, Table, select, text
import pandas as pd

def rename_column(df: pd.DataFrame):
    df.columns = df.columns.str.lower()
    return df

def extract_table( 
    engine, 
    schema: str, 
    table_name: str, 
    keep_columns: set | None = None, 
    incremental: dict | None = None, 
    target_engine=None, 
    target_table: str | None = None, 
    target_schema: str = "RAW" 
) -> pd.DataFrame: 
    
    metadata = MetaData() 
    
    table = Table( 
                  table_name, 
                  metadata, 
                  schema=schema, 
                  autoload_with=engine )
     
    keep_cols_lower = {c.lower() for c in keep_columns} if keep_columns else None

    cols = [
        c for c in table.c
        if not keep_cols_lower or c.name.lower() in keep_cols_lower
    ]    
    stmt = select(*cols) 
    
    
    if incremental and target_engine: 
        
        strategy = incremental["strategy"]
        col = incremental["column"]
        
        max_query = f""" 
                        SELECT MAX({col.lower()}) AS max_value FROM {target_schema}.{target_table} 
            """ 
        print(f"   🔍 Executing max query on target: {max_query.strip()}")
        try: 
            max_value = pd.read_sql(text(max_query), target_engine).iloc[0, 0] 
            print(f"   🔍 Max {col} in target: {max_value}")
        except Exception: 
            max_value = None 
            print("   ⚠️ Could not fetch max value from target")
            
        if max_value is not None: 
            if strategy == "timestamp": 
                stmt = stmt.where(table.c[col] > max_value) 
            elif strategy == "append_id": 
                stmt = stmt.where(table.c[col] > int(max_value)) 
                
    df = pd.read_sql(stmt, engine)
    df = rename_column(df)
    
    return df