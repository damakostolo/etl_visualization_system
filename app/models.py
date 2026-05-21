from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.types import JSON

from app.database import Base


json_payload_type = JSON().with_variant(JSONB, "postgresql")


class DataSource(Base):
    __tablename__ = "data_sources"

    source_id = Column(Integer, primary_key=True, index=True)
    source_name = Column(String(255), nullable=False, unique=True, index=True)
    source_type = Column(String(50), nullable=False)
    source_path = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    raw_records = relationship("RawData", back_populates="source")
    processed_records = relationship("ProcessedData", back_populates="source")
    logs = relationship("EtlLog", back_populates="source")


class RawData(Base):
    __tablename__ = "raw_data"

    raw_id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("data_sources.source_id"), nullable=False)
    raw_payload = Column(json_payload_type, nullable=False)
    received_at = Column(DateTime, default=datetime.utcnow)
    processing_status = Column(String(50), default="new")

    source = relationship("DataSource", back_populates="raw_records")


class ProcessedData(Base):
    __tablename__ = "processed_data"

    record_id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("data_sources.source_id"), nullable=False)
    event_date = Column(Date, nullable=False, index=True)
    category = Column(String(100), index=True)
    value = Column(Numeric(12, 2), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    source = relationship("DataSource", back_populates="processed_records")


class AnalyticsSummary(Base):
    __tablename__ = "analytics_summary"

    summary_id = Column(Integer, primary_key=True, index=True)
    period_start = Column(Date)
    period_end = Column(Date)
    category = Column(String(100), index=True)
    records_count = Column(Integer, default=0)
    total_value = Column(Numeric(12, 2), default=0)
    average_value = Column(Numeric(12, 2), default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class EtlLog(Base):
    __tablename__ = "etl_logs"

    log_id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("data_sources.source_id"), nullable=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    status = Column(String(50), default="running")
    records_extracted = Column(Integer, default=0)
    records_processed = Column(Integer, default=0)
    records_failed = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)

    source = relationship("DataSource", back_populates="logs")
