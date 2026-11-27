# End-to-End ETL/ELT Data Pipeline

**Python | SQL | PostgreSQL | Pandas | Apache Airflow | Docker**

A locally runnable e-commerce data integration case study. It extracts synthetic customer, product, and order records from CSV files, validates and transforms them, and loads analytics-ready tables into PostgreSQL.

> **Transparency:** This is a local portfolio implementation using synthetic data. Docker Compose runs PostgreSQL and the ETL container. An Airflow DAG is included as an orchestration example but Airflow itself is not started by this Compose setup. No cloud deployment or production performance claims are made.

## Architecture

![Architecture](docs/architecture.png)

CSV sources → Python extraction → cleaning and validation → PostgreSQL → downstream analytics.

## Features

- Modular extraction, transformation, and loading
- Type normalization, null handling, deduplication, and referential checks
- PostgreSQL tables with primary keys, foreign keys, constraints, and indexes
- Repeatable full-refresh load for this demonstration
- Logging and explicit failure handling
- Unit tests for transformation logic
- Docker-based local execution
- Airflow DAG example

## Repository Structure

```text
01-etl-data-pipeline/
│
├── data/
│   ├── raw/
│   │   ├── customers.csv
│   │   ├── products.csv
│   │   └── orders.csv
│   └── processed/
│
├── src/
│   ├── extract.py
│   ├── transform_data.py
│   └── data_loader.py
│
├── sql/
│   └── schema.sql
│
├── dags/
│   └── etl_pipeline.py
│
├── tests/
│   └── test_pipeline.py
│
├── docs/
│   └── architecture.png
│
├── etl_pipeline.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```
## Quick start with Docker

```bash
cp .env.example .env
docker compose up --build -d postgres
docker compose run --rm etl
```

Inspect the loaded tables:

```bash
docker compose exec postgres psql -U etl_user -d ecommerce -c "\dt"
docker compose exec postgres psql -U etl_user -d ecommerce -c "SELECT order_status, COUNT(*) FROM orders GROUP BY order_status;"
```

Stop containers:

```bash
docker compose down
```

Remove the database volume too:

```bash
docker compose down -v
```

## Run locally

Requires Python 3.11+ and PostgreSQL.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python etl_pipeline.py
```

Update `.env` with your local PostgreSQL credentials before running.

## Tests

Transformation tests do not require a running database:

```bash
pytest -q
```

## Data quality rules

- Required identifiers and fields must be present.
- Duplicate customer, product, and order IDs are removed (first record retained).
- Order quantity must be positive.
- Unit prices must be non-negative.
- Orders referencing unknown customers or products are excluded.
- Invalid order dates are excluded.
- Order totals are recalculated as quantity × unit price.

## Airflow

`dags/etl_pipeline.py` defines a daily DAG that invokes `etl_pipeline.py`. To use it, deploy the DAG and project code into an Airflow environment, install the project dependencies there, and set the database environment variables. The DAG is not automatically deployed by the lightweight Compose configuration in this repository.

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `DB_HOST` | PostgreSQL hostname | `localhost` |
| `DB_PORT` | PostgreSQL port | `5432` |
| `DB_NAME` | Database name | `ecommerce` |
| `DB_USER` | Database username | `etl_user` |
| `DB_PASSWORD` | Database password | `etl_password` |
| `RAW_DATA_DIR` | Source CSV directory | `data/raw` |
| `PROCESSED_DATA_DIR` | Output CSV directory | `data/processed` |
| `LOG_LEVEL` | Logging level | `INFO` |

Never commit real credentials. `.env` is excluded by `.gitignore`.

## Design decisions and limitations

The loader uses a full-refresh strategy: it truncates and reloads the demo tables on each run. This keeps the sample reproducible, but a production pipeline would usually require incremental loading, upserts, schema migrations, retry policies, secrets management, alerting, and stronger observability.

## Author

**Hossein Mortazavi** — Data Engineering Portfolio

Building reliable data systems.
