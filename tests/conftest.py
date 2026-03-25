"""Clear bridge-related env vars before each test."""

from __future__ import annotations

__author__ = "Satish Chauhan"

import pytest

_ENV_KEYS = (
    "DATABRICKS_SERVER_HOSTNAME",
    "DATABRICKS_HTTP_PATH",
    "DATABRICKS_AUTH",
    "DATABRICKS_TOKEN",
    "DATABRICKS_CLIENT_ID",
    "DATABRICKS_CLIENT_SECRET",
    "DATABRICKS_EXTRACT_SQL_FILE",
    "DATABRICKS_EXTRACT_SQL",
    "GCP_PROJECT_ID",
    "GOOGLE_APPLICATION_CREDENTIALS",
    "BQ_DATASET",
    "BQ_TABLE",
    "BQ_WRITE_DISPOSITION",
)


@pytest.fixture(autouse=True)
def _clear_bridge_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in _ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
