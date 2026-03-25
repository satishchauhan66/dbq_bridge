from __future__ import annotations

__author__ = "Satish Chauhan"

from unittest.mock import MagicMock, patch

from dbq_bridge.config import DatabricksConfig
from dbq_bridge.databricks_client import fetch_all_dicts, get_databricks_connection


def test_get_databricks_connection_pat() -> None:
    cfg = DatabricksConfig(
        server_hostname="adb-test.17.azuredatabricks.net",
        http_path="/sql/1.0/warehouses/x",
        auth="pat",
        token="pat-value",
        client_id=None,
        client_secret=None,
    )
    with patch("dbq_bridge.databricks_client.sql.connect") as mock_connect:
        mock_connect.return_value = MagicMock()
        conn = get_databricks_connection(cfg)
        mock_connect.assert_called_once_with(
            server_hostname=cfg.server_hostname,
            http_path=cfg.http_path,
            access_token="pat-value",
        )
        assert conn is mock_connect.return_value


def test_get_databricks_connection_oauth_m2m() -> None:
    cfg = DatabricksConfig(
        server_hostname="adb-test.17.azuredatabricks.net",
        http_path="/sql/1.0/warehouses/x",
        auth="oauth_m2m",
        token=None,
        client_id="cid",
        client_secret="csec",
    )
    with patch("dbq_bridge.databricks_client.sql.connect") as mock_connect:
        mock_connect.return_value = MagicMock()
        get_databricks_connection(cfg)
        _, kwargs = mock_connect.call_args
        assert kwargs["server_hostname"] == cfg.server_hostname
        assert kwargs["http_path"] == cfg.http_path
        assert callable(kwargs["credentials_provider"])


def test_fetch_all_dicts() -> None:
    cfg = DatabricksConfig(
        server_hostname="adb-test.17.azuredatabricks.net",
        http_path="/sql/1.0/warehouses/x",
        auth="pat",
        token="t",
        client_id=None,
        client_secret=None,
    )
    mock_cursor = MagicMock()
    mock_cursor.description = [("id",), ("name",)]
    mock_cursor.fetchall.return_value = [(1, "a"), (2, "b")]

    mock_conn = MagicMock()
    cursor_ctx = MagicMock()
    cursor_ctx.__enter__.return_value = mock_cursor
    cursor_ctx.__exit__.return_value = False
    mock_conn.cursor.return_value = cursor_ctx

    with patch(
        "dbq_bridge.databricks_client.get_databricks_connection", return_value=mock_conn
    ):
        rows = fetch_all_dicts(cfg, "SELECT 1")
    assert rows == [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}]
    mock_cursor.execute.assert_called_once_with("SELECT 1")
    mock_conn.close.assert_called_once()
