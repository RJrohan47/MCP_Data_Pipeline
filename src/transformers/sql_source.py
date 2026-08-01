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
            tx_id = str(row.get("txn_id", "")).strip()
            cust_id = str(row.get("cust_code", "CUST_SQL_UNKNOWN")).strip()
            raw_category = str(row.get("category", "General")).strip().title()
            prod_id = f"PROD_{raw_category.upper().replace(' ', '_')}"

            fname, lname, fullname = parse_person_name(
                row.get("customer_firstname"),
                row.get("customer_lastname")
            )

            sales.append({
                "transaction_id": tx_id,
                "customer_id": cust_id,
                "product_id": prod_id,
                "transaction_date": pd.to_datetime(row.get("txn_date"), dayfirst=True),
                "amount": float(row.get("total_val_inr", 0.0)),
                "quantity": int(row.get("qty", 1)),
                "sales_region": str(row.get("customer_country", row.get("customer_city", "Global"))).strip(),
                "data_source": "postgresql_legacy"
            })
            customers.append({
                "customer_id": cust_id,
                "first_name": fname,
                "last_name": lname,
                "full_name": fullname,
                "email": str(row.get("email_addr", "")).lower().strip(),
                "customer_region": str(row.get("customer_country", row.get("customer_city", "Global"))).strip(),
                "data_source": "postgresql_legacy"
            })
            products.append({
                "product_id": prod_id,
                "product_name": f"{raw_category} Item",
                "category": raw_category,
                "data_source": "postgresql_legacy"
            })
    except Exception as e:
        print(f"Warning: Issue processing PostgreSQL landing file: {e}")

    return sales, customers, products
