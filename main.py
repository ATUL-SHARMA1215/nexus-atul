from datetime import datetime, timezone
from database import (
    initialize_database, create_work, get_work_items
    )


def main():
    print("NEXUS is starting...")

    initialize_database()

    print("Database initialized.")

    # We will only create job-001 if it doesn't already exist.
    try:
        create_work(
            work_id="job-006",
            work_type="inventory_update",
            payload='{"sku": "A-600", "delta": 30}',
            created_at=datetime.now(timezone.utc).isoformat(),
        )

        print("Work item accepted: job-006")

    except Exception:
        print("job-006 already exists. Reading existing work.")

    print("\nCurrent work items:")

    rows = get_work_items()

    for row in rows:
        print(
            f"ID={row['id']} | "
            f"TYPE={row['work_type']} | "
            f"STATE={row['state']} | "
            f"ATTEMPTS={row['attempts']}"
        )


if __name__ == "__main__":
    main()