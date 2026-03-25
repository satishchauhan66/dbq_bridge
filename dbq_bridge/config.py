"""Settings from environment variables (optional .env via python-dotenv)."""

from __future__ import annotations

__author__ = "Satish Chauhan"

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


DatabricksAuth = Literal["pat", "oauth_m2m"]
BQWriteDisposition = Literal["append", "truncate", "empty"]


@dataclass(frozen=True)
class DatabricksConfig:
    server_hostname: str
    http_path: str
    auth: DatabricksAuth
    token: str | None
    client_id: str | None
    client_secret: str | None


@dataclass(frozen=True)
class BigQueryConfig:
    project_id: str
    credentials_path: str | None


@dataclass(frozen=True)
class Settings:
    databricks: DatabricksConfig
    bigquery: BigQueryConfig


@dataclass(frozen=True)
class PipelineSettings:
    """Databricks + BigQuery connection, extract SQL, load target."""

    databricks: DatabricksConfig
    bigquery: BigQueryConfig
    extract_sql: str
    bq_dataset: str
    bq_table: str
    bq_write_disposition: BQWriteDisposition


def _require(name: str) -> str:
    v = os.getenv(name, "").strip()
    if not v:
        raise ValueError(f"Missing required environment variable: {name}")
    return v


def _optional(name: str) -> str | None:
    v = os.getenv(name, "").strip()
    return v or None


def load_settings() -> Settings:
    auth_raw = os.getenv("DATABRICKS_AUTH", "pat").strip().lower()
    if auth_raw not in ("pat", "oauth_m2m"):
        raise ValueError("DATABRICKS_AUTH must be 'pat' or 'oauth_m2m'")

    auth: DatabricksAuth = auth_raw  # type: ignore[assignment]

    token = _optional("DATABRICKS_TOKEN")
    client_id = _optional("DATABRICKS_CLIENT_ID")
    client_secret = _optional("DATABRICKS_CLIENT_SECRET")

    if auth == "pat" and not token:
        raise ValueError("DATABRICKS_AUTH=pat requires DATABRICKS_TOKEN")
    if auth == "oauth_m2m":
        if not client_id or not client_secret:
            raise ValueError(
                "DATABRICKS_AUTH=oauth_m2m requires DATABRICKS_CLIENT_ID and "
                "DATABRICKS_CLIENT_SECRET"
            )

    databricks = DatabricksConfig(
        server_hostname=_require("DATABRICKS_SERVER_HOSTNAME"),
        http_path=_require("DATABRICKS_HTTP_PATH"),
        auth=auth,
        token=token,
        client_id=client_id,
        client_secret=client_secret,
    )

    bigquery = BigQueryConfig(
        project_id=_require("GCP_PROJECT_ID"),
        credentials_path=_optional("GOOGLE_APPLICATION_CREDENTIALS"),
    )

    return Settings(databricks=databricks, bigquery=bigquery)


def _resolve_extract_sql() -> str:
    path = _optional("DATABRICKS_EXTRACT_SQL_FILE")
    if path:
        p = Path(path)
        if not p.is_file():
            raise FileNotFoundError(
                f"DATABRICKS_EXTRACT_SQL_FILE is not a file: {p.resolve()}"
            )
        return p.read_text(encoding="utf-8").strip()

    inline = _optional("DATABRICKS_EXTRACT_SQL")
    if inline:
        return inline.strip()

    raise ValueError(
        "Set DATABRICKS_EXTRACT_SQL_FILE (path to a .sql file) or DATABRICKS_EXTRACT_SQL "
        "for extract/load."
    )


def load_pipeline_settings() -> PipelineSettings:
    """load_settings() plus extract SQL and BQ dataset/table."""
    base = load_settings()
    extract_sql = _resolve_extract_sql()

    wd_raw = os.getenv("BQ_WRITE_DISPOSITION", "append").strip().lower()
    if wd_raw not in ("append", "truncate", "empty"):
        raise ValueError(
            "BQ_WRITE_DISPOSITION must be one of: append, truncate, empty "
            f"(got {wd_raw!r})"
        )
    wd: BQWriteDisposition = wd_raw  # type: ignore[assignment]

    return PipelineSettings(
        databricks=base.databricks,
        bigquery=base.bigquery,
        extract_sql=extract_sql,
        bq_dataset=_require("BQ_DATASET"),
        bq_table=_require("BQ_TABLE"),
        bq_write_disposition=wd,
    )
