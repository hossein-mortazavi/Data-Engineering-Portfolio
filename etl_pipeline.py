"""Local entry point for the e-commerce ETL pipeline."""
import logging
import os
from pathlib import Path
from dotenv import load_dotenv

from src.extract import extract_data
from src.transform_data import transform_data
from src.data_loader import create_db_engine, load_data

load_dotenv()
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("etl_pipeline")


def run_pipeline() -> None:
    raw_dir = Path(os.getenv("RAW_DATA_DIR", "data/raw"))
    output_dir = Path(os.getenv("PROCESSED_DATA_DIR", "data/processed"))
    output_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Pipeline started")
    extracted = extract_data(raw_dir)
    transformed = transform_data(extracted)

    for name, frame in transformed.items():
        output = output_dir / f"{name}.csv"
        frame.to_csv(output, index=False)
        logger.info("Saved transformed snapshot to %s", output)

    engine = create_db_engine()
    try:
        load_data(transformed, engine)
    finally:
        engine.dispose()
    logger.info("Pipeline completed successfully")


if __name__ == "__main__":
    run_pipeline()
