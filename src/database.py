# src/database.py
import os
import psycopg2
import pandas as pd
from src import config

def extract_table_to_csv(schema_name: str, table_name: str, output_csv_path: str) -> int:
    conn = psycopg2.connect(
        host=config.POSTGRES_HOST,
        port=config.POSTGRES_PORT,
        dbname=config.POSTGRES_DB,
        user=config.POSTGRES_USER,
        password=config.POSTGRES_PASSWORD
    )
    
    query = f"SELECT * FROM {schema_name}.{table_name};"
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    os.makedirs(os.path.dirname(output_csv_path), exist_ok=True)
    df.to_csv(output_csv_path, index=False)
    
    return len(df)