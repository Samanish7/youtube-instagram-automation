"""
Simple daily scheduler helper.
"""

import schedule
import time
from datetime import datetime
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from main import run_pipeline
from config import VIDEOS_PER_DAY


def daily_job():
    print(f"\n[{datetime.now()}] Starting daily video job...")
    run_pipeline(count=VIDEOS_PER_DAY, generate_only=False)


def start_scheduler(run_at: str = "09:00"):
    schedule.every().day.at(run_at).do(daily_job)
    print(f"Scheduler started. Will run daily at {run_at}")
    print("Press Ctrl+C to stop.")

    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    start_scheduler("09:00")
