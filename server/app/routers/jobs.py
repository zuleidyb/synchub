from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, etl
from ..database import get_db
from ..schemas import JobRunOut, JobRunDetailOut

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("/sync", response_model=JobRunOut)
def trigger_sync(db: Session = Depends(get_db)):
    job = etl.run_sync_job(db)
    return job


@router.get("", response_model=list[JobRunOut])
def list_jobs(db: Session = Depends(get_db)):
    return (
        db.query(models.JobRun)
        .order_by(models.JobRun.started_at.desc())
        .all()
    )


@router.get("/{job_id}", response_model=JobRunDetailOut)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(models.JobRun).filter(models.JobRun.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.post("/{job_id}/retry", response_model=JobRunDetailOut)
def retry_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(models.JobRun).filter(models.JobRun.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return etl.retry_failed_records(db, job)