"""Build deterministic public fixtures and evaluator-only labels."""

import argparse
import hashlib
import json
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def generate(seed=31):
    rng = random.Random(seed)
    families = json.loads((ROOT / "simulator/families.json").read_text())
    public, truth = [], []
    for i, family in enumerate(families):
        variants = list(family["variants"])
        if i % 2 == 0:
            variants.append(["An intermittent alert needs triage", "", ""])
        for j, (title, symptom, change) in enumerate(variants):
            case = f"TF-{len(public) + 1:03d}"
            service = family["service"]
            base = datetime(2026, 4, 8, 18, tzinfo=UTC) + timedelta(hours=rng.randrange(1100))

            def row(kind, body, offset, source, case=case, service=service, base=base):
                eid = hashlib.sha256(f"{seed}/{case}/{kind}/{source}".encode()).hexdigest()[:9]
                return {
                    "id": eid,
                    "kind": kind,
                    "text": body,
                    "service": service,
                    "source": source,
                    "at": (base + timedelta(seconds=offset)).isoformat(),
                }

            rows = [
                row("log", "Heartbeat accepted for an unrelated request.", -30, "health sampler"),
                row(
                    "dependency",
                    f"{service} participates in the TicketFlow checkout path.",
                    -120,
                    "topology",
                ),
            ]
            actual = []
            if j == 2:
                mode = i % 6
                if mode == 0:
                    rows.append(
                        row(
                            "metric",
                            "Request rate and error ratio stayed inside the reference interval.",
                            8,
                            "service monitor",
                        )
                    )
                elif mode == 2:
                    rows.append(row("log", variants[0][1], 4, "sampled trace"))
                else:
                    rows.extend(
                        [
                            row("log", variants[0][1], 4, "sampled trace"),
                            row(
                                "metric",
                                "Independent replay contradicted the alert; observation window overlaps a maintenance probe.",
                                5,
                                "cross-check",
                            ),
                        ]
                    )
            else:
                actual = [
                    row("log", symptom, 4, "request trace"),
                    row("change", change, -90, "release manifest"),
                ]
                rows.extend(actual)
                rows.append(
                    row(
                        "metric",
                        f"Request p95 rose from {rng.randint(80, 120)} to {rng.randint(410, 910)} ms.",
                        9,
                        "service monitor",
                    )
                )
            rng.shuffle(rows)
            public.append({"id": case, "title": title, "service": service, "evidence": rows})
            truth.append(
                {
                    "id": case,
                    "family": family["cause"],
                    "cause": family["cause"] if actual else "abstain",
                    "evidence": [e["id"] for e in actual],
                    "split": "test" if i % 3 == 0 else "dev",
                }
            )
    return public, truth


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=31)
    args = parser.parse_args()
    for path, rows in zip(["data/incidents.json", "benchmarks/labels.json"], generate(args.seed)):
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / path).write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
