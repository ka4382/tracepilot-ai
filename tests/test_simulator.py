from simulator.checks import CHECKS, verify
from simulator.generate import generate


def test_freeze_and_isolation():
    cases, truth = generate()
    assert generate() == (cases, truth)
    assert len(cases) == len({c["id"] for c in cases}) == 108
    assert sum(t["tier"] == "v1" for t in truth) == 60
    assert sum(t["tier"] == "v2" for t in truth) == 48
    assert sum(t["cause"] == "abstain" for t in truth) == 25
    assert not (
        {t["family"] for t in truth if t["split"] == "dev"}
        & {t["family"] for t in truth if t["split"] == "test"}
    )
    for c, t in zip(cases, truth):
        assert set(t["evidence"]) <= {e["id"] for e in c["evidence"]}
        for forbidden in ("cause", "split", "family", "tier", "challenge_type"):
            assert forbidden not in c


def test_recovery_demonstrations():
    for name in CHECKS:
        assert verify(name)["passed"]
