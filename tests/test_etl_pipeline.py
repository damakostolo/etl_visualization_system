import os

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_etl.db")

from app import crud, models
from app.database import Base, SessionLocal, engine
from app.etl.pipeline import run_etl


def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_etl_pipeline_processes_sample_csv_successfully():
    reset_database()
    db = SessionLocal()
    try:
        result = run_etl("Sample CSV Test", "csv", "data/sample_data.csv", db)

        assert result["status"] == "success"
        assert result["records_extracted"] == 11
        assert result["records_processed"] == 7
        assert result["records_failed"] == 4

        processed_count = db.query(models.ProcessedData).count()
        summary_count = db.query(models.AnalyticsSummary).count()
        logs = crud.get_recent_logs(db)

        assert processed_count == 7
        assert summary_count > 0
        assert logs[0].status == "success"
    finally:
        db.close()
