from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import pandas as pd


def resolve_path(file_path: str) -> Path:
    return Path(file_path).expanduser().resolve()


def to_json_safe(value: Any) -> Any:
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass

    if isinstance(value, pd.Timestamp):
        return value.date().isoformat()

    if isinstance(value, datetime):
        return value.date().isoformat()

    if isinstance(value, date):
        return value.isoformat()

    if isinstance(value, Decimal):
        return float(value)

    return value


def dataframe_to_records(dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    cleaned = dataframe.where(pd.notna(dataframe), None)
    records = cleaned.to_dict(orient="records")
    return [
        {str(key): to_json_safe(value) for key, value in record.items()}
        for record in records
    ]
