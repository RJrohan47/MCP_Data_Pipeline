from __future__ import annotations

import json
from typing import Any

import pandas as pd

from data_sources.common import dataframe_to_records, resolve_path


def read_json_file(file_path: str) -> list[dict[str, Any]]:
    path = resolve_path(file_path)
    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    if isinstance(payload, dict) and isinstance(payload.get("records"), list):
        rows = payload["records"]
    elif isinstance(payload, list):
        rows = payload
    elif isinstance(payload, dict):
        rows = [payload]
    else:
        raise ValueError("JSON source must contain an object, a list, or a records list.")

    dataframe = pd.DataFrame(rows)
    return dataframe_to_records(dataframe)
