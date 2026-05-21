from datetime import date

from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models


def get_or_create_source(
    db: Session,
    source_name: str,
    source_type: str,
    source_path: str,
) -> models.DataSource:
    source = (
        db.query(models.DataSource)
        .filter(models.DataSource.source_name == source_name)
        .first()
    )
    if source:
        source.source_type = source_type
        source.source_path = source_path
        source.is_active = True
        db.flush()
        return source

    source = models.DataSource(
        source_name=source_name,
        source_type=source_type,
        source_path=source_path,
    )
    db.add(source)
    db.flush()
    return source


def get_processed_records(
    db: Session,
    limit: int = 100,
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[models.ProcessedData]:
    query = db.query(models.ProcessedData)
    if category:
        query = query.filter(models.ProcessedData.category == category)
    if date_from:
        query = query.filter(models.ProcessedData.event_date >= date_from)
    if date_to:
        query = query.filter(models.ProcessedData.event_date <= date_to)
    return (
        query.order_by(models.ProcessedData.event_date.desc(), models.ProcessedData.record_id.desc())
        .limit(limit)
        .all()
    )


def get_analytics_summary(db: Session) -> list[models.AnalyticsSummary]:
    return (
        db.query(models.AnalyticsSummary)
        .order_by(models.AnalyticsSummary.category.asc())
        .all()
    )


def get_by_category(db: Session):
    return (
        db.query(
            models.ProcessedData.category.label("category"),
            func.count(models.ProcessedData.record_id).label("records_count"),
            func.coalesce(func.sum(models.ProcessedData.value), 0).label("total_value"),
            func.coalesce(func.avg(models.ProcessedData.value), 0).label("average_value"),
        )
        .group_by(models.ProcessedData.category)
        .order_by(models.ProcessedData.category.asc())
        .all()
    )


def get_by_date(db: Session):
    return (
        db.query(
            models.ProcessedData.event_date.label("date"),
            func.count(models.ProcessedData.record_id).label("records_count"),
            func.coalesce(func.sum(models.ProcessedData.value), 0).label("total_value"),
        )
        .group_by(models.ProcessedData.event_date)
        .order_by(models.ProcessedData.event_date.asc())
        .all()
    )


def get_recent_logs(db: Session, limit: int = 20) -> list[models.EtlLog]:
    return (
        db.query(models.EtlLog)
        .order_by(models.EtlLog.started_at.desc(), models.EtlLog.log_id.desc())
        .limit(limit)
        .all()
    )


def clear_data(db: Session, full: bool = False) -> dict[str, str]:
    db.query(models.AnalyticsSummary).delete()
    db.query(models.ProcessedData).delete()
    db.query(models.RawData).delete()
    db.query(models.EtlLog).delete()
    if full:
        db.query(models.DataSource).delete()
    db.commit()
    return {"status": "cleared"}
