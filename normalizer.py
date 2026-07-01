from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
import math
import re
from typing import Any

from schema import FIXED_SCHEMA


def _canonicalize_field_name(name: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower())
    return re.sub(r"_+", "_", normalized).strip("_")


COMMON_ALIASES = {
    "employee_id": "employee_id",
    "employee_name": "employee_name",
    "department": "department",
    "salary": "salary",
    "joining_date": "joining_date",
    "source_system": "source_system",
}

SOURCE_MAPPINGS: dict[str, dict[str, str]] = {
    "excel": {
        "employee_id": "employee_id",
        "employee_name": "employee_name",
        "department": "department",
        "salary": "salary",
        "joining_date": "joining_date",
    },
    "csv": {
        "emp_id": "employee_id",
        "name": "employee_name",
        "dept": "department",
        "monthly_salary": "salary",
        "join_date": "joining_date",
    },
    "sql": {
        "employee_code": "employee_id",
        "full_name": "employee_name",
        "business_unit": "department",
        "salary_amount": "salary",
        "date_of_joining": "joining_date",
    },
    "json": {
        "id": "employee_id",
        "employee": "employee_name",
        "team": "department",
        "compensation": "salary",
        "started_on": "joining_date",
    },
    "powerbi": {
        "employee_id": "employee_id",
        "employee_name": "employee_name",
        "department": "department",
        "salary": "salary",
        "joining_date": "joining_date",
    },
}


def clean_value(value: Any) -> Any:
    if value is None:
        return None

    if isinstance(value, float) and math.isnan(value):
        return None

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, datetime):
        return value.date().isoformat()

    if isinstance(value, date):
        return value.isoformat()

    if hasattr(value, "isoformat") and value.__class__.__module__.startswith("pandas"):
        return value.isoformat()

    if isinstance(value, str):
        text = value.strip()
        return text or None

    return value


def normalize_records(records: list[dict[str, Any]], source_type: str) -> list[dict[str, Any]]:
    source_key = _canonicalize_field_name(source_type)
    source_aliases = SOURCE_MAPPINGS.get(source_key)
    if source_aliases is None:
        raise ValueError(f"Unsupported source type: {source_type}")

    aliases = {**COMMON_ALIASES, **source_aliases}
    normalized_records: list[dict[str, Any]] = []

    for record in records:
        canonical_record = {
            _canonicalize_field_name(key): clean_value(value)
            for key, value in record.items()
        }

        normalized = {field: None for field in FIXED_SCHEMA}
        for source_field, target_field in aliases.items():
            if source_field in canonical_record:
                normalized[target_field] = clean_value(canonical_record[source_field])

        normalized["source_system"] = source_key
        normalized_records.append(normalized)

    return normalized_records
