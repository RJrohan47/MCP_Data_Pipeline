import os
import psycopg2
import boto3
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

def test_postgres():
    print("--------------------------------------------------")
    print("Testing PostgreSQL Connection (Port 5433)...")
    try:
        conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=os.getenv("POSTGRES_PORT", "5433"),
            dbname=os.getenv("POSTGRES_DB", "etl_pipeline"),
            user=os.getenv("POSTGRES_USER", "postgres"),
            password=os.getenv("POSTGRES_PASSWORD")
        )
        cursor = conn.cursor()
        
        # Test query to check if table exists and count records
        cursor.execute("SELECT COUNT(*) FROM store.customer_transactions;")
        count = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        print(f"✅ SUCCESS: Connected to PostgreSQL ('{os.getenv('POSTGRES_DB')}').")
        print(f"   Found {count} records in 'store.customers_transactions'.")
    except Exception as e:
        print(f"❌ ERROR: Failed to connect to PostgreSQL: {e}")

def test_aws_s3():
    print("--------------------------------------------------")
    print("Testing AWS S3 Connection...")
    try:
        s3 = boto3.client(
            's3',
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
            region_name=os.getenv("AWS_REGION", "eu-north-1")
        )
        bucket_name = os.getenv("S3_BUCKET_NAME")
        
        # Test listing objects in your bucket
        s3.list_objects_v2(Bucket=bucket_name)
        print(f"✅ SUCCESS: Connected to AWS S3 Bucket ('{bucket_name}').")
    except Exception as e:
        print(f"❌ ERROR: Failed to connect to AWS S3: {e}")
    print("--------------------------------------------------")

if __name__ == "__main__":
    test_postgres()
    test_aws_s3()