# src/transformers/__init__.py
import pandas as pd
from src.parquet_utils import save_dataframe_to_s3_parquet
from src.transformers.sql_source import process_sql_transactions
from src.transformers.spreadsheet_source import process_spreadsheet_sales
from src.transformers.json_source import process_api_orders

def transform_to_complete_silver_layer() -> str:
    """Orchestrates multi-source extraction, deduplication, and Parquet creation."""
    s1, c1, p1 = process_sql_transactions()
    s2, c2, p2 = process_spreadsheet_sales()
    s3, c3, p3 = process_api_orders()

    # Combine
    df_sales = pd.DataFrame(s1 + s2 + s3).drop_duplicates(subset=["transaction_id", "data_source"])
    df_customers = pd.DataFrame(c1 + c2 + c3).drop_duplicates(subset=["customer_id"])
    df_products = pd.DataFrame(p1 + p2 + p3).drop_duplicates(subset=["product_id"])

    # Upload to S3
    path_sales = save_dataframe_to_s3_parquet(df_sales, "silver/fact_sales_transactions/data.parquet")
    path_cust = save_dataframe_to_s3_parquet(df_customers, "silver/dim_customers/data.parquet")
    path_prod = save_dataframe_to_s3_parquet(df_products, "silver/dim_products/data.parquet")

    return (
        f"✅ COMPLETE SILVER LAYER CREATED IN S3:\n"
        f"1. Fact Transactions: {len(df_sales)} rows -> {path_sales}\n"
        f"2. Dim Customers:    {len(df_customers)} rows -> {path_cust}\n"
        f"3. Dim Products:     {len(df_products)} rows -> {path_prod}"
    )