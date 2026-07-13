"""
Pydantic schemas - these define exactly what shape of data our API
sends back as JSON, and validate any data coming in. This is the
Python equivalent of the Zod schemas used in the InvenTrack project.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class RecordResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_record_id: str
    status: str
    failure_reason: Optional[str] = None
    attempt_count: int
    processed_at: datetime


class JobRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    started_at: datetime
    finished_at: Optional[datetime] = None
    status: str
    total_records: int
    success_count: int
    failed_count: int


class JobRunDetailOut(JobRunOut):
    records: list[RecordResultOut] = []


class SourceRecordFix(BaseModel):
    """Used when correcting bad source data before a retry, e.g. adding
    a missing email address or fixing an invalid department code."""

    email_address: Optional[str] = None
    department_code: Optional[str] = None


class ReconciliationOut(BaseModel):
    source_total: int
    target_total: int
    matched: int
    missing_in_target: int