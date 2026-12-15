"""Reproducible A/B/C evaluation. Default is a zero-charge deterministic provider."""

import argparse
import asyncio
import csv
import hashlib
import json
import math
import statistics
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from backend.catalog import ROOT, scenarios
from backend.graph import build, initial, report
from backend.providers import decide
from backend.retrieval import retrieve
from backend.tools import execute
from simulator.checks import CHECKS, verify

NAMES = ["Single pass", "RAG", "Agent"]


def ratio(a, b):
    return a / b if b else None


def quantile(values, p):
    return sorted(values)[max(0, math.ceil(p * len(values)) - 1)]


def metrics(records):
    labels = {v[k] for v in records for k in ("truth", "diagnosis")}
    f1 = []
    for label in labels:
        tp = sum(r["truth"] == r["diagnosis"] == label for r in records)
        f1.append(
            2
            * tp
            / (
                sum(r["truth"] == label for r in records)
                + sum(r["diagnosis"] == label for r in records)
            )
        )
    correct = sum(len(set(r["citations"]) & set(r["expected"])) for r in records)
    ms = [r["elapsed_ms"] for r in records]
    tool_count = sum(r["calls"] for r in records)
    return {
        "top1": statistics.mean(r["truth"] == r["diagnosis"] for r in records),
        "top3": statistics.mean(r["truth"] in r["top3"] for r in records),
        "macro_f1": statistics.mean(f1),
        "citation_precision": ratio(correct, sum(len(set(r["citations"])) for r in records)),
        "citation_recall": ratio(correct, sum(len(set(r["expected"])) for r in records)),
        "correct_abstention": ratio(
            sum(r["truth"] == r["diagnosis"] == "abstain" for r in records),
            sum(r["truth"] == "abstain" for r in records),
        ),
        "false_diagnosis": statistics.mean(
            r["diagnosis"] not in (r["truth"], "abstain", "error") for r in records
        ),
        "mean_ms": statistics.mean(ms),
        "p50_ms": quantile(ms, 0.5),
        "p95_ms": quantile(ms, 0.95),
        "mean_calls": tool_count / len(records),
        "tool_success": ratio(sum(r["successful_calls"] for r in records), tool_count),
        "tokens": sum(r["tokens"] for r in records),
        "retries": sum(r["retries"] for r in records),
        "estimated_cost": None,
        "verification_success": ratio(
            sum(r["verification"] is True for r in records),
            sum(r["verification"] is not None for r in records),
        ),
        "completion": statistics.mean(r["error"] is None for r in records),
    }


def retrieval_eval():
    rank = []
    elapsed = []
    for query, stem, section in json.loads((ROOT / "benchmarks/queries.json").read_text()):
        start = perf_counter()
        rows = retrieve(query, 3)
        elapsed.append((perf_counter() - start) * 1000)
        rank.append(
            next(
                (i for i, r in enumerate(rows, 1) if r["id"].startswith(f"doc-{stem}-{section}-")),
                0,
            )
        )
    return {
        "queries": len(rank),
        "recall_at_3": statistics.mean(bool(i) for i in rank),
        "precision_at_3": sum(bool(i) for i in rank) / (3 * len(rank)),
        "mrr": statistics.mean(1 / i if i else 0 for i in rank),
        "mean_ms": statistics.mean(elapsed),
    }


async def evaluate(system, case, truth, live):
    start = perf_counter()
    rows = case["evidence"]
    state = initial({**case, "payload": {"budget": 6}}, case["id"])
    if not live:
        state.update(provider="demo", model="ticketflow-rules-v1", mode="DEMO MODE")
    out = {"diagnosis": "error", "citations": [], "hypotheses": []}
    error = None
    calls = 0
    successful_calls = 0

    async def read(tool, query):
        nonlocal calls, successful_calls
        calls += 1
        records = execute(tool, rows, query)
        successful_calls += 1
        return records

    try:
        if system == "Agent":
            async for update in build(rows, read).astream(state, stream_mode="updates"):
                for patch in update.values():
                    state.update(patch)
            out = state["report"]

        else:
            state["evidence"] = list(rows)
            if system == "RAG":
                calls = 1
                state["evidence"] += retrieve(case["service"] + " " + case["title"], 3)
                successful_calls = 1
            choice, usage = await decide(state, True)
            state.update(hypotheses=[h.model_dump() for h in choice.hypotheses], usage=usage)
            out = report(state)
    except Exception as exc:  # noqa: BLE001 - retain failed benchmark trials
        error = type(exc).__name__
    check = out.get("check")
    result = verify(check)["passed"] if check in CHECKS else None
    return {
        "id": case["id"],
        "system": system,
        "truth": truth["cause"],
        "expected": truth["evidence"],
        "diagnosis": out["diagnosis"],
        "top3": list(dict.fromkeys([out["diagnosis"]] + [h["cause"] for h in out["hypotheses"]]))[
            :3
        ],
        "citations": out["citations"],
        "calls": calls,
        "successful_calls": successful_calls,
        "tokens": state["usage"]["tokens"],
        "retries": state["usage"]["retries"],
        "elapsed_ms": (perf_counter() - start) * 1000,
        "verification": result,
        "error": error,
        "model": state["model"],
        "provider": state["provider"],
    }


async def run(split="test", smoke=False, live=False):
    cases = {c["id"]: c for c in scenarios()}
    labels = [
        r for r in json.loads((ROOT / "benchmarks/labels.json").read_text()) if r["split"] == split
    ]
    if smoke:
        labels = labels[:3]
    records = [
        await evaluate(system, cases[label["id"]], label, live)
        for label in labels
        for system in NAMES
    ]
    systems = [{"system": s, **metrics([r for r in records if r["system"] == s])} for s in NAMES]
    return {
        "timestamp": datetime.now(UTC).isoformat(),
        "split": split,
        "cases": len(labels),
        "seed": 31,
        "version": "ticketflow-v1",
        "dataset_sha256": hashlib.sha256(
            (ROOT / "data/incidents.json").read_text().encode()
        ).hexdigest(),
        "mode": "LIVE MODEL" if live else "DETERMINISTIC TEST DOUBLE",
        "model": records[0]["model"],
        "budget": 6,
        "systems": systems,
        "retrieval": retrieval_eval(),
    }, records


def save(out, summary, records):
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [("summary", summary), ("trials", records)]:
        (out / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    with (out / "comparison.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary["systems"][0]))
        writer.writeheader()
        writer.writerows(summary["systems"])
    lines = [
        "# Investigation benchmark",
        f"{summary['mode']} · {summary['model']} · {summary['cases']} {summary['split']} cases",
        "| System | Top-1 | Citation recall | P95 ms |",
        "|---|---:|---:|---:|",
    ]
    for r in summary["systems"]:
        lines.append(
            f"| {r['system']} | {r['top1']:.3f} | {r['citation_recall']} | {r['p95_ms']:.2f} |"
        )
    failures = [r for r in records if r["truth"] != r["diagnosis"]]
    lines.extend(
        [
            "",
            "## Failure analysis",
            f"{len(failures)} wrong or failed trials out of {len(records)}. See trials.json for predictions and expected citations.",
            "A rule-based provider shares the synthetic vocabulary. These results establish harness behavior only. Compare latency alongside the unequal call budgets.",
        ]
    )
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    highest = max(r["p95_ms"] for r in summary["systems"]) or 1
    elements = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="180" role="img" aria-label="P95 latency by system"><rect width="640" height="180" fill="white"/><g font-family="sans-serif"><text x="12" y="24">P95 investigation latency (ms)</text>'
    ]
    for i, r in enumerate(summary["systems"]):
        y = 45 + i * 42
        width = r["p95_ms"] / highest * 360
        elements.append(
            f'<text x="12" y="{y + 15}">{r["system"]}</text><rect x="122" y="{y}" width="{width}" height="18" fill="#248a81"/><text x="{130 + width}" y="{y + 15}">{r["p95_ms"]:.2f}</text>'
        )
    (out / "latency.svg").write_text("".join(elements) + "</g></svg>\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], default="test")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.live:
        from backend.providers import settings

        if settings()["provider"] == "demo":
            parser.error("Select a live provider before using --live")
    summary, records = asyncio.run(run(args.split, args.smoke, args.live))
    out = args.output or ROOT / (
        "benchmarks/results"
        if not (args.smoke or args.live or args.split == "dev")
        else ".runtime/benchmark-"
        + args.split
        + ("-smoke" if args.smoke else "")
        + ("-live" if args.live else "")
    )
    save(out, summary, records)
    print(json.dumps(summary, indent=2))
