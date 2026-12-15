from simulator.checks import CHECKS, verify
from simulator.generate import generate


def test_freeze_and_isolation():
    cases, truth = generate()
    assert generate() == (cases, truth)
    assert len(cases) == len({c["id"] for c in cases}) == 60
    assert sum(t["cause"] == "abstain" for t in truth) == 12
    assert not (
        {t["family"] for t in truth if t["split"] == "dev"}
        & {t["family"] for t in truth if t["split"] == "test"}
    )
    for c, t in zip(cases, truth):
        assert set(t["evidence"]) <= {e["id"] for e in c["evidence"]}
        assert "cause" not in c and "split" not in c


def test_recovery_demonstrations():
    for name in CHECKS:
        assert verify(name)["passed"]
