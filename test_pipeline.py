"""Unit tests for the ETL transformation layer."""
import pandas as pd
import pytest

from src.transform_data import (
    transform_customers, transform_products, transform_orders, transform_data
)


def test_customer_email_is_normalized_and_duplicate_id_removed():
    source = pd.DataFrame([
        [1, " Ada ", "Lovelace", "ADA@example.com ", " UK "],
        [1, "Duplicate", "Customer", "duplicate@example.com", "UK"],
    ], columns=["customer_id", "first_name", "last_name", "email", "country"])
    result = transform_customers(source)
    assert len(result) == 1
    assert result.iloc[0]["email"] == "ada@example.com"
    assert result.iloc[0]["first_name"] == "Ada"


def test_product_with_negative_price_is_removed():
    source = pd.DataFrame([
        [10, "Valid", "Books", 12.5],
        [11, "Invalid", "Other", -1],
    ], columns=["product_id", "product_name", "category", "unit_price"])
    result = transform_products(source)
    assert result["product_id"].tolist() == [10]


def test_orders_filter_invalid_foreign_keys_and_recalculate_total():
    customers = pd.DataFrame({"customer_id": [1]})
    products = pd.DataFrame({"product_id": [10]})
    source = pd.DataFrame([
        [100, 1, 10, "2025-01-01", 2, 5.5, " PAID "],
        [101, 99, 10, "2025-01-01", 1, 5.0, "paid"],
        [102, 1, 10, "2025-01-01", 0, 5.0, "paid"],
    ], columns=["order_id", "customer_id", "product_id", "order_date",
                "quantity", "unit_price", "order_status"])
    result = transform_orders(source, customers, products)
    assert len(result) == 1
    assert result.iloc[0]["total_amount"] == 11.0
    assert result.iloc[0]["order_status"] == "paid"


def test_missing_required_column_raises_value_error():
    with pytest.raises(ValueError, match="missing required columns"):
        transform_customers(pd.DataFrame({"customer_id": [1]}))


def test_transform_data_returns_three_datasets():
    data = {
        "customers": pd.DataFrame([[1, "Ada", "L", "ada@example.com", "UK"]],
            columns=["customer_id", "first_name", "last_name", "email", "country"]),
        "products": pd.DataFrame([[10, "Book", "Books", 10.0]],
            columns=["product_id", "product_name", "category", "unit_price"]),
        "orders": pd.DataFrame([[100, 1, 10, "2025-01-01", 2, 10.0, "paid"]],
            columns=["order_id", "customer_id", "product_id", "order_date",
                     "quantity", "unit_price", "order_status"]),
    }
    result = transform_data(data)
    assert set(result) == {"customers", "products", "orders"}
    assert result["orders"].iloc[0]["total_amount"] == 20.0
