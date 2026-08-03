USE CATALOG mcp_lakehouse;
USE SCHEMA silver_staging;

CREATE TABLE IF NOT EXISTS mcp_lakehouse.silver_staging.dim_customers (
  customer_id STRING COLLATE UTF8_BINARY,
  first_name STRING COLLATE UTF8_BINARY,
  last_name STRING COLLATE UTF8_BINARY,
  full_name STRING COLLATE UTF8_BINARY,
  email STRING COLLATE UTF8_BINARY,
  customer_region STRING COLLATE UTF8_BINARY,
  data_source STRING COLLATE UTF8_BINARY)
USING parquet
DEFAULT COLLATION UTF8_BINARY
LOCATION 's3://mcp-data-pipeline-landing-rohan/silver/dim_customers'