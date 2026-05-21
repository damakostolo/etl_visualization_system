from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db


router = APIRouter(prefix="/data", tags=["data"])


@router.get("", response_model=list[schemas.ProcessedDataResponse])
def read_processed_data(
    limit: int = Query(default=100, ge=1, le=1000),
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    return crud.get_processed_records(db, limit, category, date_from, date_to)


@router.delete("/clear")
def clear_data(full: bool = False, db: Session = Depends(get_db)):
    return crud.clear_data(db, full=full)
