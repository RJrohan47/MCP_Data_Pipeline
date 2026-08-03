USE CATALOG mcp_lakehouse;
USE SCHEMA gold;

CREATE TABLE IF NOT EXISTS mcp_lakehouse.gold.regional_sales (
  sales_region STRING COLLATE UTF8_BINARY,
  Total_Customers BIGINT,
  Total_Transactions BIGINT,
  Total_Sales DOUBLE,
  Total_Quantity BIGINT
)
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
  'delta.parquet.format.version.afe.internal' = '2.12.0'
);