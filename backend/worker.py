import asyncio
import os

from celery import Celery
from dotenv import load_dotenv

from backend import db
from backend.runtime import run

load_dotenv()

queue = Celery("tracepilot", broker=os.getenv("TRACEPILOT_BROKER", "redis://localhost:6379/0"))
queue.conf.update(
    task_acks_late=True, worker_prefetch_multiplier=1, task_reject_on_worker_lost=True
)


@queue.task(name="tracepilot.investigate")
def investigate(key):
    engine = db.connect()
    try:
        asyncio.run(run(engine, key))
    finally:
        engine.dispose()
