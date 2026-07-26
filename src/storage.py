# src/storage.py
import os
import boto3
from src import config

def get_s3_client():
    return boto3.client(
        's3',
        aws_access_key_id=config.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY,
        region_name=config.AWS_REGION
    )

def upload_file_to_s3(local_path: str, s3_key: str) -> str:
    if not os.path.exists(local_path):
        raise FileNotFoundError(f"Local file '{local_path}' does not exist.")
        
    s3_client = get_s3_client()
    s3_client.upload_file(local_path, config.S3_BUCKET_NAME, s3_key)
    return f"s3://{config.S3_BUCKET_NAME}/{s3_key}"