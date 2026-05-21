from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models


def load_processed_records(db: Session, source_id: int, dataframe) -> int:
    for row in dataframe.to_dict(orient="records"):
        db.add(
            models.ProcessedData(
                source_id=source_id,
                event_date=row["event_date"],
                category=row["category"],
                value=row["value"],
                description=row["description"],
            )
        )
    db.flush()
    return len(dataframe)


def rebuild_analytics_summary(db: Session) -> int:
    db.query(models.AnalyticsSummary).delete()

    grouped_rows = (
        db.query(
            models.ProcessedData.category.label("category"),
            func.min(models.ProcessedData.event_date).label("period_start"),
            func.max(models.ProcessedData.event_date).label("period_end"),
            func.count(models.ProcessedData.record_id).label("records_count"),
            func.coalesce(func.sum(models.ProcessedData.value), 0).label("total_value"),
            func.coalesce(func.avg(models.ProcessedData.value), 0).label("average_value"),
        )
        .group_by(models.ProcessedData.category)
        .all()
    )

    for row in grouped_rows:
        db.add(
            models.AnalyticsSummary(
                period_start=row.period_start,
                period_end=row.period_end,
                category=row.category,
                records_count=row.records_count,
                total_value=row.total_value,
                average_value=row.average_value,
                created_at=datetime.utcnow(),
            )
        )
    db.flush()
    return len(grouped_rows)
