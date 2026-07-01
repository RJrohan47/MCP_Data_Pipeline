from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from schema import FIXED_SCHEMA


def export_records(records: list[dict[str, Any]], output_path: str) -> dict[str, Any]:
    path = Path(output_path).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)

    dataframe = pd.DataFrame(records, columns=FIXED_SCHEMA)
    suffix = path.suffix.lower()

    if suffix in {".xlsx", ".xls"}:
        dataframe.to_excel(path, index=False)
        output_format = "excel"
    else:
        dataframe.to_csv(path, index=False)
        output_format = "csv"

    return {
        "status": "success",
        "output_file": str(path),
        "output_format": output_format,
        "records_exported": len(records),
        "message": f"Exported {len(records)} record(s) to {path}.",
    }
