"""
The actual integration logic: Extract from the source system, Transform
the shape/values to match the target system, Load into the target -
with every individual record's outcome tracked, rather than treating
the whole batch as one pass/fail unit.
"""

from sqlalchemy.orm import Session
from . import models
from .mock_systems import source_system, target_system, DEPARTMENT_MAP, STATUS_MAP


class TransformError(Exception):
    """Raised for a data problem we can identify BEFORE even attempting
    to load it - e.g. a required field is missing, or a reference code
    doesn't exist in our mapping."""


def transform_record(source_record: dict) -> dict:
    """Extract + Transform: convert one TalentCRM record into the shape
    WorkforceERP expects."""

    if not source_record.get("email_address"):
        raise TransformError("Missing required field: email_address")

    dept_code = source_record["department_code"]
    if dept_code not in DEPARTMENT_MAP:
        raise TransformError(f"Unknown department code '{dept_code}' - not present in department mapping")

    status = source_record["employment_status"]
    if status not in STATUS_MAP:
        raise TransformError(f"Unrecognized employment status '{status}'")

    return {
        "employeeId": f"E-{source_record['candidate_id']}",
        "name": source_record["full_name"],
        "email": source_record["email_address"],
        "status": STATUS_MAP[status],
        "dept": DEPARTMENT_MAP[dept_code],
    }


def process_one_record(db: Session, job: models.JobRun, source_record: dict) -> models.RecordResult:
    """Runs extract->transform->load for a single record and writes the
    outcome to the database."""

    candidate_id = source_record["candidate_id"]

    try:
        target_payload = transform_record(source_record)
        target_system.push(target_payload["employeeId"], target_payload)

        result = models.RecordResult(
            job_id=job.id,
            source_record_id=candidate_id,
            status="SUCCESS",
        )
    except TransformError as e:
        result = models.RecordResult(
            job_id=job.id,
            source_record_id=candidate_id,
            status="FAILED",
            failure_reason=str(e),
        )
    except ConnectionError as e:
        result = models.RecordResult(
            job_id=job.id,
            source_record_id=candidate_id,
            status="FAILED",
            failure_reason=f"Transient error (retry may succeed): {e}",
        )

    db.add(result)
    return result


def run_sync_job(db: Session) -> models.JobRun:
    """Runs a full batch sync: every record currently in the source
    system gets processed once."""

    job = models.JobRun(status="RUNNING")
    db.add(job)
    db.flush()

    for source_record in source_system.list_records():
        process_one_record(db, job, source_record)

    db.flush()
    results = db.query(models.RecordResult).filter(models.RecordResult.job_id == job.id).all()

    job.total_records = len(results)
    job.success_count = sum(1 for r in results if r.status == "SUCCESS")
    job.failed_count = sum(1 for r in results if r.status == "FAILED")

    if job.failed_count == 0:
        job.status = "SUCCESS"
    elif job.success_count == 0:
        job.status = "FAILED"
    else:
        job.status = "PARTIAL"

    from datetime import datetime, timezone
    job.finished_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(job)
    return job


def retry_failed_records(db: Session, job: models.JobRun) -> models.JobRun:
    """Reprocesses only the records that previously failed within this job."""

    failed_results = (
        db.query(models.RecordResult)
        .filter(models.RecordResult.job_id == job.id, models.RecordResult.status == "FAILED")
        .all()
    )

    for result in failed_results:
        source_record = source_system.get(result.source_record_id)
        if not source_record:
            continue

        try:
            target_payload = transform_record(source_record)
            target_system.push(target_payload["employeeId"], target_payload)
            result.status = "SUCCESS"
            result.failure_reason = None
        except TransformError as e:
            result.failure_reason = str(e)
        except ConnectionError as e:
            result.failure_reason = f"Transient error (retry may succeed): {e}"

        result.attempt_count += 1

    db.flush()
    all_results = db.query(models.RecordResult).filter(models.RecordResult.job_id == job.id).all()
    job.success_count = sum(1 for r in all_results if r.status == "SUCCESS")
    job.failed_count = sum(1 for r in all_results if r.status == "FAILED")
    job.status = "SUCCESS" if job.failed_count == 0 else ("PARTIAL" if job.success_count else "FAILED")

    db.commit()
    db.refresh(job)
    return job