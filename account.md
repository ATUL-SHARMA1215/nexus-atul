NEXUS — Account / Submission Notes

Project

NEXUS — Reliable Work Processing & Monitoring System

Purpose

This project implements a reliable work-processing service with durable storage, worker-based processing, lease handling, retry/recovery behavior, Dead Letter handling, event history, and a browser dashboard.

Core Requirements Covered

1. Durable Work Acceptance

Work submitted through the API is stored in SQLite and starts in the WAITING state.

2. Duplicate Work Protection

Work IDs are unique. Duplicate submissions are rejected rather than creating duplicate work records.

3. Work Claiming and Lease

A worker claims waiting work and moves it to PROCESSING. The claim records an attempt and establishes a lease timeout.

4. Retry / Recovery / Dead Letter

Expired processing leases are recovered. Work is returned to WAITING while retry capacity remains. Once the retry limit is reached, the work is moved to DEAD_LETTER.

5. Dashboard / Observability

The dashboard provides visibility into:

Total work

Waiting work

Processing work

Processed work

Dead Letter count

Work items

Attempts

Recent lifecycle events

Demonstrated Normal Lifecycle

ACCEPTED
   ↓
WAITING
   ↓
CLAIMED
   ↓
PROCESSING
   ↓
PROCESSED

Recovery Lifecycle

PROCESSING
   ↓
Lease expires
   ↓
Recovery
   ↓
WAITING (retry available)
   OR
DEAD_LETTER (retry limit reached)

Technologies

Python

FastAPI

Uvicorn

SQLite

Pydantic

HTML/CSS/JavaScript dashboard

How to Run

.venv\Scripts\Activate.ps1
uvicorn api:app --reload --port 8000

Dashboard:

http://127.0.0.1:8000/dashboard

Swagger:

http://127.0.0.1:8000/docs

Submission Status

The core implementation is complete for the primary NEXUS workflow.

The normal successful processing path has been demonstrated through the dashboard and event history.

The Dead Letter behavior is implemented in the recovery/retry logic. A live Dead Letter demonstration requires allowing a processing lease to expire repeatedly rather than allowing the normal worker to complete the work successfully.

Submission Checklist
FastAPI service
SQLite persistence
Work submission
Duplicate protection
Worker claiming
Lease handling
Retry/recovery logic
Dead Letter logic
Event history
Dashboard
Swagger/OpenAPI