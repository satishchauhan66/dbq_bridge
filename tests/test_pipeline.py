from __future__ import annotations

__author__ = "Satish Chauhan"

from decimal import Decimal
from unittest.mock import MagicMock, patch

from dbq_bridge.config import DatabricksConfig, BigQueryConfig, PipelineSettings
from dbq_bridge.pipeline import extract_load, rows_for_bigquery_json


def test_rows_for_bigquery_json() -> None:
    rows = [
        {
            "n": 1,
            "d": Decimal("2.5"),
            "s": "x",
        }
    ]
    out = rows_for_bigquery_json(rows)
    assert out[0]["n"] == 1
    assert out[0]["d"] == 2.5
    assert out[0]["s"] == "x"


@patch("dbq_bridge.pipeline.get_bigquery_client")
@patch("dbq_bridge.pipeline.fetch_all_dicts")
def test_extract_load(mock_fetch: MagicMock, mock_get_client: MagicMock) -> None:
    mock_fetch.return_value = [{"id": 1, "name": "a"}]
    mock_job = MagicMock()
    mock_client = MagicMock()
    mock_client.load_table_from_json.return_value = mock_job
    mock_get_client.return_value = mock_client

    settings = PipelineSettings(
        databricks=DatabricksConfig(
            server_hostname="h",
            http_path="/p",
            auth="pat",
            token="t",
            client_id=None,
            client_secret=None,
        ),
        bigquery=BigQueryConfig(project_id="proj", credentials_path=None),
        extract_sql="SELECT 1",
        bq_dataset="ds",
        bq_table="tbl",
        bq_write_disposition="append",
    )

    n = extract_load(settings)
    assert n == 1
    mock_fetch.assert_called_once_with(settings.databricks, "SELECT 1")
    mock_job.result.assert_called_once()
    args, kwargs = mock_client.load_table_from_json.call_args
    assert args[0] == [{"id": 1, "name": "a"}]
    assert args[1] == "proj.ds.tbl"


@patch("dbq_bridge.pipeline.fetch_all_dicts", return_value=[])
def test_extract_load_empty(mock_fetch: MagicMock) -> None:
    settings = PipelineSettings(
        databricks=DatabricksConfig("h", "/p", "pat", "t", None, None),
        bigquery=BigQueryConfig("proj", None),
        extract_sql="SELECT 1",
        bq_dataset="ds",
        bq_table="tbl",
        bq_write_disposition="append",
    )
    assert extract_load(settings) == 0
