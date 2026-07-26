# src/server.py
import os
from fastmcp import FastMCP
from src.database import extract_table_to_csv
from src.storage import upload_file_to_s3

# for storing the normalized silver files to s3 bucket
from src.transformers import transform_to_complete_silver_layer

mcp = FastMCP("Lakehouse Ingestion Orchestrator")

@mcp.tool()
def ingest_postgres_table_to_s3(schema_name: str = "store", table_name: str = "customer_transactions") -> str:
    """Extracts raw SQL records from PostgreSQL and uploads CSV directly to AWS S3 landing."""
    temp_csv = f"sample_data/temp_{table_name}.csv"
    s3_key = f"landing/sql/{table_name}.csv"
    
    try:
        row_count = extract_table_to_csv(schema_name, table_name, temp_csv)
        s3_path = upload_file_to_s3(temp_csv, s3_key)
        
        if os.path.exists(temp_csv):
            os.remove(temp_csv)

        return f"Successfully ingested {row_count} rows from PostgreSQL to {s3_path}"
    except Exception as e:
        return f"Failed PostgreSQL ingestion: {str(e)}"


@mcp.tool()
def ingest_file_to_s3(file_path: str, source_category: str) -> str:
    """Uploads local raw datasets (CSV, Excel, JSON) to AWS S3 staging folders."""
    file_name = os.path.basename(file_path)
    s3_key = f"landing/{source_category}/{file_name}"
    
    try:
        s3_path = upload_file_to_s3(file_path, s3_key)
        return f"Successfully staged '{file_name}' to {s3_path}"
    except Exception as e:
        return f"Failed file upload: {str(e)}"

@mcp.tool()
def batch_ingest_all_sources() -> str:
    """Executes end-to-end ingestion pipeline for PostgreSQL, CSV, Excel, and JSON data sources."""
    results = [
        f"SQL Ingestion: {ingest_postgres_table_to_s3('store', 'customer_transactions')}",
        f"CSV Ingestion: {ingest_file_to_s3('sample_data/source_regional_sales.csv', 'csv')}",
        f"Excel Ingestion: {ingest_file_to_s3('sample_data/raw_regional_sales.xlsx', 'excel')}",
        f"JSON Ingestion: {ingest_file_to_s3('sample_data/source_api_orders.json', 'json')}"
    ]
    return "\n".join(results)




# Step 2-> now storing our parquet ready as silver layer in our s3

@mcp.tool()
def build_complete_silver_layer() -> str:
    """
    Extracts raw datasets from S3 landing, normalizes schemas into a Common Data Model,
    and writes 3 Silver Parquet tables (Fact Transactions, Dim Customers, Dim Products) to S3.
    """
    try:
        return transform_to_complete_silver_layer()
    except Exception as e:
        return f"❌ SILVER TRANSFORMATION FAILED: {str(e)}"



# now another tool for silver layer data and 

if __name__ == "__main__":
    mcp.run()