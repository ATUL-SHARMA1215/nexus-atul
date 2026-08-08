NEXUS — Reliable Work Processing & Monitoring System

Overview

NEXUS is a lightweight work-processing system built around a FastAPI service, SQLite persistence, a worker process, lease-based work claiming, retry/recovery handling, event history, and a browser dashboard.

The implementation focuses on the core requirements of the project:

Durable work acceptance and storage

Duplicate work protection

Work claiming with a lease

Retry, lease-expiry recovery, and Dead Letter handling

Dashboard monitoring and operational visibility

Architecture

Client / Dashboard
        |
        v
     FastAPI
        |
        v
     SQLite
        |
        v
     Worker
        |
        +--> Claim WAITING work
        |
        +--> PROCESSING + lease
        |
        +--> PROCESSED
        |
        +--> Recovery after lease expiry
        |
        +--> DEAD_LETTER after retry limit

Core Workflow

Submit Work
    |
    v
 WAITING
    |
    | worker claims
    v
PROCESSING
    |
    +---- success ----> PROCESSED
    |
    +---- lease expires ----> recovery/retry
                              |
                              +--> WAITING
                              |
                              +--> DEAD_LETTER after retry limit

Main Components

api.py

FastAPI application exposing:

GET /health — service health

POST /work — submit a work item

GET /work — list work items

GET /events — recent event history

GET /dashboard — browser dashboard

Work-operation endpoints used by the dashboard

database.py

SQLite persistence layer responsible for:

Database initialization

Work-item storage

Work lookup

Work claiming

State updates

Lease expiry recovery

Retry/Dead Letter decisions

Event recording

worker.py

Background worker responsible for:

Finding waiting work

Claiming work

Processing work

Marking completed work as PROCESSED

Recovering expired leases

Work States

State

Meaning

WAITING

Work has been accepted and is waiting for a worker

PROCESSING

Work has been claimed and has an active lease

PROCESSED

Work completed successfully

DEAD_LETTER

Retry limit was reached after failed/expired processing

Running the Project

1. Create/activate the virtual environment

Windows PowerShell:

python -m venv .venv
.venv\Scripts\Activate.ps1

2. Install dependencies

pip install fastapi uvicorn pydantic

3. Start the API

From the project directory:

uvicorn api:app --reload --port 8000

4. Open the dashboard

Open:

http://127.0.0.1:8000/dashboard

5. Open Swagger

Open:

http://127.0.0.1:8000/docs

Testing the Core Flow

Create a work item from Swagger or the dashboard.

Example:

{
  "id": "demo-001",
  "work_type": "inventory_update",
  "payload": {
    "sku": "A-700",
    "delta": 10
  }
}

Expected normal flow:

WAITING -> PROCESSING -> PROCESSED

The dashboard displays:

Total work

Waiting work

Processing work

Processed work

Dead Letter count

Work-item details

Attempt counts

Recent events

Event History

The system records important lifecycle events such as:

ACCEPTED

CLAIMED

PROCESSED

Recovery-related events

DEAD_LETTER

This provides an operational history for the work lifecycle.

Duplicate Work

Work IDs are treated as unique. A duplicate submission is rejected rather than creating another work item with the same identity.

Lease and Recovery

When a worker claims work, a lease is assigned.

If the worker does not finish before the lease expires, the recovery logic checks the attempt count:

attempts < maximum
    -> WAITING for another attempt

attempts >= maximum
    -> DEAD_LETTER

Important Demo Note

The normal worker completes work automatically. Therefore, demonstrating the expired-lease/Dead Letter path requires preventing normal successful completion so that lease expiry and recovery can occur.

The Dead Letter state is produced by the recovery/retry logic; it should not be manually inserted into the database for a functional demonstration.

Submission Notes

Do not include the local Python virtual environment in the submission archive.

Recommended exclusions:

.venv/
__pycache__/
*.pyc

The SQLite database may be omitted if the evaluator expects the application to initialize a fresh database on startup.

Project Goal

NEXUS demonstrates a reliable work-processing lifecycle with durable persistence, controlled claiming, leases, retry/recovery behavior, Dead Letter handling, and operational visibility through a dashboard.