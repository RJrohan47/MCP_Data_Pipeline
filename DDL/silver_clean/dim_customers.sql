USE CATALOG mcp_lakehouse;
USE SCHEMA silver_clean;

CREATE TABLE IF NOT EXISTS mcp_lakehouse.silver_clean.dim_customers (
  customer_key BIGINT,
  customer_id STRING COLLATE UTF8_BINARY,
  full_name STRING COLLATE UTF8_BINARY,
  email STRING COLLATE UTF8_BINARY)
USING delta
DEFAULT COLLATION UTF8_BINARY
TBLPROPERTIES (
  'delta.enableDeletionVectors' = 'true',
  'delta.feature.appendOnly' = 'supported',
  'delta.feature.deletionVectors' = 'supported',
  'delta.feature.invariants' = 'supported',
  'delta.minReaderVersion' = '3',
  'delta.minWriterVersion' = '7',
  'delta.parquet.compression.codec' = 'zstd',
  'delta.parquet.format.version' = '2.12.0',
  'delta.parquet.format.version.afe.internal' = '2.12.0')