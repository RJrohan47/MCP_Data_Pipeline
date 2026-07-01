from __future__ import annotations

from typing import Any

import pandas as pd

from data_sources.common import dataframe_to_records, resolve_path


def read_csv_file(file_path: str) -> list[dict[str, Any]]:
    path = resolve_path(file_path)
    dataframe = pd.read_csv(path)
    return dataframe_to_records(dataframe)
