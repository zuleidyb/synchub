# SyncHub

![SyncHub dashboard showing job detail with three failure types](./screenshots/dashboard.png)

A small integration/ETL monitoring platform that simulates syncing data between two systems with mismatched schemas — the same category of problem as integrating a CRM with an ERP, or a VMS with a partner system.

Built with a **Python (FastAPI) backend** doing the actual extract/transform/load work, and a **React dashboard** for monitoring job runs, drilling into failures, and retrying failed records.

## The scenario

- **Source system ("TalentCRM")**: candidate records with fields like `employment_status` (`Active`/`Terminated`/`OnLeave`) and a short `department_code` (`ENG`, `SAL`, `OPS`).
- **Target system ("WorkforceERP")**: expects a completely different shape — renamed fields, single-letter status codes (`A`/`T`/`L`), and full department names instead of codes.
- The **sync job** extracts from the source, transforms field names/values to match the target's schema, and loads into the target — logging the outcome of every individual record, not just a pass/fail for the whole batch.

The seed data deliberately includes three realistic failure modes:
1. **A missing required field** (no email address) — a data-quality/validation failure
2. **An unrecognized reference code** (a department code with no mapping) — a schema-mismatch failure
3. **A simulated transient failure** on one record's first load attempt — mimicking a flaky downstream dependency that a retry alone resolves

## Features

- **Batch sync jobs** with per-record success/failure tracking, not just an overall job status
- **Retry failed records** without re-running records that already succeeded
- **Inline data correction** — fix a bad source record (missing email, invalid department code) directly from the dashboard, then retry
- **Reconciliation view** — compares record counts between source and target to catch silent data loss
- **Job history** with drill-down into exactly which records failed and why

## Tech Stack

**Backend:** Python, FastAPI, SQLAlchemy, SQLite, Pydantic
**Frontend:** React, Vite

## Getting Started

### 1. Backend

    cd server
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload --port 8000

The API runs at http://localhost:8000. Interactive API docs are available at http://localhost:8000/docs.

### 2. Frontend

In a separate terminal:

    cd client
    npm install
    npm run dev

Open http://localhost:5173.

### 3. Try it out

1. Click "Trigger Sync" — you will see a job run with 8 successes and 3 failures
2. Click the job row to see per-record detail, including the specific failure reason for each
3. For the two data-quality failures, use the inline fix form to correct the source data, then click "Retry Failed Records"
4. For the transient failure, just click retry directly — no data needs to change, since it succeeds on the second attempt
5. Check the Reconciliation panel before and after to see the counts converge

## How it works

**Per-record tracking, not batch-level pass/fail.** Every record processed in a job gets its own row with its own status and, if it failed, a specific reason. A batch of 11 records with 3 bad ones does not fail the other 8, and investigating an issue means reading a specific reason instead of guessing.

**Distinguishing failure types.** The ETL layer separates validation/mapping failures (bad or missing data, which will not succeed on retry until the data is fixed) from transient failures (simulating a flaky downstream call, which is likely to succeed on retry with no changes at all). Treating these the same way would either retry-loop forever on bad data, or give up too early on a recoverable hiccup.

**Idempotent retries.** Retrying updates the existing record's row in place (incrementing its attempt count) instead of creating a duplicate entry, so a job's record list always reflects the current, correct state rather than a growing pile of retry attempts.

## What I'd build next

- Automated email/Slack alerting when a job's failure rate crosses a threshold
- A real scheduler (APScheduler or a cron trigger) to run syncs automatically instead of only on-demand
- Persisting the mock systems' data instead of resetting on server restart
- An audit log of which user applied which data fix, for change traceability
