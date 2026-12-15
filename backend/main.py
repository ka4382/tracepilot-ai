"""TicketFlow incident API."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from sqlalchemy import select

from backend import db
from backend.catalog import get_fixture, observations, scenarios
from backend.domain import IncidentInput


def make_app(url=None):
    engine = db.connect(url)

    @asynccontextmanager
    async def lifespan(app):
        db.meta.create_all(engine)
        yield
        engine.dispose()

    app = FastAPI(title="TracePilot AI", version="0.1.0", lifespan=lifespan)
    app.state.engine = engine

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/ready")
    def ready():
        with engine.connect() as conn:
            conn.execute(select(db.incidents.c.id).limit(1))
        return {"status": "ready"}

    @app.get("/api/scenarios")
    def cases():
        return [{k: row[k] for k in ("id", "service", "title")} for row in scenarios()]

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
    def listing(limit: int = Query(40, ge=1, le=100), offset: int = Query(0, ge=0)):
        with engine.connect() as conn:
            return [
                dict(row)
                for row in conn.execute(
                    select(db.incidents)
                    .order_by(db.incidents.c.created.desc())
                    .limit(limit)
                    .offset(offset)
                ).mappings()
            ]

    @app.post("/api/incidents/{incident_id}/investigate")
    def investigate(incident_id: str):
        with engine.connect() as conn:
            row = (
                conn.execute(select(db.incidents).where(db.incidents.c.id == incident_id))
                .mappings()
                .first()
            )
        if row is None:
            raise HTTPException(404, "Unknown incident")
        found = [
            e["id"]
            for e in row["payload"]["evidence"]
            if any(s in e["text"].lower() for s in ("connection checkout", "pool_max"))
        ]
        return {
            "incident_id": incident_id,
            "mode": "DEMO MODE",
            "diagnosis": "pool_capacity" if len(set(found)) >= 2 else "abstain",
            "citations": found,
        }

    @app.get("/", response_class=HTMLResponse)
    def home():
        return """<!doctype html><title>TracePilot AI</title><h1>TracePilot AI</h1><p>TicketFlow • DEMO MODE</p><button>Investigate sample</button><pre></pre><script>
document.querySelector('button').onclick=async()=>{const r=await fetch('/api/incidents',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scenario:'TF-001'})});const i=await r.json();const run=await fetch('/api/incidents/'+i.id+'/investigate',{method:'POST'});document.querySelector('pre').textContent=JSON.stringify(await run.json(),null,2)}</script>"""

    return app


app = make_app()
