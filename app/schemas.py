from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class EtlRunRequest(BaseModel):
    source_name: str
    source_type: str
    source_path: str


class EtlRunResponse(BaseModel):
    status: str
    records_extracted: int
    records_processed: int
    records_failed: int
    error_message: str | None = None


class ProcessedDataResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    record_id: int
    source_id: int
    event_date: date
    category: str | None
    value: Decimal
    description: str | None
    created_at: datetime


class AnalyticsSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    summary_id: int
    period_start: date | None
    period_end: date | None
    category: str | None
    records_count: int
    total_value: Decimal
    average_value: Decimal
    created_at: datetime


class CategoryAnalyticsResponse(BaseModel):
    category: str
    records_count: int
    total_value: Decimal
    average_value: Decimal


class DateAnalyticsResponse(BaseModel):
    date: date
    records_count: int
    total_value: Decimal


class EtlLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    log_id: int
    source_id: int | None
    started_at: datetime
    finished_at: datetime | None
    status: str
    records_extracted: int
    records_processed: int
    records_failed: int
    error_message: str | None
