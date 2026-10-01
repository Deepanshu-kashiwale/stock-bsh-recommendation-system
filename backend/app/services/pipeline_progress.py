from threading import Lock
from uuid import uuid4
from datetime import datetime

jobs = {}
jobs_lock = Lock()


def create_job(total_stocks, threshold, future_days):
    job_id = str(uuid4())

    job = {
        "job_id": job_id,
        "status": "starting",
        "progress": 0,
        "total_stocks": total_stocks,
        "completed_stocks": 0,
        "current_stock": None,
        "current_stock_progress": 0,
        "current_stage": "Starting pipeline...",
        "threshold": threshold,
        "future_days": future_days,
        "results": [],
        "errors": [],
        "started_at": datetime.now().isoformat(),
        "completed_at": None
    }

    with jobs_lock:
        jobs[job_id] = job

    return job_id


def update_job(job_id, **updates):
    with jobs_lock:
        if job_id in jobs:
            jobs[job_id].update(updates)


def get_job(job_id):
    with jobs_lock:
        return jobs.get(job_id)


def calculate_progress(completed_stocks, current_stock_progress, total_stocks):
    if total_stocks == 0:
        return 100

    progress = (
        (completed_stocks + current_stock_progress / 100)
        / total_stocks
    ) * 100

    return round(min(progress, 100), 1)