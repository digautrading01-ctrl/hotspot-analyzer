"""
Scheduled aggregation worker using APScheduler.
Run standalone:  python worker/cron.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from apscheduler.schedulers.blocking import BlockingScheduler

from app import create_app
from worker.aggregator import run_aggregation


def main() -> None:
    flask_app = create_app()
    interval: int = flask_app.config.get("AGGREGATE_INTERVAL_MINUTES", 45)
    print(f"[cron] Starting — interval: {interval} min")

    # Fetch immediately on start
    run_aggregation(flask_app)

    scheduler = BlockingScheduler()
    scheduler.add_job(
        lambda: run_aggregation(flask_app),
        trigger="interval",
        minutes=interval,
        id="aggregate",
    )

    try:
        scheduler.start()
    except KeyboardInterrupt:
        scheduler.shutdown()
        print("[cron] Stopped.")


if __name__ == "__main__":
    main()
