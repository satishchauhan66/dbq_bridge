"""Connectivity check: SELECT 1 on Databricks and BigQuery. Run from repo root."""

from __future__ import annotations

__author__ = "Satish Chauhan"

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from dbq_bridge.bigquery_client import get_bigquery_client, run_query_scalar
from dbq_bridge.config import load_settings
from dbq_bridge.databricks_client import databricks_connection


def main() -> None:
    settings = load_settings()

    print("Databricks: connecting...")
    with databricks_connection(settings.databricks) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 AS ok")
            row = cur.fetchone()
    print(f"  OK (SELECT 1 -> {row[0]!r})")

    print("BigQuery: connecting...")
    bq = get_bigquery_client(settings.bigquery)
    one = run_query_scalar(bq, "SELECT 1 AS ok")
    print(f"  OK (SELECT 1 -> {one!r})")

    print("Both source and target connections succeeded.")


if __name__ == "__main__":
    main()
