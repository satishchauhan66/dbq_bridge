"""Databricks SQL connector: DATABRICKS_AUTH pat | oauth_m2m. See env.example."""

from __future__ import annotations

__author__ = "Satish Chauhan"

from collections.abc import Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

from databricks import sql

if TYPE_CHECKING:
    from dbq_bridge.config import DatabricksConfig


def get_databricks_connection(cfg: DatabricksConfig):
    """New DB-API connection; close or use databricks_connection()."""
    if cfg.auth == "pat":
        return sql.connect(
            server_hostname=cfg.server_hostname,
            http_path=cfg.http_path,
            access_token=cfg.token,
        )

    from databricks.sdk.core import Config, oauth_service_principal

    host = f"https://{cfg.server_hostname}"

    def credential_provider():
        sdk_cfg = Config(
            host=host,
            client_id=cfg.client_id,
            client_secret=cfg.client_secret,
        )
        return oauth_service_principal(sdk_cfg)

    return sql.connect(
        server_hostname=cfg.server_hostname,
        http_path=cfg.http_path,
        credentials_provider=credential_provider,
    )


@contextmanager
def databricks_connection(cfg: DatabricksConfig) -> Iterator[Any]:
    conn = get_databricks_connection(cfg)
    try:
        yield conn
    finally:
        conn.close()


def fetch_all_dicts(cfg: DatabricksConfig, sql_text: str) -> list[dict[str, Any]]:
    """Execute sql_text; each row is a dict keyed by column name."""
    with databricks_connection(cfg) as conn:
        with conn.cursor() as cur:
            cur.execute(sql_text)
            columns = [c[0] for c in cur.description] if cur.description else []
            rows = cur.fetchall()
    return [dict(zip(columns, row, strict=True)) for row in rows]
