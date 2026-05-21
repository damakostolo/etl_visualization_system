import os

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_etl.db")

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


client = TestClient(app)


def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_health_returns_ok():
    reset_database()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analytics_by_category_returns_data_after_etl_run():
    reset_database()

    etl_response = client.post(
        "/etl/run",
        json={
            "source_name": "Sample CSV API Test",
            "source_type": "csv",
            "source_path": "data/sample_data.csv",
        },
    )
    analytics_response = client.get("/analytics/by-category")

    assert etl_response.status_code == 200
    assert etl_response.json()["records_processed"] == 7
    assert analytics_response.status_code == 200
    categories = analytics_response.json()
    assert len(categories) > 0
    assert any(item["category"] == "Sales" for item in categories)
