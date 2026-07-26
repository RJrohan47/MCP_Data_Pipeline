# src/transformers/sql_source.py
import pandas as pd
from src.parquet_utils import read_s3_file
from src.transformers.base import parse_person_name

def process_sql_transactions() -> tuple[list, list, list]:
    sales, customers, products = [], [], []
    try:
        buf = read_s3_file("landing/sql/customer_transactions.csv")
        df = pd.read_csv(buf)
        df.columns = [c.lower().strip() for c in df.columns]

        for _, row in df.iterrows():
            tx_id = str(row.get("transaction_id", row.get("id", "")))
            cust_id = str(row.get("customer_id", "CUST_SQL_UNKNOWN"))
            prod_id = str(row.get("product_id", "PROD_GENERIC"))

            fname, lname, fullname = parse_person_name(
                row.get("first_name", row.get("fname")),
                row.get("last_name", row.get("lname"))
            )

            sales.append({
                "transaction_id": tx_id,
                "customer_id": cust_id,
                "product_id": prod_id,
                "transaction_date": pd.to_datetime(row.get("transaction_date", row.get("date"))),
                "amount": float(row.get("amount", row.get("total", 0.0))),
                "quantity": int(row.get("quantity", 1)),
                "sales_region": str(row.get("region", row.get("store_region", "Global"))).strip(),
                "data_source": "postgresql_legacy"
            })
            customers.append({
                "customer_id": cust_id,
                "first_name": fname,
                "last_name": lname,
                "full_name": fullname,
                "email": str(row.get("email", "")).lower().strip(),
                "customer_region": str(row.get("region", "Global")).strip(),
                "data_source": "postgresql_legacy"
            })
            products.append({
                "product_id": prod_id,
                "product_name": str(row.get("product_name", "Standard Item")).strip(),
                "category": str(row.get("category", "General")).strip(),
                "data_source": "postgresql_legacy"
            })
    except Exception as e:
        print(f"Warning: Issue processing PostgreSQL landing file: {e}")

    return sales, customers, products