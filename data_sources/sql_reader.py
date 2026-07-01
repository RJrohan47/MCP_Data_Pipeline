from __future__ import annotations

from pathlib import Path
import sqlite3
from typing import Any

import pandas as pd

from data_sources.common import dataframe_to_records


def _sqlite_database_path(connection_string: str) -> str:
    if connection_string == ":memory:":
        return connection_string

    if connection_string.startswith("sqlite:///"):
        raw_path = connection_string.removeprefix("sqlite:///")
    elif connection_string.startswith("sqlite://"):
        raise ValueError("Use sqlite:///path/to/database.db for SQLite connection strings.")
    else:
        raw_path = connection_string

    return str(Path(raw_path).expanduser().resolve())


def read_sql_query(connection_string: str, query: str) -> list[dict[str, Any]]:
    database_path = _sqlite_database_path(connection_string)
    with sqlite3.connect(database_path) as connection:
        dataframe = pd.read_sql_query(query, connection)

    return dataframe_to_records(dataframe)
