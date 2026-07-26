# src/transformers/spreadsheet_source.py
import pandas as pd
from src.parquet_utils import read_s3_file
from src.transformers.base import parse_person_name

def get_val(row, keys: list, default=""):
    """Helper to safely extract a scalar value from a Pandas Series row."""
    for k in keys:
        if k in row.index:
            v = row[k]
            if isinstance(v, pd.Series):
                v = v.iloc[0]
            if pd.notna(v) and str(v).strip() != "":
                return v
    return default

def process_spreadsheet_sales() -> tuple[list, list, list]:
    sales, customers, products = [], [], []
    try:
        csv_buf = read_s3_file("landing/csv/source_regional_sales.csv")
        excel_buf = read_s3_file("landing/excel/raw_regional_sales.xlsx")
        
        df_csv = pd.read_csv(csv_buf)
        df_excel = pd.read_excel(excel_buf)
        
        df = pd.concat([df_csv, df_excel], ignore_index=True)
        # Clean header names (strip trailing spaces, lowercase, replace spaces with underscore)
        df.columns = [c.lower().strip().replace(' ', '_') for c in df.columns]
        df = df.loc[:, ~df.columns.duplicated()]

        for _, row in df.iterrows():
            # Matches 'order_number' (CSV) and 'order_no' (Excel)
            tx_id = str(get_val(row, ["order_number", "order_no", "order_id", "sale_id", "id"], "")).strip()
            cust_id = str(get_val(row, ["client_id", "customer_id"], "CUST_SALES_UNKNOWN")).strip()
            
            raw_fname = get_val(row, ["first_name", "fname"], "")
            raw_lname = get_val(row, ["last_name", "lname"], "")
            raw_cname = get_val(row, ["client_name", "customer_name", "name"], "")

            fname, lname, fullname = parse_person_name(raw_fname, raw_lname, raw_cname)

            # Category & Product ID mapping
            raw_category = str(get_val(row, ["product_category", "product_type", "category"], "General")).strip().title()
            prod_id = f"PROD_{raw_category.upper().replace(' ', '_')}"

            sales.append({
                "transaction_id": tx_id,
                "customer_id": cust_id,
                "product_id": prod_id,
                "transaction_date": pd.to_datetime(get_val(row, ["sale_date", "date", "order_date"])),
                "amount": float(get_val(row, ["total_usd", "amount_usd", "sale_amount", "sales", "amount", "total"], 0.0)),
                "quantity": int(get_val(row, ["item_count", "quantity", "units"], 1)),
                "sales_region": str(get_val(row, ["country_code", "city", "region"], "Unknown")).strip(),
                "data_source": "regional_sales_csv_excel"
            })
            customers.append({
                "customer_id": cust_id,
                "first_name": fname,
                "last_name": lname,
                "full_name": fullname,
                "email": str(get_val(row, ["email", "user_email", "customer_email"], "")).lower().strip(),
                "customer_region": str(get_val(row, ["country_code", "city", "region"], "Unknown")).strip(),
                "data_source": "regional_sales_csv_excel"
            })
            products.append({
                "product_id": prod_id,
                "product_name": f"{raw_category} Item",
                "category": raw_category,
                "data_source": "regional_sales_csv_excel"
            })
    except Exception as e:
        print(f"Warning: Issue processing Sales CSV/Excel landing files: {e}")

    return sales, customers, products