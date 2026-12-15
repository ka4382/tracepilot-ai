"""HTTP interface and durable event stream for the trusted local workspace."""

import asyncio
import json
import logging
import os
import time
from contextlib import asynccontextmanager, suppress
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select
from starlette.middleware.trustedhost import TrustedHostMiddleware

from backend import db, runtime
from backend.catalog import ROOT, get_fixture, observations, scenarios
from backend.domain import IncidentInput, Strict
from backend.providers import settings

load_dotenv()


class Review(Strict):
    decision: Literal["approved", "rejected"]


def make_app(url=None):
    engine = db.connect(url)
    active: dict[str, asyncio.Task] = {}

    def schedule(key):
        if os.getenv("TRACEPILOT_QUEUE") == "celery":
            from backend.worker import investigate

            investigate.delay(key)
        elif key not in active or active[key].done():
            active[key] = asyncio.create_task(runtime.run(engine, key))

    async def recover():
        while True:
            active_keys = [k for k, v in active.items() if v.done()]
            for key in active_keys:
                active.pop(key)
            with engine.connect() as conn:
                pending = (
                    conn.execute(select(db.runs).where(db.runs.c.status.in_(["running", "queued"])))
                    .mappings()
                    .all()
                )
            for row in pending:
                if row["status"] == "queued" or row["state"].get("lease_until", 0) < time.time():
                    try:
                        schedule(row["id"])
                    except Exception:
                        logging.getLogger(__name__).exception("Worker dispatch failed")
            await asyncio.sleep(5)

    @asynccontextmanager
    async def lifespan(app):
        db.migrate(engine)
        sweep = asyncio.create_task(recover())
        yield
        sweep.cancel()
        with suppress(asyncio.CancelledError):
            await sweep
        for task in active.values():
            task.cancel()
        await asyncio.gather(*active.values(), return_exceptions=True)
        engine.dispose()

    app = FastAPI(title="TracePilot AI", version="1.0", lifespan=lifespan)
    app.state.engine = engine
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "[::1]", "testserver", "api"],
    )

    @app.middleware("http")
    async def observed(request: Request, call_next):
        token = db.uid()
        if request.method == "POST":
            origin = request.headers.get("origin")
            from urllib.parse import urlsplit

            if origin and urlsplit(origin).netloc != request.headers.get("host"):
                return JSONResponse({"detail": "Cross-origin write denied"}, status_code=403)
            size = request.headers.get("content-length")
            if size is None:
                return JSONResponse(
                    {"detail": "Provide Content-Length for bounded uploads"}, status_code=411
                )
            if not size.isdecimal():
                return JSONResponse({"detail": "Invalid Content-Length"}, status_code=400)
            if int(size) > 100000:
                return JSONResponse({"detail": "Request exceeds 100 KB"}, status_code=413)
        start = time.perf_counter()
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = token
        logging.getLogger("uvicorn.error").info(
            json.dumps(
                {
                    "request_id": token,
                    "method": request.method,
                    "status": response.status_code,
                    "duration_ms": round((time.perf_counter() - start) * 1000, 2),
                }
            )
        )
        return response

    @app.exception_handler(KeyError)
    async def missing(request, exc):
        return JSONResponse({"detail": "Record not found"}, 404)

    @app.exception_handler(runtime.Conflict)
    async def conflict(request, exc):
        return JSONResponse({"detail": str(exc)}, 409)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/ready")
    def ready():
        with engine.connect() as conn:
            conn.execute(select(db.incidents.c.id).limit(1))
        return {"status": "ready"}

    @app.get("/api/settings")
    def config():
        return {
            **settings(),
            "tools": os.getenv("TRACEPILOT_TOOLS", "local"),
            "queue": os.getenv("TRACEPILOT_QUEUE", "local"),
            "database": engine.dialect.name,
        }

    @app.get("/api/scenarios")
    def cases():
        return [{k: r[k] for k in ("id", "service", "title")} for r in scenarios()]

    @app.post("/api/incidents", status_code=201)
    def create(body: IncidentInput):
        try:
            case = get_fixture(body.scenario) if body.scenario else {}
        except KeyError:
            raise HTTPException(422, "Unknown scenario")
        title = body.description or case.get("title")
        if not title:
            raise HTTPException(422, "Provide a description or sample scenario")
        service = case.get("service", body.service)
        row = {
            "id": db.uid(),
            "created": db.now(),
            "title": title,
            "service": service,
            "payload": {
                "budget": body.budget,
                "evidence": observations(body.scenario, service, body.logs),
            },
        }
        with engine.begin() as conn:
            conn.execute(db.incidents.insert().values(**row))
        return row

    @app.get("/api/incidents")
    def incidents(limit: int = Query(40, ge=1, le=100), offset: int = Query(0, ge=0)):
        with engine.connect() as conn:
            return [
                dict(r)
                for r in conn.execute(
                    select(db.incidents)
                    .order_by(db.incidents.c.created.desc())
                    .limit(limit)
                    .offset(offset)
                ).mappings()
            ]

    @app.get("/api/incidents/{key}")
    def incident(key: str):
        return runtime.fetch(engine, db.incidents, key)

    @app.post("/api/incidents/{key}/investigate", status_code=202)
    async def start(key: str):
        row = runtime.create(engine, key)
        if row["status"] == "queued":
            schedule(row["id"])
        return row

    @app.get("/api/investigations")
    def runs(limit: int = Query(40, ge=1, le=100), offset: int = Query(0, ge=0)):
        with engine.connect() as conn:
            return [
                dict(r)
                for r in conn.execute(
                    select(db.runs).order_by(db.runs.c.created.desc()).limit(limit).offset(offset)
                ).mappings()
            ]

    @app.get("/api/investigations/{key}")
    def status(key: str):
        return runtime.fetch(engine, db.runs, key)

    @app.get("/api/investigations/{key}/events")
    async def events(key: str, request: Request, after: int = Query(0, ge=0)):
        runtime.fetch(engine, db.runs, key)
        try:
            cursor = max(after, int(request.headers.get("last-event-id", "0")))
        except ValueError:
            raise HTTPException(422, "Invalid event cursor")

        async def stream():
            nonlocal cursor
            while not await request.is_disconnected():
                row = runtime.fetch(engine, db.runs, key)
                for event in runtime.trail(engine, key, cursor):
                    cursor = event["seq"]
                    yield f"id: {cursor}\ndata: {json.dumps(event)}\n\n"
                if row["status"] not in ("running", "queued") and cursor >= row["version"]:
                    break
                await asyncio.sleep(0.12)

        return StreamingResponse(
            stream(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
        )

    @app.get("/api/investigations/{key}/timeline")
    def timeline(key: str):
        status(key)
        return runtime.trail(engine, key)

    @app.get("/api/investigations/{key}/evidence")
    def evidence(key: str):
        return status(key)["state"]["evidence"]

    @app.get("/api/investigations/{key}/hypotheses")
    def hypotheses(key: str):
        return status(key)["state"]["hypotheses"]

    @app.get("/api/investigations/{key}/action")
    def action(key: str):
        return status(key)["state"]["report"]

    @app.post("/api/investigations/{key}/review")
    def review(key: str, body: Review):
        return runtime.review(engine, key, body.decision)

    @app.post("/api/investigations/{key}/cancel")
    def cancel(key: str):
        return runtime.transition(engine, key, "cancel")

    @app.post("/api/investigations/{key}/resume")
    async def resume(key: str):
        row = runtime.transition(engine, key, "resume")
        schedule(key)
        return row

    @app.get("/api/investigations/{key}/export")
    def export(key: str):
        row = status(key)
        if not row["state"]["report"]:
            raise runtime.Conflict("Report is pending")
        return JSONResponse(
            {"investigation": row, "events": runtime.trail(engine, key)},
            headers={"Content-Disposition": f'attachment; filename="tracepilot-{row["id"]}.json"'},
        )

    @app.get("/api/benchmarks")
    def benchmarks():
        results = ROOT / "benchmarks/results"
        live_path = results / "live/summary.json"
        det_path = results / "deterministic/summary.json"
        legacy_path = results / "summary.json"
        live = json.loads(live_path.read_text(encoding="utf-8")) if live_path.exists() else None
        det = json.loads(det_path.read_text(encoding="utf-8")) if det_path.exists() else None
        primary = live or det or (
            json.loads(legacy_path.read_text(encoding="utf-8")) if legacy_path.exists() else {"systems": []}
        )
        return {**primary, "live": live, "deterministic": det}

    @app.get("/api/overview")
    def overview():
        with engine.connect() as conn:
            counts = dict(
                conn.execute(select(db.runs.c.status, func.count()).group_by(db.runs.c.status))
                .tuples()
                .all()
            )
            total = conn.scalar(select(func.count()).select_from(db.incidents))
            cause = db.runs.c.state["report"]["diagnosis"].as_string()
            diagnoses = dict(
                conn.execute(select(cause, func.count()).where(cause.is_not(None)).group_by(cause))
                .tuples()
                .all()
            )
        return {"incidents": total, "statuses": counts, "diagnoses": diagnoses}

    @app.get("/metrics", response_class=PlainTextResponse)
    def metrics():
        data = overview()
        with engine.connect() as conn:
            totals = {
                "tokens": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "retries": 0,
                "tool_calls": 0,
                "tool_milliseconds": 0.0,
            }
            for state in conn.execute(select(db.runs.c.state)).scalars():
                usage = state["usage"]
                totals["tokens"] += usage["tokens"]
                totals["input_tokens"] += usage.get("input_tokens", 0)
                totals["output_tokens"] += usage.get("output_tokens", 0)
                totals["retries"] += usage["retries"]
                totals["tool_calls"] += len(state["history"])
                totals["tool_milliseconds"] += sum(h["duration_ms"] for h in state["history"])
        return (
            f"tracepilot_incidents {data['incidents']}\n"
            + "".join(f"tracepilot_{k} {v}\n" for k, v in totals.items())
            + "".join(
                f'tracepilot_investigations{{status="{k}"}} {v}\n'
                for k, v in data["statuses"].items()
            )
        )

    site = ROOT / "frontend/out"
    if (site / "index.html").exists():
        app.mount("/", StaticFiles(directory=site, html=True), name="console")
    else:

        @app.get("/", response_class=HTMLResponse)
        def home():
            return "<h1>TracePilot AI</h1><a href='/docs'>Open interactive investigation API</a><p>Build the Next.js console with npm run build in frontend.</p>"

    return app


app = make_app()
