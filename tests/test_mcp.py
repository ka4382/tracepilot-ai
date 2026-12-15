import asyncio

import pytest

from backend.catalog import get_fixture
from backend.mcp_client import call, session


def test_stdio_contract():
    async def run():
        rows = get_fixture("TF-001")["evidence"]
        async with session(rows) as client:
            assert "search_logs" in {t.name for t in (await client.list_tools()).tools}
            found = await call(client, "search_logs", {"query": "checkout"})
            assert {r["id"] for r in found} == {r["id"] for r in rows if r["kind"] == "log"}
            with pytest.raises(RuntimeError):
                await call(client, "run_approved_verification", {"check": "pool_capacity"})
        async with session([], approved="pool_capacity") as client:
            assert (await call(client, "run_approved_verification", {"check": "pool_capacity"}))[
                "passed"
            ]

    asyncio.run(run())
