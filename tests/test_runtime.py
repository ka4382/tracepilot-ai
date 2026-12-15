import asyncio
from time import time

import pytest

from backend import db, runtime
from backend.catalog import get_fixture


@pytest.fixture
def engine(tmp_path):
    engine = db.connect("sqlite:///" + str(tmp_path / "durable.db"))
    db.meta.create_all(engine)
    fixture = get_fixture("TF-001")
    with engine.begin() as c:
        c.execute(
            db.incidents.insert().values(
                id="i",
                created=db.now(),
                title=fixture["title"],
                service="booking",
                payload={"evidence": fixture["evidence"], "budget": 5},
            )
        )
    yield engine
    engine.dispose()


def test_stale_checkpoint_recovery_and_conflict(engine):
    row = runtime.create(engine, "i")
    running = runtime.change(engine, row, "running", row["state"], "started", "claim")
    with pytest.raises(runtime.Conflict):
        runtime.change(engine, row, "running", row["state"], "started", "duplicate")
    asyncio.run(runtime.run(engine, row["id"]))
    assert len(runtime.trail(engine, row["id"])) == 2
    state = {**running["state"], "phase": "plan", "lease_until": time() - 1}
    with engine.begin() as c:
        c.execute(db.runs.update().values(state=state))
    asyncio.run(runtime.run(engine, row["id"]))
    done = runtime.fetch(engine, db.runs, row["id"])
    assert done["status"] == "awaiting_review"
    assert "triage" not in [e["step"] for e in runtime.trail(engine, row["id"])]


def test_cancel_resume(engine):
    row = runtime.create(engine, "i")
    cancelled = runtime.transition(engine, row["id"], "cancel")
    assert cancelled["status"] == "cancelled"
    asyncio.run(runtime.run(engine, row["id"]))
    assert runtime.transition(engine, row["id"], "resume")["status"] == "queued"
    asyncio.run(runtime.run(engine, row["id"]))
    assert runtime.fetch(engine, db.runs, row["id"])["status"] == "awaiting_review"
    with pytest.raises(runtime.Conflict):
        runtime.transition(engine, row["id"], "cancel")


def test_provider_failure_checkpoint(engine, monkeypatch):
    monkeypatch.setenv("TRACEPILOT_PROVIDER", "ollama")
    monkeypatch.setenv("TRACEPILOT_MODEL", "")
    row = runtime.create(engine, "i")
    asyncio.run(runtime.run(engine, row["id"]))
    assert runtime.fetch(engine, db.runs, row["id"])["status"] == "failed"
    assert runtime.trail(engine, row["id"])[-1]["detail"] == "Configure a valid model identifier"
