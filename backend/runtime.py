"""Lease-based worker with transactional checkpoint/event writes and review interrupts."""

import asyncio
import os
import time
from contextlib import asynccontextmanager

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from backend import db
from backend.graph import build, initial
from backend.mcp_client import call, session
from backend.providers import ProviderError
from backend.telemetry import export_trace
from simulator.checks import verify


class Conflict(RuntimeError):
    pass


def fetch(engine, table, key):
    with engine.connect() as conn:
        row = conn.execute(select(table).where(table.c.id == key)).mappings().first()
        if row is None:
            raise KeyError(key)
        return dict(row)


def trail(engine, key, after=0):
    with engine.connect() as conn:
        return [
            dict(r)
            for r in conn.execute(
                select(db.events)
                .where(db.events.c.run_id == key, db.events.c.seq > after)
                .order_by(db.events.c.seq)
            ).mappings()
        ]


def change(engine, row, status, state, step, detail):
    version = row["version"] + 1
    timestamp = db.now()
    state = {
        **state,
        "updated": timestamp,
        "lease_until": time.time() + 90 if status == "running" else 0,
    }
    with engine.begin() as conn:
        count = conn.execute(
            db.runs.update()
            .where(db.runs.c.id == row["id"], db.runs.c.version == row["version"])
            .values(status=status, state=state, version=version)
        ).rowcount
        if count != 1:
            raise Conflict("Investigation changed concurrently")
        conn.execute(
            db.events.insert().values(
                run_id=row["id"], seq=version, step=step, at=timestamp, detail=detail
            )
        )
    return {**row, "status": status, "state": state, "version": version}


def create(engine, incident_id):
    incident = fetch(engine, db.incidents, incident_id)
    key = db.uid()
    row = {
        "id": key,
        "incident_id": incident_id,
        "created": db.now(),
        "status": "queued",
        "version": 1,
        "state": initial(incident, key),
    }
    try:
        with engine.begin() as conn:
            conn.execute(db.runs.insert().values(**row))
            conn.execute(
                db.events.insert().values(
                    run_id=key,
                    seq=1,
                    step="queued",
                    at=row["created"],
                    detail="Investigation queued",
                )
            )
        return row
    except IntegrityError:
        with engine.connect() as conn:
            return dict(
                conn.execute(select(db.runs).where(db.runs.c.incident_id == incident_id))
                .mappings()
                .one()
            )


async def run(engine, key):
    row = fetch(engine, db.runs, key)
    if row["status"] != "queued" and not (
        row["status"] == "running" and row["state"].get("lease_until", 0) < time.time()
    ):
        return
    try:
        row = change(
            engine, row, "running", row["state"], "started", "Worker claimed the checkpoint"
        )
        rows = fetch(engine, db.incidents, row["incident_id"])["payload"]["evidence"]
        async with asyncio.timeout(75), transport(rows) as remote:
            graph = build(rows, remote)
            async for update in graph.astream(row["state"], stream_mode="updates"):
                for step, patch in update.items():
                    state = {**row["state"], **patch}
                    status = "running"
                    detail = f"Next step: {state['phase']}"
                    if step == "collect":
                        detail = f"{state['history'][-1]['tool']} returned {state['history'][-1]['records']} records"
                    elif step == "plan":
                        rationale = state["plan"].get("rationale", "")
                        detail = (
                            f"Selected {state['plan']['tool']}: {rationale}"
                            if rationale
                            else "Selected " + state["plan"]["tool"]
                        )
                    elif step == "report":
                        status = (
                            "awaiting_review"
                            if state["report"]["diagnosis"] != "abstain"
                            else "completed"
                        )
                        if status == "completed":
                            state["review"] = "unnecessary"
                            state["report"]["human_review"] = "unnecessary"
                        detail = state["report"]["executive_summary"]
                    row = change(engine, row, status, state, step, detail)
                    if step == "report":
                        await asyncio.to_thread(export_trace, row)
    except Conflict:
        return
    except Exception as exc:  # noqa: BLE001 - persist failures at the worker boundary
        message = str(exc) if isinstance(exc, ProviderError) else type(exc).__name__
        try:
            change(engine, row, "failed", row["state"], "failed", message)
        except Conflict:
            pass


@asynccontextmanager
async def transport(rows):
    if os.getenv("TRACEPILOT_TOOLS", "local") == "mcp":
        async with session(rows) as client:

            async def remote(tool, query):
                return await call(client, tool, {"query": query})

            yield remote
    else:
        yield None


def review(engine, key, decision):
    row = fetch(engine, db.runs, key)
    if row["status"] != "awaiting_review":
        raise Conflict("No pending recommendation")
    state = dict(row["state"])
    report = dict(state["report"])
    result = {}
    if decision == "approved" and report["check"]:
        result = verify(report["check"])
    report.update(human_review=decision, verification=result)
    state.update(review=decision, verification=result, report=report)
    return change(engine, row, "completed", state, "review", decision + " by local operator")


def transition(engine, key, action):
    row = fetch(engine, db.runs, key)
    if action == "cancel" and row["status"] in ("queued", "running"):
        return change(
            engine, row, "cancelled", row["state"], "cancelled", "Operator cancelled execution"
        )
    if action == "resume" and row["status"] in ("failed", "cancelled"):
        return change(
            engine, row, "queued", row["state"], "resumed", "Resume from last committed node"
        )
    raise Conflict("Transition unavailable in current status")
