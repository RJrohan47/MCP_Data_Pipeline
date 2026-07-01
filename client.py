from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


BASE_DIR = Path(__file__).resolve().parent


def project_path(value: str) -> str:
    path = Path(value)
    if not path.is_absolute():
        path = BASE_DIR / path
    return str(path.resolve())


def parse_tool_payload(result: Any) -> Any:
    structured_content = getattr(result, "structuredContent", None)
    if structured_content is not None:
        return structured_content

    structured_content = getattr(result, "structured_content", None)
    if structured_content is not None:
        return structured_content

    texts: list[str] = []
    for content in result.content:
        text = getattr(content, "text", None)
        if text is None:
            continue

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            texts.append(text)

    return "\n".join(texts)


async def call_tool(session: ClientSession, tool_name: str, arguments: dict[str, Any]) -> Any:
    result = await session.call_tool(tool_name, arguments)
    payload = parse_tool_payload(result)

    if getattr(result, "isError", False) or getattr(result, "is_error", False):
        raise RuntimeError(f"{tool_name} failed: {payload}")

    if isinstance(payload, dict) and payload.get("status") == "error":
        message = payload.get("message", "Unknown MCP tool error")
        raise RuntimeError(f"{tool_name} failed: {message}")

    return payload


def build_source_specs(args: argparse.Namespace) -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    if not args.no_excel:
        specs.append(
            {
                "source_type": "excel",
                "tool": "read_excel_data",
                "arguments": {"file_path": project_path(args.excel)},
            }
        )

    if not args.no_csv:
        specs.append(
            {
                "source_type": "csv",
                "tool": "read_csv_data",
                "arguments": {"file_path": project_path(args.csv)},
            }
        )

    if not args.no_json:
        specs.append(
            {
                "source_type": "json",
                "tool": "read_json_data",
                "arguments": {"file_path": project_path(args.json)},
            }
        )

    if not args.no_sql:
        specs.append(
            {
                "source_type": "sql",
                "tool": "read_sql_data",
                "arguments": {
                    "connection_string": project_path(args.sqlite),
                    "query": args.query,
                },
            }
        )

    return specs


def ensure_input_files_exist(source_specs: list[dict[str, Any]]) -> None:
    missing: list[str] = []

    for spec in source_specs:
        arguments = spec["arguments"]
        if "file_path" in arguments and not Path(arguments["file_path"]).exists():
            missing.append(arguments["file_path"])
        if "connection_string" in arguments:
            connection = arguments["connection_string"]
            if not connection.startswith("sqlite://") and not Path(connection).exists():
                missing.append(connection)

    if missing:
        formatted = "\n".join(f"- {path}" for path in missing)
        raise FileNotFoundError(
            "Missing sample input file(s). Run `python generate_sample_data.py` first:\n"
            f"{formatted}"
        )


async def run_workflow(args: argparse.Namespace) -> dict[str, Any]:
    source_specs = build_source_specs(args)
    ensure_input_files_exist(source_specs)

    server_path = BASE_DIR / "server.py"
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_path)],
        cwd=str(BASE_DIR),
    )

    valid_batches: list[list[dict[str, Any]]] = []
    sources_processed: list[str] = []
    source_messages: list[dict[str, Any]] = []
    total_records_read = 0
    total_records_valid = 0
    total_records_invalid = 0

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools_response = await session.list_tools()
            print("Available MCP tools:")
            for tool in tools_response.tools:
                print(f"- {tool.name}: {tool.description}")

            for spec in source_specs:
                source_type = spec["source_type"]
                print(f"\nProcessing {source_type} source...")

                read_result = await call_tool(session, spec["tool"], spec["arguments"])
                records = read_result["records"]
                total_records_read += read_result["records_read"]

                normalized_result = await call_tool(
                    session,
                    "normalize_data",
                    {"records": records, "source_type": source_type},
                )

                validation_result = await call_tool(
                    session,
                    "validate_data",
                    {"records": normalized_result["records"]},
                )

                valid_batches.append(validation_result["valid_records"])
                sources_processed.append(source_type)
                total_records_valid += validation_result["valid_count"]
                total_records_invalid += validation_result["invalid_count"]

                source_messages.append(
                    {
                        "source_type": source_type,
                        "read": read_result["message"],
                        "normalized": normalized_result["message"],
                        "validation": validation_result["message"],
                    }
                )

            merge_result = await call_tool(
                session,
                "merge_data_sources",
                {"list_of_records": valid_batches},
            )

            export_result = await call_tool(
                session,
                "export_final_dataset",
                {
                    "records": merge_result["records"],
                    "output_path": project_path(args.output),
                },
            )

    return {
        "status": "success",
        "sources_processed": sources_processed,
        "total_records_read": total_records_read,
        "total_records_valid": total_records_valid,
        "total_records_invalid": total_records_invalid,
        "duplicates_removed": merge_result["duplicates_removed"],
        "final_records_exported": export_result["records_exported"],
        "output_file": export_result["output_file"],
        "source_messages": source_messages,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the MCP employee data integration workflow."
    )
    parser.add_argument("--excel", default="sample_data/employees.xlsx")
    parser.add_argument("--csv", default="sample_data/employees.csv")
    parser.add_argument("--json", default="sample_data/employees.json")
    parser.add_argument("--sqlite", default="sample_data/employees.db")
    parser.add_argument("--query", default="SELECT * FROM employees")
    parser.add_argument("--output", default="output/final_employees.csv")
    parser.add_argument("--no-excel", action="store_true")
    parser.add_argument("--no-csv", action="store_true")
    parser.add_argument("--no-json", action="store_true")
    parser.add_argument("--no-sql", action="store_true")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    result = asyncio.run(run_workflow(args))
    print("\nFinal workflow result:")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
