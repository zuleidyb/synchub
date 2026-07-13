"""
Data model for job tracking.

JobRun    - one row per sync "batch" (e.g. one nightly ETL run).
RecordResult - one row per individual record processed within that job,
               so we can see exactly which records succeeded/failed and why -
               not just an overall pass/fail for the whole batch.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from .database import Base


def utcnow():
    return datetime.now(timezone.utc)


class JobRun(Base):
    __tablename__ = "job_runs"

    id = Column(Integer, primary_key=True, index=True)
    started_at = Column(DateTime, default=utcnow)
    finished_at = Column(DateTime, nullable=True)
    status = Column(String, default="RUNNING")  # RUNNING, SUCCESS, PARTIAL, FAILED
    total_records = Column(Integer, default=0)
    success_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)

    records = relationship(
        "RecordResult", back_populates="job", cascade="all, delete-orphan"
    )


class RecordResult(Base):
    __tablename__ = "record_results"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("job_runs.id"))
    source_record_id = Column(String, index=True)  # e.g. candidate_id
    status = Column(String)  # SUCCESS, FAILED
    failure_reason = Column(Text, nullable=True)
    attempt_count = Column(Integer, default=1)
    processed_at = Column(DateTime, default=utcnow)

    job = relationship("JobRun", back_populates="records")