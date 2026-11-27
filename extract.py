"""Extract source datasets from CSV files."""
from pathlib import Path
import logging
import pandas as pd

logger = logging.getLogger(__name__)

FILES = {
    "customers": "customers.csv",
    "products": "products.csv",
    "orders": "orders.csv",
}


def extract_data(raw_data_dir: str | Path) -> dict[str, pd.DataFrame]:
    """Read required CSV inputs and return named DataFrames."""
    raw_dir = Path(raw_data_dir)
    extracted = {}
    for name, filename in FILES.items():
        path = raw_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"Required input file not found: {path}")
        logger.info("Extracting %s from %s", name, path)
        extracted[name] = pd.read_csv(path)
    return extracted
