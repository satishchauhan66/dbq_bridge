"""Run extract SQL and load into BigQuery. Repo root = cwd for relative SQL paths."""

from __future__ import annotations

__author__ = "Satish Chauhan"

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from dbq_bridge.config import load_pipeline_settings
from dbq_bridge.pipeline import extract_load


def main() -> None:
    settings = load_pipeline_settings()
    n = extract_load(settings)
    print(f"Loaded {n} row(s) into {settings.bigquery.project_id}."
          f"{settings.bq_dataset}.{settings.bq_table}")


if __name__ == "__main__":
    main()
