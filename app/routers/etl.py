from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db
from app.etl.pipeline import run_etl


router = APIRouter(prefix="/etl", tags=["etl"])


@router.post("/run", response_model=schemas.EtlRunResponse)
def run_etl_endpoint(payload: schemas.EtlRunRequest, db: Session = Depends(get_db)):
    result = run_etl(payload.source_name, payload.source_type, payload.source_path, db)
    if result["status"] == "failed":
        raise HTTPException(status_code=400, detail=result)
    return result


@router.get("/logs", response_model=list[schemas.EtlLogResponse])
def read_etl_logs(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return crud.get_recent_logs(db, limit=limit)
