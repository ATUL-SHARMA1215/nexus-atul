import sqlite3
from datetime import datetime, timezone


DB_NAME = "nexus.db"


def get_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS work_items (
            id TEXT PRIMARY KEY,
            work_type TEXT NOT NULL,
            payload TEXT NOT NULL,
            state TEXT NOT NULL,
            attempts INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            lease_until TEXT
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS work_events (
            id TEXT PRIMARY KEY AUTOINCREMENT,
            work_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    columns = connection.execute(
        "PRAGMA table_info(work_items)"
    ).fetchall()

    column_names = [column["name"] for column in columns]

    if "lease_until" not in column_names:
        connection.execute(
            "ALTER TABLE work_items ADD COLUMN lease_until TEXT"
        )

    connection.commit()
    connection.close()


def _record_event(connection, work_id, event_type, message):
    connection.execute(
        """
        INSERT INTO work_events (
            work_id,
            event_type,
            message,
            created_at
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            work_id,
            event_type,
            message,
            datetime.now(timezone.utc).isoformat(),
        ),
    )


def _record_event(connection, work_id, event_type, message):
    connection.execute(
        """
        INSERT INTO work_events (
            work_id,
            event_type,
            message,
            created_at
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            work_id,
            event_type,
            message,
            datetime.now(timezone.utc).isoformat(),
        ),
    )


def create_work(work_id, work_type, payload, created_at):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO work_items (
                id,
                work_type,
                payload,
                state,
                attempts,
                created_at,
                updated_at,
                lease_until
            )
            VALUES (?, ?, ?, 'WAITING', 0, ?, ?, NULL)
            """,
            (
                work_id,
                work_type,
                payload,
                created_at,
                created_at,
            ),
        )

        _record_event(
            connection,
            work_id,
            "ACCEPTED",
            "Work accepted and durably stored",
        )

        connection.commit()

    except sqlite3.IntegrityError:
        connection.rollback()

        # Record that the same work ID was submitted again.
        _record_duplicate_event(
            work_id,
            "Duplicate work submission detected; existing work preserved",
        )

        connection.close()

        raise

    connection.close()


def _record_duplicate_event(work_id, message):
    connection = get_connection()

    existing = connection.execute(
        """
        SELECT id
        FROM work_items
        WHERE id = ?
        """,
        (work_id,),
    ).fetchone()

    if existing is not None:
        _record_event(
            connection,
            work_id,
            "DUPLICATE",
            message,
        )

    connection.commit()
    connection.close()


def work_exists(work_id):
    connection = get_connection()

    row = connection.execute(
        """
        SELECT id
        FROM work_items
        WHERE id = ?
        """,
        (work_id,),
    ).fetchone()

    connection.close()

    return row is not None


def get_work_items():
    connection = get_connection()

    rows = connection.execute(
        """
        SELECT *
        FROM work_items
        ORDER BY created_at
        """
    ).fetchall()

    connection.close()

    return rows


def get_next_waiting_work():
    connection = get_connection()

    row = connection.execute(
        """
        SELECT *
        FROM work_items
        WHERE state = 'WAITING'
        ORDER BY created_at
        LIMIT 1
        """
    ).fetchone()

    connection.close()

    return row


def claim_work(work_id, lease_seconds=10):
    connection = get_connection()

    now = datetime.now(timezone.utc)

    lease_until_timestamp = (
        now.timestamp() + lease_seconds
    )

    lease_until = datetime.fromtimestamp(
        lease_until_timestamp,
        timezone.utc,
    ).isoformat()

    cursor = connection.execute(
        """
        UPDATE work_items
        SET
            state = 'PROCESSING',
            attempts = attempts + 1,
            updated_at = ?,
            lease_until = ?
        WHERE id = ?
          AND state = 'WAITING'
        """,
        (
            now.isoformat(),
            lease_until,
            work_id,
        ),
    )

    if cursor.rowcount > 0:
        _record_event(
            connection,
            work_id,
            "CLAIMED",
            f"Worker claimed work; lease granted for {lease_seconds}s",
        )

    connection.commit()
    connection.close()

def update_work_state(work_id, state):
    connection = get_connection()

    timestamp = now_utc()

    connection.execute(
        """
        UPDATE work_items
        SET
            state = ?,
            updated_at = ?,
            lease_until = NULL
        WHERE id = ?
        """,
        (
            state,
            timestamp,
            work_id,
        ),
    )

    if state == "PROCESSED":
        _record_event(
            connection,
            work_id,
            "PROCESSED",
            "Worker completed work successfully",
        )

    elif state == "DEAD_LETTER":
        _record_event(
            connection,
            work_id,
            "DEAD_LETTER",
            "Retry limit reached; work permanently stopped",
        )

    connection.commit()
    connection.close()


def recover_expired_work(max_attempts=3):
    connection = get_connection()

    now = now_utc()

    expired_rows = connection.execute(
        """
        SELECT id, attempts
        FROM work_items
        WHERE state = 'PROCESSING'
          AND lease_until IS NOT NULL
          AND lease_until < ?
        """,
        (now,),
    ).fetchall()

    for row in expired_rows:

        work_id = row["id"]
        attempts = row["attempts"]

        if attempts >= max_attempts:

            new_state = "DEAD_LETTER"

            message = (
                f"Lease expired; retry limit reached "
                f"({attempts}/{max_attempts})"
            )

            event_type = "DEAD_LETTER"

        else:

            new_state = "WAITING"

            message = (
                f"Lease expired; scheduling retry "
                f"({attempts}/{max_attempts})"
            )

            event_type = "RECOVERED"

        connection.execute(
            """
            UPDATE work_items
            SET
                state = ?,
                lease_until = NULL,
                updated_at = ?
            WHERE id = ?
            """,
            (
                new_state,
                now,
                work_id,
            ),
        )

        _record_event(
            connection,
            work_id,
            event_type,
            message,
        )

    connection.commit()
    connection.close()


def get_recent_events(limit=50):
    connection = get_connection()

    rows = connection.execute(
        """
        SELECT *
        FROM work_events
        ORDER BY created_at DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()

    connection.close()

    return rows


def get_work_events(work_id):
    connection = get_connection()

    rows = connection.execute(
        """
        SELECT *
        FROM work_events
        WHERE work_id = ?
        ORDER BY created_at ASC
        """,
        (work_id,),
    ).fetchall()

    connection.close()

    return rows