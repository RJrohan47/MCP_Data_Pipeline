from __future__ import annotations

import logging
import sys
from typing import Any, Callable

from mcp.server.fastmcp import FastMCP

from data_sources.csv_reader import read_csv_file
from data_sources.excel_reader import read_excel_file
from data_sources.json_reader import read_json_file
from data_sources.powerbi_reader import read_powerbi_export
from data_sources.sql_reader import read_sql_query
from exporter import export_records
from merger import merge_record_batches
from normalizer import normalize_records
from validators import validate_records


logging.basicConfig(level=logging.INFO, stream=sys.stderr)
logging.getLogger("mcp.server.lowlevel.server").setLevel(logging.WARNING)

mcp = FastMCP("Employee Data Integration MCP Server")


def _read_source(
    source_type: str,
    location: str,
    reader: Callable[[], list[dict[str, Any]]],
) -> dict[str, Any]:
    try:
        records = reader()
    except Exception as exc:
        logging.exception("Failed to read %s source %s", source_type, location)
        return {
            "status": "error",
            "source_type": source_type,
            "source": location,
            "records": [],
            "records_read": 0,
            "message": str(exc),
        }

    return {
        "status": "success",
        "source_type": source_type,
        "source": location,
        "records": records,
        "records_read": len(records),
        "message": f"Read {len(records)} record(s) from {source_type} source.",
    }


@mcp.tool()
def read_excel_data(file_path: str) -> dict[str, Any]:
    """Read employee records from an Excel file."""
    return _read_source("excel", file_path, lambda: read_excel_file(file_path))


@mcp.tool()
def read_csv_data(file_path: str) -> dict[str, Any]:
    """Read employee records from a CSV file."""
    return _read_source("csv", file_path, lambda: read_csv_file(file_path))


@mcp.tool()
def read_json_data(file_path: str) -> dict[str, Any]:
    """Read employee records from a JSON file."""
    return _read_source("json", file_path, lambda: read_json_file(file_path))


@mcp.tool()
def read_sql_data(connection_string: str, query: str) -> dict[str, Any]:
    """Read employee records from a SQLite database using a SQL query."""
    return _read_source("sql", connection_string, lambda: read_sql_query(connection_string, query))


@mcp.tool()
def read_powerbi_data(file_path: str) -> dict[str, Any]:
    """Read a Power BI CSV or Excel export; direct API integration can be added later."""
    return _read_source("powerbi", file_path, lambda: read_powerbi_export(file_path))


@mcp.tool()
def normalize_data(records: list[dict[str, Any]], source_type: str) -> dict[str, Any]:
    """Map source-specific fields into the fixed employee schema."""
    try:
        normalized_records = normalize_records(records, source_type)
    except Exception as exc:
        logging.exception("Failed to normalize %s records", source_type)
        return {
            "status": "error",
            "source_type": source_type,
            "records": [],
            "records_normalized": 0,
            "message": str(exc),
        }

    return {
        "status": "success",
        "source_type": source_type,
        "records": normalized_records,
        "records_normalized": len(normalized_records),
        "message": f"Normalized {len(normalized_records)} {source_type} record(s).",
    }


@mcp.tool()
def validate_data(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate records against the fixed employee schema."""
    return validate_records(records)


@mcp.tool()
def validate_schema(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Alias for validate_data, kept for MCP tool discovery clarity."""
    return validate_records(records)


@mcp.tool()
def merge_data_sources(list_of_records: list[Any]) -> dict[str, Any]:
    """Merge batches of valid records and remove duplicates by employee_id."""
    return merge_record_batches(list_of_records)


@mcp.tool()
def export_final_dataset(records: list[dict[str, Any]], output_path: str) -> dict[str, Any]:
    """Export merged records to CSV or Excel based on the output file extension."""
    return export_records(records, output_path)


@mcp.tool()
def export_data(records: list[dict[str, Any]], output_path: str) -> dict[str, Any]:
    """Alias for export_final_dataset."""
    return export_records(records, output_path)


if __name__ == "__main__":
    mcp.run()
