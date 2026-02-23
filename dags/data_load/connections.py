
import sqlalchemy
import pandas as pd

def create_sqlserver_engine(conn_str: str = None):
    return sqlalchemy.create_engine(conn_str)
    
    
def create_snowflake_engine(cfg: dict):
    url = (
        f"snowflake://{cfg['user']}:{cfg['password']}@{cfg['account']}/"
        f"{cfg['database']}/{cfg['schema']}"
        f"?warehouse={cfg['warehouse']}&role={cfg['role']}"
    )
    return sqlalchemy.create_engine(url)