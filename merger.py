from __future__ import annotations

from typing import Any

from schema import FIXED_SCHEMA


def merge_record_batches(record_batches: list[Any]) -> dict[str, Any]:
    flattened: list[dict[str, Any]] = []
    for batch in record_batches:
        if isinstance(batch, dict):
            flattened.append(batch)
        else:
            flattened.extend(batch)

    seen_employee_ids: set[str] = set()
    merged_records: list[dict[str, Any]] = []
    duplicates_removed = 0

    for record in flattened:
        employee_id = str(record.get("employee_id", "")).strip()
        if employee_id and employee_id in seen_employee_ids:
            duplicates_removed += 1
            continue

        if employee_id:
            seen_employee_ids.add(employee_id)

        merged_records.append({field: record.get(field) for field in FIXED_SCHEMA})

    return {
        "status": "success",
        "records_received": len(flattened),
        "duplicates_removed": duplicates_removed,
        "merged_count": len(merged_records),
        "records": merged_records,
        "message": (
            f"Merged {len(flattened)} valid record(s); "
            f"removed {duplicates_removed} duplicate(s)."
        ),
    }
