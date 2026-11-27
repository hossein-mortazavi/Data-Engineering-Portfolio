"""Load transformed DataFrames into PostgreSQL."""
from pathlib import Path
import os
import logging
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, Engine

logger = logging.getLogger(__name__)


def create_db_engine() -> Engine:
    url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER", "etl_user"),
        password=os.getenv("DB_PASSWORD", "etl_password"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "ecommerce"),
    )
    return create_engine(url, pool_pre_ping=True)


def load_data(datasets: dict[str, pd.DataFrame], engine: Engine,
              schema_path: str | Path = "sql/schema.sql") -> None:
    """Create tables and perform a repeatable full-refresh load.

    Full refresh is suitable for this small demo. For production, consider
    incremental upserts, transactions per batch, and schema migrations.
    """
    schema_sql = Path(schema_path).read_text(encoding="utf-8")
    with engine.begin() as connection:
        connection.execute(text(schema_sql))
        connection.execute(text("TRUNCATE TABLE orders, products, customers"))

    for table in ("customers", "products", "orders"):
        frame = datasets[table]
        logger.info("Loading %d rows into %s", len(frame), table)
        frame.to_sql(table, engine, if_exists="append", index=False, method="multi", chunksize=500)
    logger.info("PostgreSQL load completed")
