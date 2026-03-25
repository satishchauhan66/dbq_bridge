"""BigQuery client: SA JSON path or Application Default Credentials."""

from __future__ import annotations

__author__ = "Satish Chauhan"

from typing import TYPE_CHECKING, Any

from google.cloud import bigquery

if TYPE_CHECKING:
    from dbq_bridge.config import BigQueryConfig


def get_bigquery_client(cfg: BigQueryConfig) -> bigquery.Client:
    if cfg.credentials_path:
        from google.oauth2 import service_account

        creds = service_account.Credentials.from_service_account_file(
            cfg.credentials_path
        )
        return bigquery.Client(project=cfg.project_id, credentials=creds)
    return bigquery.Client(project=cfg.project_id)


def run_query_scalar(client: bigquery.Client, sql_text: str) -> Any:
    """First cell of the first row, or None."""
    job = client.query(sql_text)
    rows = list(job.result())
    if not rows:
        return None
    return rows[0][0]
