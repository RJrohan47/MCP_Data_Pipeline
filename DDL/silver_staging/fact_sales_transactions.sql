USE CATALOG mcp_lakehouse;
USE SCHEMA silver_staging;

CREATE TABLE IF NOT EXISTS mcp_lakehouse.silver_staging.fact_sales_transactions (
  transaction_id STRING COLLATE UTF8_BINARY,
  customer_id STRING COLLATE UTF8_BINARY,
  product_id STRING COLLATE UTF8_BINARY,
  transaction_date TIMESTAMP_NTZ,
  amount DOUBLE,
  quantity BIGINT,
  sales_region STRING COLLATE UTF8_BINARY,
  data_source STRING COLLATE UTF8_BINARY)
USING parquet
DEFAULT COLLATION UTF8_BINARY
LOCATION 's3://mcp-data-pipeline-landing-rohan/silver/fact_sales_transactions'