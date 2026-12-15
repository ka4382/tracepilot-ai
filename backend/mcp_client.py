"""Use MCP stdio without exposing the database, secrets or answer keys to tools."""

import asyncio
import json
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from backend.catalog import ROOT


@asynccontextmanager
async def session(rows, approved=None):
    with TemporaryDirectory() as directory:
        scope = Path(directory) / "scope.json"
        scope.write_text(json.dumps(rows), encoding="utf-8")
        env = {"TRACEPILOT_SCOPE": str(scope), "PYTHONPATH": str(ROOT), "PYTHONUTF8": "1"}
        if approved:
            env["TRACEPILOT_APPROVED_CHECK"] = approved
        if os.getenv("TRACEPILOT_VECTOR") == "postgres":
            env.update(TRACEPILOT_VECTOR="postgres", TRACEPILOT_DB=os.environ["TRACEPILOT_DB"])
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "mcp_server.server"], env=env, cwd=str(ROOT)
        )
        async with stdio_client(params) as streams, ClientSession(*streams) as client:
            await client.initialize()
            yield client


async def call(client, name, args):
    result = await asyncio.wait_for(client.call_tool(name, args), timeout=15)
    if result.isError:
        raise RuntimeError("MCP tool rejected request")
    data = result.structuredContent
    if data is not None:
        return data.get("result", data)
    items = [json.loads(part.text) for part in result.content if part.type == "text"]
    return items[0] if name == "run_approved_verification" and len(items) == 1 else items
