from __future__ import annotations

from typing import Any

from data_sources.csv_reader import read_csv_file
from data_sources.excel_reader import read_excel_file
from data_sources.common import resolve_path


def read_powerbi_export(file_path: str) -> list[dict[str, Any]]:
    path = resolve_path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".csv":
        return read_csv_file(str(path))

    if suffix in {".xlsx", ".xls"}:
        return read_excel_file(str(path))

    raise ValueError("Power BI demo reader expects a CSV or Excel export.")
