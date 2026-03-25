# Databricks → BigQuery (Python)

**Author:** Satish Chauhan

Connect Azure Databricks SQL to BigQuery using the Databricks SQL connector and `google-cloud-bigquery`.

## Files

| Path | Purpose |
|------|---------|
| `dbq_bridge/config.py` | Env settings |
| `dbq_bridge/databricks_client.py` | SQL connection, `fetch_all_dicts()` |
| `dbq_bridge/bigquery_client.py` | `bigquery.Client` |
| `dbq_bridge/pipeline.py` | `extract_load()` |
| `sql/sample_extract.sql` | Sample extract query |
| `examples/verify_connections.py` | `SELECT 1` on both sides |
| `examples/extract_load.py` | Extract + load |
| `env.example` | Env template + short notes |

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copy `env.sample` → `.env`, edit values (see `env.example`).

```bash
python examples/verify_connections.py
python examples/extract_load.py
```

Tests (no cloud calls):

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

## Code

```python
from dbq_bridge import load_pipeline_settings, extract_load

n = extract_load(load_pipeline_settings())
```

## Links

- [Databricks SQL Connector (Azure)](https://learn.microsoft.com/azure/databricks/dev-tools/python-sql-connector)
- [BigQuery Python client](https://cloud.google.com/python/docs/reference/bigquery/latest)
