from datetime import datetime

from sqlalchemy.orm import Session

from app import crud, models
from app.database import SessionLocal
from app.etl.extractor import extract_records, save_raw_records
from app.etl.loader import load_processed_records, rebuild_analytics_summary
from app.etl.transformer import transform_records


def run_etl(
    source_name: str,
    source_type: str,
    source_path: str,
    db: Session | None = None,
) -> dict:
    own_session = db is None
    session = db or SessionLocal()
    log = None

    try:
        source = crud.get_or_create_source(session, source_name, source_type, source_path)
        log = models.EtlLog(source_id=source.source_id, status="running", started_at=datetime.utcnow())
        session.add(log)
        session.commit()
        session.refresh(source)
        session.refresh(log)

        raw_dataframe = extract_records(source.source_type, source.source_path)
        records_extracted = save_raw_records(session, source.source_id, raw_dataframe)
        cleaned_dataframe, records_failed = transform_records(raw_dataframe)
        records_processed = load_processed_records(session, source.source_id, cleaned_dataframe)
        rebuild_analytics_summary(session)

        log.status = "success"
        log.finished_at = datetime.utcnow()
        log.records_extracted = records_extracted
        log.records_processed = records_processed
        log.records_failed = records_failed
        session.commit()

        return {
            "status": "success",
            "records_extracted": records_extracted,
            "records_processed": records_processed,
            "records_failed": records_failed,
            "error_message": None,
        }
    except Exception as exc:
        session.rollback()
        if log is not None:
            log.status = "failed"
            log.finished_at = datetime.utcnow()
            log.error_message = str(exc)
            session.add(log)
            session.commit()
        return {
            "status": "failed",
            "records_extracted": 0,
            "records_processed": 0,
            "records_failed": 0,
            "error_message": str(exc),
        }
    finally:
        if own_session:
            session.close()
