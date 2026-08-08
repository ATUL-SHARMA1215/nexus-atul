from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from datetime import datetime, timezone
import json

from database import (
    initialize_database,
    create_work,
    get_work_items,
    get_recent_events,
    get_next_waiting_work,
    claim_work,
    update_work_state,
    recover_expired_work,
)

app = FastAPI(
    title="NEXUS",
    description="Reliable work processing and monitoring system",
    version="1.0.0",
)


class WorkRequest(BaseModel):
    id: str
    work_type: str
    payload: dict


@app.on_event("startup")
def startup():
    initialize_database()


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "NEXUS"
    }


@app.post("/work")
def submit_work(work: WorkRequest):

    created_at = datetime.now(timezone.utc).isoformat()

    try:
        create_work(
            work_id=work.id,
            work_type=work.work_type,
            payload=json.dumps(work.payload),
            created_at=created_at,
        )

    except Exception:
        raise HTTPException(
            status_code=409,
            detail=f"Work item {work.id} already exists"
        )

    return {
        "message": "Work item accepted",
        "id": work.id,
        "state": "WAITING"
    }


@app.get("/work")
def list_work():
    return [dict(row) for row in get_work_items()]

@app.get("/events")
def recent_events():
    rows = get_recent_events()
    return [dict(row) for row in rows]

@app.post("/work/{work_id}/claim")
def claim(work_id: str):
    claim_work(work_id)

    return {
        "message": "Work claimed",
        "id": work_id,
        "state": "PROCESSING",
    }


@app.post("/work/{work_id}/process")
def process(work_id: str):
    update_work_state(work_id, "PROCESSED")

    return {
        "message": "Work processed",
        "id": work_id,
        "state": "PROCESSED",
    }


@app.post("/recover")
def recover():
    recover_expired_work(max_attempts=3)

    return {
        "message": "Expired work recovered"
    }

@app.get("/api/dashboard")
def dashboard_data():
    rows = get_work_items()
    events = get_recent_events(20)

    return {
        "total": len(rows),
        "waiting": sum(1 for r in rows if r["state"] == "WAITING"),
        "processing": sum(1 for r in rows if r["state"] == "PROCESSING"),
        "processed": sum(1 for r in rows if r["state"] == "PROCESSED"),
        "dead_letter": sum(1 for r in rows if r["state"] == "DEAD_LETTER"),

        "items": [
            {
                "id": r["id"],
                "work_type": r["work_type"],
                "state": r["state"],
                "attempts": r["attempts"],
                "created_at": r["created_at"],
            }
            for r in rows
        ],

        "events": [
            {
                "work_id": e["work_id"],
                "event_type": e["event_type"],
                "message": e["message"],
                "created_at": e["created_at"],
            }
            for e in events
        ],
    }

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():

    return """
<!DOCTYPE html>
<html>
<head>

<title>NEXUS Dashboard</title>

<meta name="viewport" content="width=device-width, initial-scale=1">

<style>

body {
    margin: 0;
    padding: 30px;
    font-family: Arial, sans-serif;
    background: #0f172a;
    color: white;
}

h1 {
    margin-bottom: 8px;
}

.subtitle {
    color: #94a3b8;
    margin-bottom: 25px;
}

.cards {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 15px;
    margin-bottom: 25px;
}

.card {
    background: #1e293b;
    padding: 20px;
    border-radius: 12px;
}

.card h3 {
    margin: 0 0 10px;
    color: #cbd5e1;
}

.number {
    font-size: 32px;
    font-weight: bold;
}

.controls {
    background: #1e293b;
    padding: 20px;
    border-radius: 12px;
    margin-bottom: 25px;
}

button {
    border: none;
    padding: 11px 16px;
    margin: 5px;
    border-radius: 8px;
    cursor: pointer;
    font-weight: bold;
}

.primary {
    background: #38bdf8;
    color: #082f49;
}

.success {
    background: #22c55e;
    color: #052e16;
}

.warning {
    background: #facc15;
    color: #422006;
}

.danger {
    background: #f87171;
    color: #450a0a;
}

button:hover {
    opacity: 0.8;
}

input {
    padding: 11px;
    margin: 5px;
    border-radius: 7px;
    border: 1px solid #475569;
    background: #0f172a;
    color: white;
}

table {
    width: 100%;
    border-collapse: collapse;
    background: #1e293b;
    border-radius: 12px;
    overflow: hidden;
}

th, td {
    padding: 13px;
    text-align: left;
    border-bottom: 1px solid #334155;
}

th {
    background: #334155;
}

.action-btn {
    padding: 7px 10px;
    font-size: 12px;
}

#message {
    margin-top: 10px;
    color: #38bdf8;
}

.events {
    margin-top: 30px;
}

.event {
    background: #1e293b;
    padding: 12px;
    margin-bottom: 7px;
    border-radius: 8px;
}

@media(max-width: 900px) {
    .cards {
        grid-template-columns: repeat(2, 1fr);
    }
}

</style>

</head>

<body>

<h1>🚀 NEXUS Dashboard</h1>

<div class="subtitle">
Reliable Work Processing & Monitoring
</div>


<div class="cards">

<div class="card">
<h3>Total</h3>
<div class="number" id="total">0</div>
</div>

<div class="card">
<h3>Waiting</h3>
<div class="number" id="waiting">0</div>
</div>

<div class="card">
<h3>Processing</h3>
<div class="number" id="processing">0</div>
</div>

<div class="card">
<h3>Processed</h3>
<div class="number" id="processed">0</div>
</div>

<div class="card">
<h3>Dead Letter</h3>
<div class="number" id="dead">0</div>
</div>

</div>


<div class="controls">

<h2>Work Controls</h2>

<input id="workId" placeholder="Work ID">

<input id="workType"
       value="inventory_update"
       placeholder="Work Type">

<input id="payload"
       value='{"sku":"A-700","delta":10}'
       placeholder='Payload'>

<br>

<button class="primary" onclick="createWork()">
➕ Create Work
</button>

<button class="warning" onclick="recoverWork()">
♻ Recover Expired
</button>

<button class="primary" onclick="loadData()">
🔄 Refresh
</button>

<div id="message"></div>

</div>


<h2>Work Items</h2>

<table>

<thead>

<tr>
<th>ID</th>
<th>Type</th>
<th>State</th>
<th>Attempts</th>
<th>Created</th>
<th>Actions</th>
</tr>

</thead>

<tbody id="workTable"></tbody>

</table>


<div class="events">

<h2>Recent Events</h2>

<div id="eventList"></div>

</div>


<script>

async function loadData() {

    try {

        const response = await fetch("/work");
        const rows = await response.json();

        document.getElementById("total").innerText = rows.length;

        document.getElementById("waiting").innerText =
            rows.filter(x => x.state === "WAITING").length;

        document.getElementById("processing").innerText =
            rows.filter(x => x.state === "PROCESSING").length;

        document.getElementById("processed").innerText =
            rows.filter(x => x.state === "PROCESSED").length;

        document.getElementById("dead").innerText =
            rows.filter(x => x.state === "DEAD_LETTER").length;


        const table = document.getElementById("workTable");

        table.innerHTML = "";

        rows.forEach(row => {

            let actions = "";

            if (row.state === "WAITING") {

                actions += `
                    <button
                        class="action-btn warning"
                        onclick="claimWork('${row.id}')">
                        Claim
                    </button>
                `;

            }

            if (row.state === "PROCESSING") {

                actions += `
                    <button
                        class="action-btn success"
                        onclick="processWork('${row.id}')">
                        Process
                    </button>
                `;

            }

            table.innerHTML += `

                <tr>

                    <td>${row.id}</td>

                    <td>${row.work_type}</td>

                    <td>${row.state}</td>

                    <td>${row.attempts}</td>

                    <td>${row.created_at}</td>

                    <td>${actions}</td>

                </tr>

            `;

        });


        await loadEvents();

    }

    catch(error) {

        showMessage("Failed to load dashboard: " + error);

    }

}


async function createWork() {

    const id =
        document.getElementById("workId").value.trim();

    const workType =
        document.getElementById("workType").value.trim();

    const payloadText =
        document.getElementById("payload").value.trim();


    if (!id) {

        showMessage("Enter a Work ID.");

        return;

    }


    let payload;

    try {

        payload = JSON.parse(payloadText);

    }

    catch {

        showMessage("Payload must be valid JSON.");

        return;

    }


    const response = await fetch("/work", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({

            id: id,

            work_type: workType,

            payload: payload

        })

    });


    const data = await response.json();

    showMessage(data.message || data.detail);

    await loadData();

}


async function claimWork(id) {

    const response =
        await fetch(`/work/${id}/claim`, {
            method: "POST"
        });

    const data = await response.json();

    showMessage(data.message || data.detail);

    await loadData();

}


async function processWork(id) {

    const response =
        await fetch(`/work/${id}/process`, {
            method: "POST"
        });

    const data = await response.json();

    showMessage(data.message || data.detail);

    await loadData();

}


async function recoverWork() {

    const response =
        await fetch("/recover", {
            method: "POST"
        });

    const data = await response.json();

    showMessage(data.message || data.detail);

    await loadData();

}


async function loadEvents() {

    const response = await fetch("/events");

    const events = await response.json();

    const container =
        document.getElementById("eventList");

    container.innerHTML = "";

    events.forEach(event => {

        container.innerHTML += `

            <div class="event">

                <b>${event.event_type}</b>

                — ${event.message}

                <small>
                    ${event.created_at}
                </small>

            </div>

        `;

    });

}


function showMessage(message) {

    document.getElementById("message").innerText = message;

}


loadData();

setInterval(loadData, 3000);

</script>


</body>
</html>
"""

