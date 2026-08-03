-- 1. CATALOG & SCHEMA SETUP
CREATE CATALOG IF NOT EXISTS mcp_lakehouse;
USE CATALOG mcp_lakehouse;

CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver_staging;
CREATE SCHEMA IF NOT EXISTS silver_clean;
CREATE SCHEMA IF NOT EXISTS gold;

-- 2. VERIFICATION & INSPECTION
SHOW SCHEMAS IN mcp_lakehouse;

SHOW TABLES IN mcp_lakehouse.silver_staging;
SHOW TABLES IN mcp_lakehouse.silver_clean;
SHOW TABLES IN mcp_lakehouse.gold;