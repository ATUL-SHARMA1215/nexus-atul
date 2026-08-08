# 🚀 NEXUS
## Reliable Work Processing & Monitoring System

> **A reliable work-processing and monitoring system built with Python, FastAPI, SQLite, and a worker-based processing model.**

NEXUS provides a reliable lifecycle for work items — from **durable acceptance** and **controlled worker claiming** to **lease-based recovery, bounded retries, Dead Letter handling, event history, and operational monitoring**.

---

## 🎯 Project Goal

NEXUS is designed to solve a core reliability problem:

> **How can work be accepted safely, processed reliably, recovered when a worker disappears, prevented from retrying forever, and monitored by an operator?**

The system uses:

- **FastAPI** for the API layer
- **SQLite** for durable persistence
- **Workers** for background processing
- **Leases** to detect abandoned processing
- **Retry limits** to prevent infinite retries
- **Dead Letter state** for permanently failed work
- **Event history** for traceability
- **Dashboard** for operational visibility

---

# ✨ Core Requirements Covered

| Core Requirement | NEXUS Implementation |
|---|---|
| 💾 **Durable Work Acceptance** | Work is persisted in SQLite before being accepted |
| 🛡️ **Duplicate Protection** | Unique work IDs prevent duplicate work items |
| 🔒 **Claim + Lease** | Workers claim waiting work and receive a time-limited lease |
| ♻️ **Recovery + Retry** | Expired leases cause work to be recovered and retried |
| ☠️ **Dead Letter** | Work reaching the retry limit becomes `DEAD_LETTER` |
| 🧾 **Observability** | Work events record important lifecycle transitions |
| 📊 **Dashboard** | Operators can monitor work states and attempts |

---

# 🏗️ System Architecture

```text
                         ┌─────────────────────┐
                         │       USER          │
                         │ Dashboard / Swagger │
                         └──────────┬──────────┘
                                    │
                                    │ HTTP
                                    ▼
                         ┌─────────────────────┐
                         │       FASTAPI       │
                         │      API Layer      │
                         └──────────┬──────────┘
                                    │
                                    ▼
                    ┌──────────────────────────────┐
                    │            SQLITE            │
                    │                              │
                    │  ┌────────────┐ ┌─────────┐ │
                    │  │ work_items │ │ events  │ │
                    │  └────────────┘ └─────────┘ │
                    └──────────────┬───────────────┘
                                   ▲
                                   │
                              claim / process
                              recover / retry
                                   │
                         ┌─────────┴─────────┐
                         │      WORKER       │
                         │ Reliable Processor │
                         └────────────────────┘
🔄 Work Lifecycle
              ┌─────────────┐
              │   ACCEPTED  │
              └──────┬──────┘
                     │
                     ▼
              ┌─────────────┐
              │   WAITING   │
              └──────┬──────┘
                     │
                     │ Worker claims
                     ▼
              ┌─────────────┐
              │ PROCESSING  │
              │   + LEASE   │
              └──────┬──────┘
                     │
              ┌──────┴───────┐
              │              │
           SUCCESS       LEASE EXPIRES
              │              │
              ▼              ▼
       ┌─────────────┐  ┌─────────────┐
       │  PROCESSED  │  │  RECOVERY   │
       └─────────────┘  └──────┬──────┘
                               │
                        Retry available?
                           /       \
                         YES        NO
                          │          │
                          ▼          ▼
                     ┌────────┐ ┌──────────────┐
                     │ WAITING│ │ DEAD_LETTER  │
                     └────────┘ └──────────────┘
🧠 Reliability Model
1. 💾 Durable Acceptance

When a client submits work, NEXUS stores the work item in SQLite.

The initial state is:

WAITING

The work is therefore persisted rather than existing only inside the API request.

2. 🛡️ Duplicate Protection

Every work item has a unique identity.

The database prevents the same work ID from being inserted multiple times.

Example:

First submission:
job-001 → ACCEPTED ✅

Second submission:
job-001 → DUPLICATE / CONFLICT ❌

This protects against duplicate work when a client retries a request.

3. 🔒 Claim + Lease

The worker selects waiting work and claims it.

The state changes:

WAITING
   ↓
PROCESSING

During claiming:

attempts is incremented
updated_at is updated
lease_until is assigned
a claim event can be recorded

The lease provides a time limit for the worker's ownership of the work.

⏱️ Why the Lease Matters

If a worker disappears during processing:

PROCESSING
     ↓
Worker disappears
     ↓
Lease expires
     ↓
Recovery detects expired work
     ↓
Retry

Without a lease, work could remain stuck in PROCESSING.

With a lease, the system can recover it.

♻️ Retry & Recovery

NEXUS checks for processing work whose lease has expired.

The recovery logic checks the number of attempts.

                  LEASE EXPIRES
                        │
                        ▼
                RECOVERY CHECK
                        │
             ┌──────────┴──────────┐
             │                     │
      Attempts < limit       Attempts >= limit
             │                     │
             ▼                     ▼
          WAITING             DEAD_LETTER
             │
             ▼
       Worker retries

Recovered work can be picked up again by a worker.

Recovery events are recorded so the lifecycle can be inspected later.

☠️ Dead Letter Handling

NEXUS prevents endless retries.

When processing work repeatedly loses its lease and reaches the configured retry limit, it transitions to:

DEAD_LETTER

DEAD_LETTER represents a terminal state for work that has exhausted the allowed retry attempts.

Example:

Attempt 1
PROCESSING
   ↓
Lease expires
   ↓
WAITING

Attempt 2
PROCESSING
   ↓
Lease expires
   ↓
WAITING

Attempt 3
PROCESSING
   ↓
Lease expires
   ↓
DEAD_LETTER

Note: A normal worker execution completes successfully. A Dead Letter demonstration requires allowing processing leases to expire repeatedly so that the recovery logic can reach the retry limit.

🧾 Event History & Observability

NEXUS maintains work lifecycle events separately from the current work state.

Important events can include:

ACCEPTED
CLAIMED
RECOVERED
PROCESSED
DEAD_LETTER

The current state answers:

What is happening to the work now?

The event history answers:

What happened to the work previously?

This makes the system easier to monitor and troubleshoot.

📊 Dashboard

NEXUS includes a monitoring dashboard for operational visibility.

The dashboard can show:

Summary Metrics
🟦 Total Work
🟨 Waiting
🟧 Processing
🟩 Processed
🟥 Dead Letter
Work Details
Work ID
Work Type
Current State
Attempt Count
Created Time
Updated Time
Operational Visibility

The dashboard allows an operator to quickly understand:

How much work exists?
        ↓
How much is waiting?
        ↓
How much is processing?
        ↓
How much completed?
        ↓
How much entered Dead Letter?
📡 API Endpoints
Health Check
GET /health

Example response:

{
  "status": "healthy",
  "service": "NEXUS"
}
Submit Work
POST /work

Example request:

{
  "id": "demo-001",
  "work_type": "inventory_update",
  "payload": {
    "sku": "A-700",
    "delta": 10
  }
}

Expected initial state:

WAITING
Get Work Items
GET /work

Returns stored work items and their current states.

Recent Events
GET /events

Returns recent lifecycle events.

Dashboard
GET /dashboard

Open:

http://127.0.0.1:8000/dashboard
Swagger / OpenAPI

FastAPI provides interactive API documentation.

Open:

http://127.0.0.1:8000/docs

Swagger can be used to:

inspect endpoints
view request models
submit test requests
inspect API responses
demonstrate the API during evaluation
🗄️ Database Design
work_items
Column	Purpose
id	Unique work identity
work_type	Type of work
payload	Work payload
state	Current lifecycle state
attempts	Number of processing attempts
created_at	Creation timestamp
updated_at	Last update timestamp
lease_until	Worker lease expiration
work_events
Column	Purpose
work_id	Related work item
event_type	Event type
message	Event description
created_at	Event timestamp
🧩 Project Structure
NEXUS-ATUL/
│
├── api.py
│   └── FastAPI application and API endpoints
│
├── database.py
│   └── SQLite persistence
│   └── Work state management
│   └── Claiming and leases
│   └── Recovery and retry logic
│   └── Event history
│
├── worker.py
│   └── Work processing worker
│
├── main.py
│   └── Application/database initialization
│
├── dashboard.html
│   └── Dashboard interface
│
├── README.md
│   └── Project documentation
│
└── account.md
    └── Submission/account information
⚙️ Technology Stack
Technology	Purpose
Python	Core application logic
FastAPI	REST API
Uvicorn	Application server
SQLite	Durable persistence
Pydantic	Request validation
HTML / CSS / JavaScript	Dashboard
▶️ How to Run
1. Open the project directory
cd "C:\Users\Atul sharma\Desktop\NEXUS-ATUL"
2. Activate the virtual environment
.venv\Scripts\Activate.ps1
3. Start FastAPI
uvicorn api:app --reload

Expected output:

Uvicorn running on http://127.0.0.1:8000
🌐 Open the Application
Dashboard
http://127.0.0.1:8000/dashboard
Swagger
http://127.0.0.1:8000/docs
Health
http://127.0.0.1:8000/health
👷 Running the Worker

In a second PowerShell terminal:

cd "C:\Users\Atul sharma\Desktop\NEXUS-ATUL"
.venv\Scripts\Activate.ps1
python worker.py

The worker will:

Check for expired work
Find waiting work
Claim work
Process work
Mark successful work as PROCESSED
Continue looking for more work
🧪 Example Work Flow

Submit a work item:

{
  "id": "job-001",
  "work_type": "inventory_update",
  "payload": {
    "sku": "A-100",
    "delta": 10
  }
}

The expected lifecycle is:

ACCEPTED
   ↓
WAITING
   ↓
CLAIMED
   ↓
PROCESSING
   ↓
PROCESSED

For a failed/abandoned worker scenario:

ACCEPTED
   ↓
WAITING
   ↓
PROCESSING
   ↓
LEASE EXPIRES
   ↓
RECOVERY
   ↓
WAITING
   ↓
PROCESSING
   ↓
...
   ↓
DEAD_LETTER
🔐 Reliability Guarantees

NEXUS demonstrates the following reliability properties:

✅ Durable Acceptance

Accepted work is persisted in SQLite.

✅ Duplicate Protection

Duplicate work IDs are rejected.

✅ Controlled Claiming

Workers claim work from the WAITING state.

✅ Lease-Based Processing

Processing work has a bounded lease lifetime.

✅ Recovery

Expired work can return to the retry path.

✅ Bounded Retry

The retry count is limited.

✅ Dead Letter

Repeatedly unsuccessful work can reach DEAD_LETTER.

✅ Event History

Important lifecycle events are recorded.

✅ Monitoring

The dashboard provides operational visibility.

🎯 End-to-End Reliability Flow
                 CLIENT
                    │
                    │ POST /work
                    ▼
            ┌───────────────┐
            │ DURABLE STORE │
            └───────┬───────┘
                    │
                    ▼
                WAITING
                    │
                    │ Worker claims
                    ▼
               PROCESSING
                    │
             ┌──────┴──────┐
             │             │
          Success       Failure
             │             │
             ▼             ▼
         PROCESSED     LEASE EXPIRES
                           │
                           ▼
                        RECOVERY
                           │
                    ┌──────┴──────┐
                    │             │
                Retry OK      Retry Limit
                    │             │
                    ▼             ▼
                 WAITING     DEAD_LETTER
🚀 Future Improvements

For a larger production deployment, NEXUS could be extended with:

PostgreSQL
Multiple worker processes
Multiple worker nodes
Stronger transactional claiming
Authentication and authorization
Structured logging
Metrics and alerting
Automated unit tests
Integration tests
Docker deployment
CI/CD
Production frontend
Cloud deployment

These are future improvements beyond the current core implementation.

📌 Submission Checklist

Before submitting the project, verify:

☑ FastAPI starts successfully
☑ /health works
☑ /docs works
☑ /work accepts work
☑ Duplicate work is rejected
☑ Worker can claim work
☑ Work moves to PROCESSING
☑ Successful work becomes PROCESSED
☑ Lease expiration can trigger recovery
☑ Retry attempts are bounded
☑ Dead Letter logic exists
☑ Event history is recorded
☑ Dashboard displays work state
☑ README.md is included
☑ account.md is included

Do not commit local/generated files such as:

.venv/
__pycache__/
*.pyc
nexus.db
🏆 NEXUS
Reliable Work Processing & Monitoring System

Durability • Duplicate Protection • Claim + Lease • Recovery • Retry • Dead Letter • Observability

NEXUS makes work processing observable, recoverable, and bounded instead of relying on fire-and-forget execution.

👨‍💻 Project

NEXUS — Reliable Work Processing & Monitoring System

Built with Python • FastAPI • SQLite • Worker Processing