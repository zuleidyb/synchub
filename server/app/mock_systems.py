"""
Simulates two independent systems with DIFFERENT data shapes - exactly
the kind of mismatch you run into integrating, say, a CRM with an ERP:

  SOURCE ("TalentCRM"):  candidate_id, full_name, email_address,
                         employment_status ("Active"/"Terminated"/"OnLeave"),
                         department_code ("ENG", "SAL", "OPS")

  TARGET ("WorkforceERP"): employeeId, name, email,
                           status ("A"/"T"/"L"),
                           dept (full department NAME, not code)

The integration/ETL layer (etl.py) is responsible for translating
between these two shapes - field renaming, enum translation, and code
lookup - which is the realistic "T" (transform) in ETL.

Everything here lives in memory (plain Python dicts/lists) rather than
a real database, since these are meant to represent EXTERNAL systems
we don't own - only our own job/record tracking (models.py) is
persisted to SQLite.
"""

DEPARTMENT_MAP = {
    "ENG": "Engineering",
    "SAL": "Sales",
    "OPS": "Operations",
    "HR": "Human Resources",
}

STATUS_MAP = {
    "Active": "A",
    "Terminated": "T",
    "OnLeave": "L",
}


def _seed_source_records():
    return [
        {"candidate_id": "C1001", "full_name": "Jane Doe", "email_address": "jane.doe@example.com", "employment_status": "Active", "department_code": "ENG"},
        {"candidate_id": "C1002", "full_name": "Marcus Lee", "email_address": "marcus.lee@example.com", "employment_status": "Active", "department_code": "SAL"},
        {"candidate_id": "C1003", "full_name": "Priya Patel", "email_address": "priya.patel@example.com", "employment_status": "OnLeave", "department_code": "OPS"},
        {"candidate_id": "C1004", "full_name": "Tom Nguyen", "email_address": "tom.nguyen@example.com", "employment_status": "Active", "department_code": "ENG"},
        {"candidate_id": "C1005", "full_name": "Sara Kim", "email_address": "sara.kim@example.com", "employment_status": "Terminated", "department_code": "HR"},
        {"candidate_id": "C1006", "full_name": "Diego Alvarez", "email_address": "diego.alvarez@example.com", "employment_status": "Active", "department_code": "SAL"},
        {"candidate_id": "C1007", "full_name": "Amara Okafor", "email_address": "amara.okafor@example.com", "employment_status": "Active", "department_code": "OPS"},
        {"candidate_id": "C1008", "full_name": "Liam Chen", "email_address": "liam.chen@example.com", "employment_status": "OnLeave", "department_code": "ENG"},
        {"candidate_id": "C1009", "full_name": "No Email User", "email_address": "", "employment_status": "Active", "department_code": "SAL"},
        {"candidate_id": "C1010", "full_name": "Bad Dept User", "email_address": "bad.dept@example.com", "employment_status": "Active", "department_code": "XX"},
        {"candidate_id": "C1011", "full_name": "Flaky Downstream User", "email_address": "flaky.user@example.com", "employment_status": "Active", "department_code": "OPS"},
    ]


class SourceSystem:
    def __init__(self):
        self.records = _seed_source_records()

    def list_records(self):
        return self.records

    def get(self, candidate_id: str):
        return next((r for r in self.records if r["candidate_id"] == candidate_id), None)

    def patch(self, candidate_id: str, email_address: str | None, department_code: str | None):
        record = self.get(candidate_id)
        if not record:
            return None
        if email_address is not None:
            record["email_address"] = email_address
        if department_code is not None:
            record["department_code"] = department_code
        return record

    def reset(self):
        self.records = _seed_source_records()


class TargetSystem:
    def __init__(self):
        self.records: dict[str, dict] = {}
        self._attempt_counts: dict[str, int] = {}

    def push(self, employee_id: str, payload: dict):
        attempts = self._attempt_counts.get(employee_id, 0) + 1
        self._attempt_counts[employee_id] = attempts

        if employee_id == "E-C1011" and attempts == 1:
            raise ConnectionError("Simulated transient failure: downstream system unavailable")

        self.records[employee_id] = payload
        return payload

    def list_records(self):
        return list(self.records.values())

    def reset(self):
        self.records = {}
        self._attempt_counts = {}


source_system = SourceSystem()
target_system = TargetSystem()