"""Small executable TicketFlow components; each run uses fresh local values."""

from datetime import UTC, datetime, timezone


def pool(fixed):
    slots = list(range(3 if fixed else 1))
    acquired = [slots.pop() if slots else None for _ in range(3)]
    return sum(item is not None for item in acquired)


def ledger(fixed):
    seen = set()
    receipts = []
    for nonce in ["cart-17", "cart-17"]:
        if fixed and nonce in seen:
            continue
        receipts.append(nonce)
        seen.add(nonce)
    return len(receipts)


def queue(fixed):
    pending = list(range(12))
    for _ in range(3):
        del pending[: 4 if fixed else 1]
    return len(pending)


def balance(fixed):
    held = 2
    return 10 - held if fixed else 10 - held - held


def reminder(fixed):
    from datetime import timedelta

    venue = timezone(timedelta(hours=5, minutes=30))
    event = datetime(2026, 4, 8, 18, 0, tzinfo=venue)
    utc = event.astimezone(UTC) if fixed else event.replace(tzinfo=UTC)
    return utc.hour * 60 + utc.minute


CHECKS = {
    "pool_capacity": (pool, 3),
    "duplicate_booking": (ledger, 1),
    "missing_idempotency": (ledger, 1),
    "queue_capacity": (queue, 0),
    "inventory_math": (balance, 8),
    "timezone_offset": (reminder, 750),
}


def verify(cause):
    fn, expected = CHECKS[cause]
    before, after = fn(False), fn(True)
    return {
        "check": cause,
        "before": before,
        "after": after,
        "expected": expected,
        "passed": before != expected and after == expected,
        "scope": "isolated toy component",
    }
