from fastapi import APIRouter
from ..mock_systems import source_system, target_system
from ..schemas import SourceRecordFix, ReconciliationOut

router = APIRouter(prefix="/api/systems", tags=["systems"])


@router.get("/source")
def get_source_records():
    return source_system.list_records()


@router.get("/target")
def get_target_records():
    return target_system.list_records()


@router.post("/source/reset")
def reset_source():
    source_system.reset()
    target_system.reset()
    return {"message": "Source and target systems reset to initial state"}


@router.patch("/source/{candidate_id}")
def fix_source_record(candidate_id: str, fix: SourceRecordFix):
    updated = source_system.patch(candidate_id, fix.email_address, fix.department_code)
    if not updated:
        return {"error": f"No source record found with candidate_id {candidate_id}"}
    return updated


@router.get("/reconciliation", response_model=ReconciliationOut)
def get_reconciliation():
    source_ids = {r["candidate_id"] for r in source_system.list_records()}
    target_ids = {emp_id.replace("E-", "") for emp_id in target_system.records.keys()}

    matched = source_ids & target_ids
    missing = source_ids - target_ids

    return ReconciliationOut(
        source_total=len(source_ids),
        target_total=len(target_ids),
        matched=len(matched),
        missing_in_target=len(missing),
    )