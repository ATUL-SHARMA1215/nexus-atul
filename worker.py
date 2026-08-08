import time

from database import (
    get_next_waiting_work,
    claim_work,
    update_work_state,
    recover_expired_work,
)


def process_work():
    print("Worker started.")

    while True:

        # Recover jobs whose worker disappeared
        recover_expired_work()

        work = get_next_waiting_work()

        if work is None:
            print("No waiting work. Worker is idle.")
            time.sleep(15)
            continue

        work_id = work["id"]

        print(f"Picked up work: {work_id}")

        claim_work(work_id)

        print(f"Processing work: {work_id}")

        time.sleep(2)

        update_work_state(work_id, "PROCESSED")

        print(f"Completed work: {work_id}")


if __name__ == "__main__":
    process_work()