from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from app import models


def extract_records(source_type: str, source_path: str) -> pd.DataFrame:
    path = Path(source_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {source_path}")

    normalized_type = source_type.lower()
    if normalized_type == "csv":
        return pd.read_csv(path)
    if normalized_type == "json":
        return pd.read_json(path)

    raise ValueError("Unsupported source_type. Use csv or json.")


def save_raw_records(db: Session, source_id: int, dataframe: pd.DataFrame) -> int:
    raw_records = dataframe.where(pd.notnull(dataframe), None).to_dict(orient="records")
    for record in raw_records:
        db.add(
            models.RawData(
                source_id=source_id,
                raw_payload=record,
                processing_status="new",
            )
        )
    db.flush()
    return len(raw_records)
