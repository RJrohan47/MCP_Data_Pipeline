USE CATALOG mcp_lakehouse;
USE SCHEMA gold;

CREATE TABLE IF NOT EXISTS mcp_lakehouse.gold.customer_segmentation (
  customer_id STRING COLLATE UTF8_BINARY,
  full_name STRING COLLATE UTF8_BINARY,
  email STRING COLLATE UTF8_BINARY,
  days_since_last_purchase INT,
  first_purchase_date TIMESTAMP_NTZ,
  last_purchase_date TIMESTAMP_NTZ,
  purchase_frequency BIGINT,
  total_monetary_value DOUBLE,
  total_quantity_value BIGINT,
  customer_status STRING COLLATE UTF8_BINARY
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