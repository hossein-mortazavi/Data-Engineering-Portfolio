"""Clean, standardize, and validate e-commerce datasets."""
import logging
import pandas as pd

logger = logging.getLogger(__name__)


def require_columns(df: pd.DataFrame, required: set[str], dataset: str) -> None:
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{dataset} is missing required columns: {sorted(missing)}")


def transform_customers(df: pd.DataFrame) -> pd.DataFrame:
    require_columns(df, {"customer_id", "first_name", "last_name", "email", "country"}, "customers")
    out = df.copy()
    out["customer_id"] = pd.to_numeric(out["customer_id"], errors="coerce")
    out = out.dropna(subset=["customer_id", "email"])
    out["customer_id"] = out["customer_id"].astype("int64")
    for col in ["first_name", "last_name", "email", "country"]:
        out[col] = out[col].astype("string").str.strip()
    out["email"] = out["email"].str.lower()
    out = out[out["email"].ne("")]
    return out.drop_duplicates("customer_id", keep="first").reset_index(drop=True)


def transform_products(df: pd.DataFrame) -> pd.DataFrame:
    require_columns(df, {"product_id", "product_name", "category", "unit_price"}, "products")
    out = df.copy()
    out["product_id"] = pd.to_numeric(out["product_id"], errors="coerce")
    out["unit_price"] = pd.to_numeric(out["unit_price"], errors="coerce")
    out = out.dropna(subset=["product_id", "product_name", "unit_price"])
    out["product_id"] = out["product_id"].astype("int64")
    out["product_name"] = out["product_name"].astype("string").str.strip()
    out["category"] = out["category"].astype("string").str.strip()
    out = out[out["unit_price"] >= 0]
    return out.drop_duplicates("product_id", keep="first").reset_index(drop=True)


def transform_orders(df: pd.DataFrame, customers: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    required = {"order_id", "customer_id", "product_id", "order_date", "quantity", "unit_price", "order_status"}
    require_columns(df, required, "orders")
    out = df.copy()
    for col in ["order_id", "customer_id", "product_id", "quantity"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    out["unit_price"] = pd.to_numeric(out["unit_price"], errors="coerce")
    out["order_date"] = pd.to_datetime(out["order_date"], errors="coerce", utc=True)
    out = out.dropna(subset=["order_id", "customer_id", "product_id", "quantity", "unit_price", "order_date"])
    for col in ["order_id", "customer_id", "product_id", "quantity"]:
        out[col] = out[col].astype("int64")
    out["order_status"] = out["order_status"].astype("string").str.strip().str.lower()
    out = out[(out["quantity"] > 0) & (out["unit_price"] >= 0) & out["order_status"].ne("")]
    out = out[out["customer_id"].isin(customers["customer_id"]) & out["product_id"].isin(products["product_id"])]
    out["total_amount"] = (out["quantity"] * out["unit_price"]).round(2)
    return out.drop_duplicates("order_id", keep="first").reset_index(drop=True)


def transform_data(datasets: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Transform all source DataFrames and enforce order relationships."""
    logger.info("Starting transformations")
    customers = transform_customers(datasets["customers"])
    products = transform_products(datasets["products"])
    orders = transform_orders(datasets["orders"], customers, products)
    result = {"customers": customers, "products": products, "orders": orders}
    logger.info("Transformed rows: %s", {key: len(value) for key, value in result.items()})
    return result
