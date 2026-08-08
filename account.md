# 👤 NEXUS — Account & Submission Information

## 🚀 Project

**NEXUS — Reliable Work Processing & Monitoring System**

NEXUS is a reliable work-processing and monitoring system built to demonstrate durable work acceptance, duplicate protection, worker claiming, lease-based recovery, bounded retries, Dead Letter handling, event history, and operational monitoring.

---

# 📌 Project Information

| Field | Details |
|---|---|
| **Project Name** | NEXUS |
| **Project Type** | Reliable Work Processing & Monitoring System |
| **Backend** | Python + FastAPI |
| **Database** | SQLite |
| **Processing Model** | Worker-based processing |
| **Monitoring** | Web Dashboard |
| **API Documentation** | FastAPI Swagger / OpenAPI |
| **Primary Reliability Model** | Claim + Lease + Recovery + Retry |
| **Terminal Failure State** | `DEAD_LETTER` |

---

# 🎯 Core Requirements Implemented

The implementation focuses on the core reliability requirements:

### 💾 Durable Acceptance

Work submitted to NEXUS is stored persistently in SQLite.

### 🛡️ Duplicate Protection

A unique work ID prevents the same logical work item from being inserted multiple times.

### 🔒 Claim + Lease

Workers claim waiting work and receive a time-limited lease.

### ♻️ Recovery + Retry

When a processing lease expires, the system can recover the work and make it available for another attempt.

### ☠️ Dead Letter

When the retry limit is reached, the work moves to:

```text
DEAD_LETTER
🧾 Event History

Important work lifecycle events are recorded for traceability and operational visibility.

📊 Dashboard

The dashboard provides visibility into work state, attempts, and processing activity.

🔄 Work Lifecycle
ACCEPTED
    ↓
WAITING
    ↓
PROCESSING
    ↓
 ┌───────────────┐
 │               │
 ▼               ▼
SUCCESS       LEASE EXPIRES
 │               │
 ▼               ▼
PROCESSED     RECOVERY
                 │
          ┌──────┴──────┐
          │             │
      Retry OK      Retry Limit
          │             │
          ▼             ▼
       WAITING     DEAD_LETTER
🧠 Key Reliability Concepts
1. Durable Work

The system stores accepted work in SQLite instead of keeping it only in application memory.

2. Controlled Processing

Only work in the appropriate waiting state can be claimed by the worker.

3. Lease-Based Ownership

A worker receives a temporary lease while processing work.

4. Worker Failure Recovery

If the worker disappears and the lease expires, the work can be recovered.

5. Bounded Retries

The system limits the number of processing attempts.

6. Dead Letter State

Work that repeatedly fails to complete can be moved to DEAD_LETTER.

7. Observability

Work events provide a history of important lifecycle transitions.

📊 Dashboard

The NEXUS dashboard provides operational visibility into:

Total work
Waiting work
Processing work
Successfully processed work
Dead Letter work
Work IDs
Work types
Attempt counts
Work timestamps
Lifecycle activity

Dashboard:

http://127.0.0.1:8000/dashboard
📖 API / Swagger

FastAPI Swagger documentation is available at:

http://127.0.0.1:8000/docs

The API can be used to inspect and test the implemented endpoints.

🛠️ Technology Stack
Python
FastAPI
Uvicorn
SQLite
Pydantic
HTML / CSS / JavaScript
📁 Main Project Components
NEXUS-ATUL/
│
├── api.py
│   └── API endpoints and dashboard
│
├── database.py
│   └── Persistence, state management,
│       claiming, leases, recovery,
│       retries and event history
│
├── worker.py
│   └── Background work processor
│
├── main.py
│   └── Database/application initialization
│
├── dashboard.html
│   └── Dashboard interface
│
├── README.md
│   └── Project documentation
│
└── account.md
    └── Account and submission information
▶️ Run Instructions

Open PowerShell in the project directory:

cd "C:\Users\Atul sharma\Desktop\NEXUS-ATUL"

Activate the virtual environment:

.venv\Scripts\Activate.ps1

Start the FastAPI server:

uvicorn api:app --reload

Open:

Dashboard
http://127.0.0.1:8000/dashboard
Swagger
http://127.0.0.1:8000/docs
Health Check
http://127.0.0.1:8000/health
🧪 Demonstration Flow

A normal successful work flow is:

Submit Work
     ↓
Accepted
     ↓
WAITING
     ↓
Worker Claims
     ↓
PROCESSING
     ↓
PROCESSED

A recovery flow is:

WAITING
   ↓
PROCESSING
   ↓
Worker/lease failure
   ↓
Lease Expired
   ↓
Recovery
   ↓
WAITING
   ↓
Retry

A terminal failure flow is:

PROCESSING
     ↓
Lease expires
     ↓
Recovery
     ↓
Retry
     ↓
Repeated failure
     ↓
DEAD_LETTER
🔐 Reliability Features

The project demonstrates:

✅ Durable persistence
✅ Duplicate protection
✅ Work claiming
✅ Lease management
✅ Worker failure recovery
✅ Retry handling
✅ Bounded retries
✅ Dead Letter handling
✅ Event history
✅ Dashboard monitoring
✅ Swagger API documentation
📌 Submission Notes

Before submission, verify that:

☑ API starts successfully
☑ /health responds successfully
☑ /docs opens successfully
☑ Work can be submitted
☑ Duplicate work is rejected
☑ Worker can claim work
☑ Work can enter PROCESSING
☑ Successful work becomes PROCESSED
☑ Lease recovery works
☑ Retry limit is enforced
☑ DEAD_LETTER state is implemented
☑ Events are recorded
☑ Dashboard displays work information
☑ README.md is included
☑ account.md is included

Do not commit local/generated files:

.venv/
__pycache__/
*.pyc
nexus.db
🎯 Project Summary

NEXUS demonstrates reliable work processing through:

DURABLE ACCEPTANCE
        +
DUPLICATE PROTECTION
        +
CLAIM + LEASE
        +
RECOVERY + RETRY
        +
DEAD LETTER
        +
EVENT HISTORY
        +
DASHBOARD MONITORING

NEXUS makes work processing observable, recoverable, and bounded instead of relying on fire-and-forget execution.

🏆 NEXUS
Reliable Work Processing & Monitoring System

Python • FastAPI • SQLite • Worker Processing

Core Focus:
Durability • Duplicate Protection • Claim + Lease • Recovery • Retry • Dead Letter • Observability