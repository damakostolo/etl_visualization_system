import pandas as pd
import pytest

from app.etl.transformer import transform_records


def test_transformer_removes_duplicates():
    dataframe = pd.DataFrame(
        [
            {
                "event_date": "2026-05-01",
                "category": "sales",
                "value": "100.50",
                "description": "Online order",
            },
            {
                "event_date": "2026-05-01",
                "category": "sales",
                "value": "100.50",
                "description": "Online order",
            },
        ]
    )

    cleaned, failed = transform_records(dataframe)

    assert len(cleaned) == 1
    assert failed == 1
    assert cleaned.iloc[0]["category"] == "Sales"


def test_transformer_rejects_invalid_dates():
    dataframe = pd.DataFrame(
        [
            {
                "event_date": "not-a-date",
                "category": "Sales",
                "value": "100.50",
                "description": "Invalid date",
            },
            {
                "event_date": "2026-05-01",
                "category": "Sales",
                "value": "100.50",
                "description": "Valid date",
            },
        ]
    )

    cleaned, failed = transform_records(dataframe)

    assert len(cleaned) == 1
    assert failed == 1
    assert cleaned.iloc[0]["description"] == "Valid date"


def test_transformer_rejects_negative_or_empty_values():
    dataframe = pd.DataFrame(
        [
            {
                "event_date": "2026-05-01",
                "category": "Sales",
                "value": "-10",
                "description": "Negative value",
            },
            {
                "event_date": "2026-05-02",
                "category": "Sales",
                "value": "",
                "description": "Empty value",
            },
            {
                "event_date": "2026-05-03",
                "category": "",
                "value": "25",
                "description": "Missing category",
            },
        ]
    )

    cleaned, failed = transform_records(dataframe)

    assert len(cleaned) == 1
    assert failed == 2
    assert cleaned.iloc[0]["category"] == "Unknown"


def test_transformer_requires_expected_columns():
    dataframe = pd.DataFrame([{"event_date": "2026-05-01", "value": 10}])

    with pytest.raises(ValueError):
        transform_records(dataframe)
