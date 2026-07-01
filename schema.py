from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, field_validator


FIXED_SCHEMA = [
    "employee_id",
    "employee_name",
    "department",
    "salary",
    "joining_date",
    "source_system",
]

REQUIRED_FIELDS = FIXED_SCHEMA.copy()


class EmployeeRecord(BaseModel):
    """Validated employee record in the unified output schema."""

    model_config = ConfigDict(extra="forbid")

    employee_id: str
    employee_name: str
    department: str
    salary: float
    joining_date: date
    source_system: str

    @field_validator("employee_id", "employee_name", "department", "source_system", mode="before")
    @classmethod
    def coerce_required_text(cls, value: Any) -> str:
        if value is None:
            raise ValueError("field is required")

        text = str(value).strip()
        if not text:
            raise ValueError("field cannot be blank")

        return text

    @field_validator("salary", mode="before")
    @classmethod
    def coerce_salary(cls, value: Any) -> float:
        if value is None:
            raise ValueError("salary is required")

        if isinstance(value, str):
            value = value.strip().replace(",", "").replace("$", "")
            if not value:
                raise ValueError("salary is required")

        return float(value)

    @field_validator("salary")
    @classmethod
    def salary_must_be_non_negative(cls, value: float) -> float:
        if value < 0:
            raise ValueError("salary cannot be negative")
        return value

    @field_validator("joining_date", mode="before")
    @classmethod
    def parse_joining_date(cls, value: Any) -> Any:
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if value is None:
            raise ValueError("joining_date is required")

        text = str(value).strip()
        if not text:
            raise ValueError("joining_date is required")

        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y", "%d/%m/%Y"):
            try:
                return datetime.strptime(text, fmt).date()
            except ValueError:
                continue

        return text

    def to_output_record(self) -> dict[str, Any]:
        return self.model_dump(mode="json")
