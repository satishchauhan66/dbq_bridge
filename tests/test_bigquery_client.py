from __future__ import annotations

__author__ = "Satish Chauhan"

from unittest.mock import MagicMock, patch

from dbq_bridge.bigquery_client import get_bigquery_client, run_query_scalar
from dbq_bridge.config import BigQueryConfig


def test_get_bigquery_client_adc() -> None:
    cfg = BigQueryConfig(project_id="my-project", credentials_path=None)
    with patch("dbq_bridge.bigquery_client.bigquery.Client") as mock_client_cls:
        mock_client_cls.return_value = MagicMock()
        client = get_bigquery_client(cfg)
        mock_client_cls.assert_called_once_with(project="my-project")
        assert client is mock_client_cls.return_value


def test_get_bigquery_client_service_account() -> None:
    cfg = BigQueryConfig(project_id="my-project", credentials_path="C:/keys/sa.json")
    with patch(
        "google.oauth2.service_account.Credentials.from_service_account_file"
    ) as mock_from_file:
        mock_creds = MagicMock()
        mock_from_file.return_value = mock_creds
        with patch("dbq_bridge.bigquery_client.bigquery.Client") as mock_client_cls:
            get_bigquery_client(cfg)
    mock_from_file.assert_called_once_with("C:/keys/sa.json")
    mock_client_cls.assert_called_once_with(
        project="my-project", credentials=mock_creds
    )


def test_run_query_scalar() -> None:
    mock_job = MagicMock()
    mock_job.result = MagicMock(return_value=[(99,)])

    client = MagicMock()
    client.query.return_value = mock_job

    assert run_query_scalar(client, "SELECT 1 AS ok") == 99
    client.query.assert_called_once_with("SELECT 1 AS ok")
