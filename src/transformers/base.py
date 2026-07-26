# src/transformers/base.py
import pandas as pd

def parse_person_name(first="", last="", full="") -> tuple[str, str, str]:
    """Cleans and standardizes first_name, last_name, and full_name safely."""
    first_str = "" if pd.isna(first) else str(first).strip().title()
    last_str = "" if pd.isna(last) else str(last).strip().title()
    full_str = "" if pd.isna(full) else str(full).strip().title()

    if not first_str and full_str:
        parts = full_str.split(" ", 1)
        first_str = parts[0].title()
        last_str = parts[1].title() if len(parts) > 1 else "Customer"
    elif not first_str:
        first_str = "Unknown"
        if not last_str:
            last_str = "Customer"

    full_name = f"{first_str} {last_str}".strip()
    return first_str, last_str, full_name