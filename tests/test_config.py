from __future__ import annotations

__author__ = "Satish Chauhan"

import pytest

from dbq_bridge.config import load_pipeline_settings, load_settings


def test_load_settings_pat(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABRICKS_SERVER_HOSTNAME", "adb-test.azuredatabricks.net")
    monkeypatch.setenv("DATABRICKS_HTTP_PATH", "/sql/1.0/warehouses/abc")
    monkeypatch.setenv("DATABRICKS_AUTH", "pat")
    monkeypatch.setenv("DATABRICKS_TOKEN", "test-token")
    monkeypatch.setenv("GCP_PROJECT_ID", "proj-1")

    s = load_settings()
    assert s.databricks.server_hostname == "adb-test.azuredatabricks.net"
    assert s.databricks.http_path == "/sql/1.0/warehouses/abc"
    assert s.databricks.auth == "pat"
    assert s.databricks.token == "test-token"
    assert s.bigquery.project_id == "proj-1"
    assert s.bigquery.credentials_path is None


def test_load_settings_oauth_m2m(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABRICKS_SERVER_HOSTNAME", "adb-test.azuredatabricks.net")
    monkeypatch.setenv("DATABRICKS_HTTP_PATH", "/sql/1.0/warehouses/abc")
    monkeypatch.setenv("DATABRICKS_AUTH", "oauth_m2m")
    monkeypatch.setenv("DATABRICKS_CLIENT_ID", "client-id")
    monkeypatch.setenv("DATABRICKS_CLIENT_SECRET", "client-secret")
    monkeypatch.setenv("GCP_PROJECT_ID", "proj-2")
    monkeypatch.setenv("GOOGLE_APPLICATION_CREDENTIALS", "/path/key.json")

    s = load_settings()
    assert s.databricks.auth == "oauth_m2m"
    assert s.databricks.client_id == "client-id"
    assert s.databricks.client_secret == "client-secret"
    assert s.bigquery.credentials_path == "/path/key.json"


def test_load_settings_pat_missing_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABRICKS_SERVER_HOSTNAME", "h")
    monkeypatch.setenv("DATABRICKS_HTTP_PATH", "/p")
    monkeypatch.setenv("DATABRICKS_AUTH", "pat")
    monkeypatch.setenv("GCP_PROJECT_ID", "p")

    with pytest.raises(ValueError, match="DATABRICKS_TOKEN"):
        load_settings()


def test_load_settings_invalid_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABRICKS_AUTH", "wrong")

    with pytest.raises(ValueError, match="DATABRICKS_AUTH"):
        load_settings()


def _base_pipeline_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABRICKS_SERVER_HOSTNAME", "adb-test.azuredatabricks.net")
    monkeypatch.setenv("DATABRICKS_HTTP_PATH", "/sql/1.0/warehouses/abc")
    monkeypatch.setenv("DATABRICKS_AUTH", "pat")
    monkeypatch.setenv("DATABRICKS_TOKEN", "test-token")
    monkeypatch.setenv("GCP_PROJECT_ID", "proj-1")
    monkeypatch.setenv("BQ_DATASET", "ds1")
    monkeypatch.setenv("BQ_TABLE", "t1")


def test_load_pipeline_settings_inline_sql(monkeypatch: pytest.MonkeyPatch) -> None:
    _base_pipeline_env(monkeypatch)
    monkeypatch.setenv("DATABRICKS_EXTRACT_SQL", "SELECT 1 AS x")
    monkeypatch.delenv("DATABRICKS_EXTRACT_SQL_FILE", raising=False)

    p = load_pipeline_settings()
    assert p.extract_sql == "SELECT 1 AS x"
    assert p.bq_dataset == "ds1"
    assert p.bq_table == "t1"
    assert p.bq_write_disposition == "append"


def test_load_pipeline_settings_sql_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path,
) -> None:
    _base_pipeline_env(monkeypatch)
    monkeypatch.delenv("DATABRICKS_EXTRACT_SQL", raising=False)
    sql_file = tmp_path / "ext.sql"
    sql_file.write_text("SELECT 2 AS y\n", encoding="utf-8")
    monkeypatch.setenv("DATABRICKS_EXTRACT_SQL_FILE", str(sql_file))

    p = load_pipeline_settings()
    assert p.extract_sql == "SELECT 2 AS y"


def test_load_pipeline_settings_bad_disposition(monkeypatch: pytest.MonkeyPatch) -> None:
    _base_pipeline_env(monkeypatch)
    monkeypatch.setenv("DATABRICKS_EXTRACT_SQL", "SELECT 1")
    monkeypatch.setenv("BQ_WRITE_DISPOSITION", "merge")

    with pytest.raises(ValueError, match="BQ_WRITE_DISPOSITION"):
        load_pipeline_settings()
