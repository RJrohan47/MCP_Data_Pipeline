USE CATALOG mcp_lakehouse;
USE SCHEMA silver_clean;

CREATE TABLE IF NOT EXISTS mcp_lakehouse.silver_clean.fact_sales_transactions (
  transaction_key BIGINT,
  transaction_id STRING COLLATE UTF8_BINARY,
  customer_id STRING COLLATE UTF8_BINARY,
  product_type STRING COLLATE UTF8_BINARY,
  transaction_date TIMESTAMP_NTZ,
  Year INT,
  Month STRING COLLATE UTF8_BINARY,
  quantity BIGINT,
  amount_in_USD DOUBLE,
  sales_region STRING COLLATE UTF8_BINARY
)
USING delta
DEFAULT COLLATION UTF8_BINARY
TBLPROPERTIES (
  'delta.enableDeletionVectors' = 'true',
  'delta.feature.appendOnly' = 'supported',
  'delta.feature.deletionVectors' = 'supported',
  'delta.feature.invariants' = 'supported',
  'delta.feature.timestampNtz' = 'supported',
  'delta.minReaderVersion' = '3',
  'delta.minWriterVersion' = '7',
  'delta.parquet.compression.codec' = 'zstd',
  'delta.parquet.format.version' = '2.12.0',
  'delta.parquet.format.version.afe.internal' = '2.12.0'
);