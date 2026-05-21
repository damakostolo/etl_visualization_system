from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db


router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=list[schemas.AnalyticsSummaryResponse])
def analytics_summary(db: Session = Depends(get_db)):
    return crud.get_analytics_summary(db)


@router.get("/by-category", response_model=list[schemas.CategoryAnalyticsResponse])
def analytics_by_category(db: Session = Depends(get_db)):
    return crud.get_by_category(db)


@router.get("/by-date", response_model=list[schemas.DateAnalyticsResponse])
def analytics_by_date(db: Session = Depends(get_db)):
    return crud.get_by_date(db)
