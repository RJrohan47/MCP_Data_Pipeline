# src/parquet_utils.py
import io
import pandas as pd
from src.storage import get_s3_client
from src import config

def read_s3_file(s3_key: str) -> io.BytesIO:
    """Fetches a raw landing file from S3 as an in-memory byte buffer."""
    s3_client = get_s3_client()
    response = s3_client.get_object(Bucket=config.S3_BUCKET_NAME, Key=s3_key)
    return io.BytesIO(response['Body'].read())

def save_dataframe_to_s3_parquet(df: pd.DataFrame, silver_s3_key: str) -> str:
    """Converts a DataFrame to Snappy-compressed Parquet and uploads directly to S3 Silver."""
    s3_client = get_s3_client()
    
    parquet_buffer = io.BytesIO()
    df.to_parquet(parquet_buffer, index=False, engine='pyarrow', compression='snappy')
    parquet_buffer.seek(0)
    
    s3_client.put_object(
        Bucket=config.S3_BUCKET_NAME,
        Key=silver_s3_key,
        Body=parquet_buffer.getvalue()
    )
    
    return f"s3://{config.S3_BUCKET_NAME}/{silver_s3_key}"