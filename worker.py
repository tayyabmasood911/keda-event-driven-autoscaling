#!/usr/bin/env python3
"""Minimal sample queue worker used as a reference for KEDA ScaledObject/ScaledJob."""

import os
import signal
import sys
import time

running = True


def _stop(_signum, _frame):
    global running
    running = False


def main():
    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)

    queue_name = os.getenv("QUEUE_NAME", "task_queue")
    poll_interval = int(os.getenv("POLL_INTERVAL_SECONDS", "10"))
    print(f"Sample worker started for queue '{queue_name}' (poll={poll_interval}s)", flush=True)

    # Replace this loop with your SQS (boto3) or Redis (redis-py) consumer logic.
    while running:
        time.sleep(poll_interval)

    print("Sample worker shutting down cleanly.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
