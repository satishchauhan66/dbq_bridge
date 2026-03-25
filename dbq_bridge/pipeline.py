"""Databricks SQL → BigQuery via load_table_from_json (autodetect schema)."""

from __future__ import annotations

__author__ = "Satish Chauhan"

from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from google.cloud import bigquery

from dbq_bridge.bigquery_client import get_bigquery_client
from dbq_bridge.databricks_client import fetch_all_dicts

if TYPE_CHECKING:
    from dbq_bridge.config import PipelineSettings

_WRITE_DISP = {
    "append": bigquery.WriteDisposition.WRITE_APPEND,
    "truncate": bigquery.WriteDisposition.WRITE_TRUNCATE,
    "empty": bigquery.WriteDisposition.WRITE_EMPTY,
}


def _json_safe_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return str(value)


def rows_for_bigquery_json(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """JSON-friendly cell values for load_table_from_json."""
    return [{k: _json_safe_value(v) for k, v in row.items()} for row in rows]


def extract_load(settings: PipelineSettings) -> int:
    """Load result of extract_sql into BQ; return row count (0 if no rows)."""
    rows = fetch_all_dicts(settings.databricks, settings.extract_sql)
    if not rows:
        return 0

    payload = rows_for_bigquery_json(rows)
    client = get_bigquery_client(settings.bigquery)
    table_id = (
        f"{settings.bigquery.project_id}."
        f"{settings.bq_dataset}."
        f"{settings.bq_table}"
    )

    disposition = _WRITE_DISP[settings.bq_write_disposition]
    job_config = bigquery.LoadJobConfig(
        write_disposition=disposition,
        autodetect=True,
    )

    job = client.load_table_from_json(payload, table_id, job_config=job_config)
    job.result()
    return len(payload)
