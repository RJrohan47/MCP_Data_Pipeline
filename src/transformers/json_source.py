# src/transformers/json_source.py
import json
import pandas as pd
from src.parquet_utils import read_s3_file
from src.transformers.base import parse_person_name

def process_api_orders() -> tuple[list, list, list]:
    sales, customers, products = [], [], []
    try:
        buf = read_s3_file("landing/json/source_api_orders.json")
        data = json.loads(buf.getvalue().decode('utf-8'))
        if isinstance(data, dict) and "orders" in data:
            data = data["orders"]

        df = pd.json_normalize(data)
        df.columns = [c.lower().strip().replace('.', '_') for c in df.columns]

        for _, row in df.iterrows():
            # Matches 'order_ref' from source_api_orders.json
            tx_id = str(row.get("order_ref", row.get("order_id", row.get("id", "")))).strip()
            cust_id = str(row.get("customer_id", "CUST_API_UNKNOWN")).strip()

            fname, lname, fullname = parse_person_name(
                row.get("customer_first_name"),
                row.get("customer_last_name")
            )

            raw_category = str(row.get("item_category_name", "E-Commerce")).strip().title()
            prod_id = f"PROD_{raw_category.upper().replace(' ', '_')}"

            # Convert unix timestamp or string date
            tx_date = pd.to_datetime(row.get("unix_timestamp"), unit='s') if "unix_timestamp" in row and pd.notna(row["unix_timestamp"]) else pd.to_datetime(row.get("created_at"))

            sales.append({
                "transaction_id": tx_id,
                "customer_id": cust_id,
                "product_id": prod_id,
                "transaction_date": tx_date,
                "amount": float(row.get("item_total_price_usd", row.get("total_amount", 0.0))),
                "quantity": int(row.get("item_quantity", 1)),
                "sales_region": str(row.get("customer_location_country", row.get("customer_location_city", "Online"))).strip(),
                "data_source": "api_json_orders"
            })
            customers.append({
                "customer_id": cust_id,
                "first_name": fname,
                "last_name": lname,
                "full_name": fullname,
                "email": str(row.get("customer_contact_email", "")).lower().strip(),
                "customer_region": str(row.get("customer_location_country", "Online")).strip(),
                "data_source": "api_json_orders"
            })
            products.append({
                "product_id": prod_id,
                "product_name": f"{raw_category} Item",
                "category": raw_category,
                "data_source": "api_json_orders"
            })
    except Exception as e:
        print(f"Warning: Issue processing API JSON landing file: {e}")

    return sales, customers, products