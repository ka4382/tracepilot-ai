"""Checkpointable conditional investigation graph. Each update includes its next node."""

from time import perf_counter
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from backend.domain import Evidence
from backend.providers import decide, procedures, settings
from backend.tools import TOOLS, execute
from simulator.checks import CHECKS


class State(TypedDict, total=False):
    id: str
    incident_id: str
    description: str
    service: str
    provider: str
    model: str
    mode: str
    phase: str
    severity: str
    category: str
    missing: list[str]
    budget: int
    completed: list[str]
    evidence: list[dict]
    hypotheses: list[dict]
    plan: dict
    usage: dict
    history: list[dict]
    report: dict
    review: str
    verification: dict


def initial(incident, run_id):
    return State(
        id=run_id,
        incident_id=incident["id"],
        description=incident["title"],
        service=incident["service"],
        phase="triage",
        budget=incident["payload"]["budget"],
        completed=[],
        evidence=[],
        hypotheses=[],
        history=[],
        usage={"tokens": 0, "input_tokens": 0, "output_tokens": 0, "retries": 0, "calls": 0},
        plan={},
        report={},
        review="pending",
        verification={},
        **settings(),
    )


def report(state):
    lookup = {e["id"]: e for e in state["evidence"]}
    is_demo = state.get("provider", "demo") == "demo"
    primary_kinds = ("log", "change", "metric", "dependency")
    ranked = []
    for h in state["hypotheses"]:
        ids = list(dict.fromkeys(h["supporting"]))
        contra = list(dict.fromkeys(h.get("contradicting", [])))
        if not ids or any(i not in lookup for i in ids + contra):
            continue
        if is_demo:
            if h["cause"] not in procedures():
                continue
            if not all(lookup[i]["kind"] in ("log", "change", "metric") for i in ids):
                continue
            signals = procedures()[h["cause"]]["signals"]
            causal = [lookup[i] for i in ids]
            supported = any(
                row["kind"] == kind and any(term in row["text"].lower() for term in terms)
                for row in causal
                for kind, terms in zip(("log", "change"), signals)
            )
            if supported:
                ranked.append({**h, "supporting": ids, "contradicting": contra})
        else:
            if h["cause"] == "abstain":
                continue
            if not any(lookup[i]["kind"] in primary_kinds for i in ids):
                continue
            ranked.append({**h, "supporting": ids, "contradicting": contra})
    winner = ranked[0] if ranked else {}
    if is_demo:
        enough = (
            bool(winner)
            and all(
                any(
                    lookup[i]["kind"] == kind
                    and any(term in lookup[i]["text"].lower() for term in terms)
                    for i in winner["supporting"]
                )
                for kind, terms in zip(("log", "change"), procedures()[winner["cause"]]["signals"])
            )
            and not winner["contradicting"]
        )
    else:
        plan_insufficient = bool(state.get("plan", {}).get("insufficient_evidence", False))
        enough = (
            bool(winner)
            and not plan_insufficient
            and not winner["contradicting"]
            and len(winner["supporting"]) >= 2
            and any(lookup[i]["kind"] in primary_kinds for i in winner["supporting"])
        )
    diagnostic = winner["cause"] if enough else "abstain"
    action_text = (
        procedures()[diagnostic]["action"]
        if enough and diagnostic in procedures()
        else (winner.get("summary") or "Review the cited observations and validate remediation.")
        if enough
        else "Collect more evidence for human review."
    )
    return {
        "diagnosis": diagnostic,
        "executive_summary": ("Evidence supports " + diagnostic.replace("_", " ") + ".")
        if enough
        else "Available observations do not establish a probable cause.",
        "affected_components": [state["service"]],
        "severity": state.get("severity", "unclassified"),
        "confidence": "corroborated" if enough else "insufficient",
        "category": state.get("category", "unclassified"),
        "citations": winner["supporting"] if enough else [],
        "contradictions": list(dict.fromkeys(i for h in ranked for i in h["contradicting"])),
        "hypotheses": ranked,
        "timeline": [
            {"at": e["at"], "id": e["id"]}
            for e in sorted(lookup.values(), key=lambda x: x["at"])
            if e["kind"] not in ("history", "document")
        ],
        "uncertainty": "A synthetic replay establishes fixture behaviour only."
        if enough
        else "Collect independent change and runtime observations.",
        "recommendation": action_text,
        "preventive_measures": "Add a regression check for the observed condition."
        if enough
        else "Improve independent incident telemetry.",
        "check": diagnostic if diagnostic in CHECKS else None,
        "human_review": state["review"],
        "verification": state["verification"],
        "mode": state["mode"],
        "provider": state.get("provider", "demo"),
        "model": state.get("model", ""),
    }


def build(rows, remote=None, provider=decide):
    async def triage(state):
        sev = (
            "high"
            if any(
                word in state["description"].lower() for word in ("failed", "stalled", "duplicate")
            )
            else "moderate"
        )
        return {
            "severity": sev,
            "category": {
                "payment": "settlement",
                "booking": "reservation",
                "inventory": "availability",
                "worker": "background processing",
                "notifications": "delivery",
                "gateway": "routing",
            }.get(state["service"], "unclassified"),
            "missing": [] if rows else ["runtime observations"],
            "phase": "plan",
        }

    async def plan(state):
        choice, usage = await provider(state, state["budget"] == 0)
        if choice.tool != "finish" and (
            choice.tool not in TOOLS or choice.tool in state["completed"] or state["budget"] <= 0
        ):
            raise ValueError("Planner exceeded tool permissions or budget")
        return {
            "plan": {
                "tool": choice.tool,
                "query": choice.query,
                "rationale": choice.rationale,
                "insufficient_evidence": choice.insufficient_evidence,
            },
            "usage": {k: state["usage"].get(k, 0) + v for k, v in usage.items()},
            "hypotheses": [h.model_dump() for h in choice.hypotheses],
            "phase": "report" if choice.tool == "finish" else "collect",
        }

    async def collect(state):
        tool = state["plan"]["tool"]
        query = state["plan"]["query"]
        started = perf_counter()
        result = await remote(tool, query) if remote else execute(tool, rows, query)
        found = {e["id"]: e for e in state["evidence"]}
        for record in result:
            ev = Evidence.model_validate(record)
            found[ev.id] = ev.model_dump()
        entry = {
            "tool": tool,
            "records": len(result),
            "duration_ms": round((perf_counter() - started) * 1000, 3),
            "success": True,
        }
        return {
            "history": state["history"] + [entry],
            "completed": state["completed"] + [tool],
            "budget": state["budget"] - 1,
            "evidence": list(found.values()),
            "phase": "plan",
        }

    def finalize(state):
        return {"report": report(state), "phase": "done"}

    graph = StateGraph(State)
    for name, node in (
        ("triage", triage),
        ("plan", plan),
        ("collect", collect),
        ("report", finalize),
    ):
        graph.add_node(name, node)
    graph.add_conditional_edges(
        START, lambda s: s["phase"], {v: v for v in ("triage", "plan", "collect", "report")}
    )
    graph.add_edge("triage", "plan")
    graph.add_conditional_edges(
        "plan", lambda s: s["phase"], {"collect": "collect", "report": "report"}
    )
    graph.add_edge("collect", "plan")
    graph.add_edge("report", END)
    return graph.compile()
