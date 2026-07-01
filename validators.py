from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from schema import EmployeeRecord, FIXED_SCHEMA


def validate_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    valid_records: list[dict[str, Any]] = []
    invalid_records: list[dict[str, Any]] = []

    for index, record in enumerate(records):
        try:
            validated = EmployeeRecord.model_validate(record)
            valid_records.append(validated.to_output_record())
        except ValidationError as exc:
            invalid_records.append(
                {
                    "index": index,
                    "record": record,
                    "errors": exc.errors(include_context=False, include_url=False),
                }
            )

    return {
        "status": "success" if not invalid_records else "partial_success",
        "schema": FIXED_SCHEMA,
        "records_received": len(records),
        "valid_count": len(valid_records),
        "invalid_count": len(invalid_records),
        "valid_records": valid_records,
        "invalid_records": invalid_records,
        "message": (
            "All records passed validation."
            if not invalid_records
            else f"{len(invalid_records)} record(s) failed validation."
        ),
    }
