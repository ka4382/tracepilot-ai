"""Reproducible A/B/C evaluation with checkpointing, resumption, and retrieval ablation."""

import argparse
import asyncio
import csv
import hashlib
import importlib.util
import json
import math
import statistics
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from dotenv import load_dotenv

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
    if not records:
        return {
            "top1": 0.0,
            "top3": 0.0,
            "macro_f1": 0.0,
            "citation_precision": None,
            "citation_recall": None,
            "correct_abstention": None,
            "false_diagnosis": 0.0,
            "mean_ms": 0.0,
            "p50_ms": 0.0,
            "p95_ms": 0.0,
            "mean_calls": 0.0,
            "tool_success": None,
            "input_tokens": 0,
            "output_tokens": 0,
            "tokens": 0,
            "retries": 0,
            "estimated_cost": None,
            "verification_success": None,
            "completion": 0.0,
        }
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
        "input_tokens": sum(r.get("input_tokens", 0) for r in records),
        "output_tokens": sum(r.get("output_tokens", 0) for r in records),
        "tokens": sum(r["tokens"] for r in records),
        "retries": sum(r["retries"] for r in records),
        "estimated_cost": None,
        "verification_success": ratio(
            sum(r["verification"] is True for r in records),
            sum(r["verification"] is not None for r in records),
        ),
        "completion": statistics.mean(r["error"] is None for r in records),
    }


def _eval_retrieval_mode(queries, mode: str, embedder: str):
    from backend.retrieval import _encode_query_st

    ranks = []
    elapsed = []
    if embedder == "sentence-transformers":
        retrieve(queries[0][0], 5, mode=mode, embedder=embedder)
        _encode_query_st.cache_clear()
    for item in queries:
        query, stem, section = item[0], item[1], item[2]
        q_type = item[3] if len(item) > 3 else "lexical"
        start = perf_counter()
        rows = retrieve(query, 5, mode=mode, embedder=embedder)
        elapsed.append((perf_counter() - start) * 1000)
        rank = next(
            (i for i, r in enumerate(rows, 1) if r["id"].startswith(f"doc-{stem}-{section}-")),
            0,
        )
        ranks.append((rank, q_type))

    def summarize(subset):
        return {
            "queries": len(subset),
            "recall_at_3": statistics.mean(1 <= r <= 3 for r, _ in subset),
            "recall_at_5": statistics.mean(1 <= r <= 5 for r, _ in subset),
            "precision_at_3": sum(1 <= r <= 3 for r, _ in subset) / (3 * len(subset)),
            "mrr": statistics.mean(1 / r if r else 0 for r, _ in subset),
        }

    lex = [pair for pair in ranks if pair[1] == "lexical"]
    sem = [pair for pair in ranks if pair[1] == "semantic"]
    return {
        **summarize(ranks),
        "mean_ms": statistics.mean(elapsed),
        "lexical_mrr": summarize(lex)["mrr"] if lex else None,
        "semantic_mrr": summarize(sem)["mrr"] if sem else None,
        "semantic_recall_at_3": summarize(sem)["recall_at_3"] if sem else None,
    }


def retrieval_eval():
    queries = json.loads((ROOT / "benchmarks/queries.json").read_text(encoding="utf-8"))
    return _eval_retrieval_mode(queries, mode="hybrid", embedder="hashing")


def retrieval_comparison():
    queries = json.loads((ROOT / "benchmarks/queries.json").read_text(encoding="utf-8"))
    configs = [
        ("lexical_bm25", "lexical", "hashing"),
        ("hashing_vector", "vector", "hashing"),
        ("hybrid_hashing", "hybrid", "hashing"),
    ]
    if importlib.util.find_spec("sentence_transformers") is not None:
        configs.extend(
            [
                ("neural_minilm", "vector", "sentence-transformers"),
                ("hybrid_neural", "hybrid", "sentence-transformers"),
            ]
        )
    results = {}
    for name, mode, embedder in configs:
        results[name] = _eval_retrieval_mode(queries, mode=mode, embedder=embedder)
    return {"queries": len(queries), "modes": results}


async def evaluate(system, case, truth, live):
    start = perf_counter()
    rows = case["evidence"]
    state = initial({**case, "payload": {"budget": 6}}, case["id"])
    if not live:
        state.update(provider="demo", model="ticketflow-rules-v1", mode="DEMO MODE")
    out = {"diagnosis": "error", "citations": [], "hypotheses": []}
    error = None
    error_detail = None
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
            state.update(
                hypotheses=[h.model_dump() for h in choice.hypotheses],
                plan={"insufficient_evidence": choice.insufficient_evidence},
                usage=usage,
            )
            out = report(state)
    except Exception as exc:  # noqa: BLE001 - retain failed benchmark trials
        error = type(exc).__name__
        error_detail = str(exc)
    check = out.get("check")
    result = verify(check)["passed"] if check in CHECKS else None
    return {
        "id": case["id"],
        "tier": truth.get("tier", "v1"),
        "challenge_type": truth.get("challenge_type", "baseline"),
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
        "input_tokens": state["usage"].get("input_tokens", 0),
        "output_tokens": state["usage"].get("output_tokens", 0),
        "tokens": state["usage"]["tokens"],
        "retries": state["usage"]["retries"],
        "elapsed_ms": (perf_counter() - start) * 1000,
        "verification": result,
        "error": error,
        "error_detail": error_detail,
        "model": state["model"],
        "provider": state["provider"],
    }


def _select_smoke_labels(labels):
    selected = []
    for tier in ("v1", "v2"):
        tier_rows = [r for r in labels if r.get("tier", "v1") == tier]
        pos = next((r for r in tier_rows if r["cause"] != "abstain"), None)
        abst = next((r for r in tier_rows if r["cause"] == "abstain"), None)
        for item in (pos, abst):
            if item and item not in selected:
                selected.append(item)
    return selected[:4] or labels[:3]


def estimate_budget(case_count: int, systems=NAMES) -> dict:
    est_calls_per_case = sum(1 if s in ("Single pass", "RAG") else 4.5 for s in systems)
    max_calls_per_case = sum(1 if s in ("Single pass", "RAG") else 7 for s in systems)
    est_calls = round(case_count * est_calls_per_case)
    max_calls = int(case_count * max_calls_per_case)
    return {
        "cases": case_count,
        "systems": list(systems),
        "expected_llm_calls": est_calls,
        "max_llm_calls": max_calls,
        "estimated_total_tokens": est_calls * 1100,
    }


def _load_checkpoint(path: Path | None, provider: str, model: str) -> dict[tuple[str, str], dict]:
    if not path or not path.exists():
        return {}
    loaded: dict[tuple[str, str], dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("provider") == provider and rec.get("model") == model and rec.get("error") is None:
            loaded[(rec["id"], rec["system"])] = rec
    return loaded


def _is_quota_error(record: dict) -> bool:
    detail = (record.get("error_detail") or "").lower()
    return record.get("error") is not None and (
        "429" in detail or "resource_exhausted" in detail or "quota" in detail
    )


async def run(
    split="test",
    smoke=False,
    live=False,
    suite="all",
    checkpoint_path: Path | None = None,
    delay_s: float = 0.0,
    systems_filter: list[str] | None = None,
):
    from backend.providers import settings

    active_cfg = settings() if live else {"provider": "demo", "model": "ticketflow-rules-v1"}
    cases = {c["id"]: c for c in scenarios()}
    labels = [
        r
        for r in json.loads((ROOT / "benchmarks/labels.json").read_text(encoding="utf-8"))
        if r["split"] == split and (suite == "all" or r.get("tier", "v1") == suite)
    ]
    if smoke:
        labels = _select_smoke_labels(labels)
    selected_systems = systems_filter or NAMES
    completed = _load_checkpoint(checkpoint_path, active_cfg["provider"], active_cfg["model"])
    if checkpoint_path:
        checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    records: list[dict] = []
    quota_halted = False
    for label in labels:
        for system in selected_systems:
            key = (label["id"], system)
            if key in completed:
                records.append(completed[key])
                continue
            if quota_halted:
                continue
            if live and delay_s > 0 and records:
                await asyncio.sleep(delay_s)
            rec = await evaluate(system, cases[label["id"]], label, live)
            records.append(rec)
            if checkpoint_path and rec["error"] is None:
                with checkpoint_path.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(rec) + "\n")
                completed[key] = rec
            if live and _is_quota_error(rec):
                quota_halted = True
    expected_total = len(labels) * len(selected_systems)
    systems = [
        {"system": s, **metrics([r for r in records if r["system"] == s])} for s in selected_systems
    ]
    return {
        "timestamp": datetime.now(UTC).isoformat(),
        "split": split,
        "suite": suite,
        "status": "complete" if len(records) == expected_total and not quota_halted else "partial",
        "cases": len({r["id"] for r in records}),
        "target_cases": len(labels),
        "completed_trials": sum(r["error"] is None for r in records),
        "target_trials": expected_total,
        "seed": 31,
        "version": f"ticketflow-{suite}",
        "dataset_sha256": hashlib.sha256(
            (ROOT / "data/incidents.json").read_text(encoding="utf-8").encode()
        ).hexdigest(),
        "mode": "LIVE MODEL" if live else "DETERMINISTIC TEST DOUBLE",
        "model": records[0]["model"] if records else active_cfg["model"],
        "provider": records[0]["provider"] if records else active_cfg["provider"],
        "budget": 6,
        "systems": systems,
        "retrieval": retrieval_eval(),
    }, records


def _svg_bar_chart(title, items, value_fn, unit, color="#248a81"):
    highest = max((value_fn(item) for item in items), default=1) or 1
    height = 54 + len(items) * 42
    elements = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{height}" role="img" aria-label="{title}">'
            f'<rect width="640" height="{height}" fill="white"/><g font-family="sans-serif">'
            f'<text x="12" y="24" font-weight="bold">{title}</text>'
        ),
    ]
    for i, item in enumerate(items):
        y = 45 + i * 42
        val = value_fn(item)
        width = max(2.0, val / highest * 360) if val > 0 else 0.0
        elements.append(
            f'<text x="12" y="{y + 15}">{item["system"]}</text>'
            f'<rect x="122" y="{y}" width="{width:.1f}" height="18" fill="{color}"/>'
            f'<text x="{130 + width:.1f}" y="{y + 15}">{val:.2f}{unit}</text>'
        )
    return "".join(elements) + "</g></svg>\n"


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
        f"{summary['mode']} · {summary['model']} · {summary['cases']}/{summary.get('target_cases', summary['cases'])} {summary['split']} cases ({summary.get('suite', 'all')}, status={summary.get('status', 'complete')})",
        "| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | P95 ms | Tokens |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in summary["systems"]:
        cp = f"{r['citation_precision']:.2f}" if r["citation_precision"] is not None else "n/a"
        cr = f"{r['citation_recall']:.2f}" if r["citation_recall"] is not None else "n/a"
        ca = f"{r['correct_abstention']:.2f}" if r["correct_abstention"] is not None else "n/a"
        lines.append(
            f"| {r['system']} | {r['top1']:.3f} | {r['macro_f1']:.3f} | {cp} | {cr} | {ca} | {r['false_diagnosis']:.3f} | {r['p95_ms']:.2f} | {r['tokens']} |"
        )
    failures = [r for r in records if r["truth"] != r["diagnosis"]]
    lines.extend(
        [
            "",
            "## Failure analysis",
            f"{len(failures)} wrong or failed trials out of {len(records)}. See trials.json for predictions and expected citations.",
        ]
    )
    if failures:
        by_type: dict[str, int] = {}
        for f in failures:
            key = f"{f['system']} / {f.get('challenge_type', 'unknown')}"
            by_type[key] = by_type.get(key, 0) + 1
        for key, count in sorted(by_type.items()):
            lines.append(f"- {key}: {count}")
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "latency.svg").write_text(
        _svg_bar_chart(
            "P95 investigation latency (ms)", summary["systems"], lambda r: r["p95_ms"], " ms"
        ),
        encoding="utf-8",
    )
    (out / "accuracy.svg").write_text(
        _svg_bar_chart(
            "Top-1 diagnosis accuracy (%)", summary["systems"], lambda r: r["top1"] * 100, "%", "#255fb1"
        ),
        encoding="utf-8",
    )


def refresh_comparison_index():
    results_root = ROOT / "benchmarks/results"
    candidates = [
        ("deterministic_v1", results_root / "deterministic/v1/summary.json"),
        ("deterministic_v2", results_root / "deterministic/v2/summary.json"),
        ("deterministic_all", results_root / "deterministic/summary.json"),
        ("live_v1", results_root / "live/v1/summary.json"),
        ("live_v2", results_root / "live/v2/summary.json"),
        ("live_model", results_root / "live/summary.json"),
    ]
    rows = []
    report_lines = [
        "# TracePilot AI Evaluation Report",
        "",
        "Deterministic test-double baselines are separated strictly from live LLM evaluations.",
        "",
    ]
    for label, path in candidates:
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        report_lines.extend(
            [
                f"## {label} ({data['mode']} · {data['model']} · {data['cases']}/{data.get('target_cases', data['cases'])} {data['split']} cases)",
                "",
                "| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | Mean calls | P95 ms | Tokens |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for s in data["systems"]:
            rows.append(
                {
                    "run": label,
                    "mode": data["mode"],
                    "model": data["model"],
                    "cases": data["cases"],
                    **s,
                }
            )
            cp = f"{s['citation_precision']:.2f}" if s["citation_precision"] is not None else "n/a"
            cr = f"{s['citation_recall']:.2f}" if s["citation_recall"] is not None else "n/a"
            ca = f"{s['correct_abstention']:.2f}" if s["correct_abstention"] is not None else "n/a"
            report_lines.append(
                f"| {s['system']} | {s['top1']:.3f} | {s['macro_f1']:.3f} | {cp} | {cr} | {ca} | {s['false_diagnosis']:.3f} | {s['mean_calls']:.1f} | {s['p95_ms']:.2f} | {s['tokens']} |"
            )
        report_lines.append("")
    if not (results_root / "live/summary.json").exists():
        report_lines.extend(
            [
                "## Live model status",
                "",
                "Live model evaluation is pending or incomplete (`benchmarks/results/live/summary.json`).",
                "",
            ]
        )
    if rows:
        with (results_root / "comparison.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    (results_root / "evaluation-report.md").write_text("\n".join(report_lines), encoding="utf-8")


if __name__ == "__main__":
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], default="test")
    parser.add_argument("--suite", choices=["v1", "v2", "all"], default="all")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--retrieval-eval", action="store_true")
    parser.add_argument("--rpm", type=float, default=8.0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.retrieval_eval:
        comp = retrieval_comparison()
        out_dir = args.output or (ROOT / "benchmarks/results")
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "retrieval_comparison.json").write_text(
            json.dumps(comp, indent=2) + "\n", encoding="utf-8"
        )
        lines = [
            "# Retrieval Ablation Evaluation",
            f"Total labelled queries: {comp['queries']}",
            "",
            "| Mode | Recall@3 | Recall@5 | MRR | Lexical MRR | Semantic MRR | Semantic Recall@3 | Mean ms |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for name, row in comp["modes"].items():
            lm = f"{row['lexical_mrr']:.3f}" if row["lexical_mrr"] is not None else "—"
            sm = f"{row['semantic_mrr']:.3f}" if row["semantic_mrr"] is not None else "—"
            sr = f"{row['semantic_recall_at_3']:.3f}" if row["semantic_recall_at_3"] is not None else "—"
            lines.append(
                f"| {name} | {row['recall_at_3']:.3f} | {row['recall_at_5']:.3f} | {row['mrr']:.3f} | {lm} | {sm} | {sr} | {row['mean_ms']:.2f} |"
            )
        (out_dir / "retrieval_comparison.md").write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )
        print(json.dumps(comp, indent=2))
        raise SystemExit(0)
    if args.live:
        from backend.providers import settings

        if settings()["provider"] == "demo":
            parser.error("Select a live provider before using --live")
    labels = [
        r
        for r in json.loads((ROOT / "benchmarks/labels.json").read_text(encoding="utf-8"))
        if r["split"] == args.split and (args.suite == "all" or r.get("tier", "v1") == args.suite)
    ]
    if args.smoke:
        labels = _select_smoke_labels(labels)
    budget_plan = estimate_budget(len(labels))
    if args.plan_only:
        print(json.dumps(budget_plan, indent=2))
        raise SystemExit(0)
    if args.output:
        out = args.output
    elif args.smoke or args.split == "dev":
        out = ROOT / (
            ".runtime/benchmark-"
            + args.split
            + "-"
            + args.suite
            + ("-smoke" if args.smoke else "")
            + ("-live" if args.live else "")
        )
    elif args.live:
        out = ROOT / (
            "benchmarks/results/live"
            if args.suite == "all"
            else f"benchmarks/results/live/{args.suite}"
        )
    else:
        out = ROOT / (
            "benchmarks/results/deterministic"
            if args.suite == "all"
            else f"benchmarks/results/deterministic/{args.suite}"
        )
    delay_s = (60.0 / args.rpm) if args.live and args.rpm > 0 else 0.0
    checkpoint = out / "checkpoint.jsonl" if args.live else None
    summary, records = asyncio.run(
        run(args.split, args.smoke, args.live, args.suite, checkpoint_path=checkpoint, delay_s=delay_s)
    )
    save(out, summary, records)
    if not args.smoke and args.split == "test" and not args.output:
        if not args.live and args.suite == "all":
            save(ROOT / "benchmarks/results", summary, records)
        refresh_comparison_index()
    print(json.dumps({"budget_estimate": budget_plan, **summary}, indent=2))
