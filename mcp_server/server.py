"""MCP stdio server. Its parent supplies one immutable fixture scope."""

import json
import os
from pathlib import Path
from typing import Annotated

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from backend.domain import Evidence
from backend.tools import TOOLS, execute
from simulator.checks import verify

server = FastMCP("TicketFlow fixture inspector")


def scoped():
    return [
        Evidence.model_validate(row).model_dump()
        for row in json.loads(Path(os.environ["TRACEPILOT_SCOPE"]).read_text(encoding="utf-8"))
    ]


def register(name):
    def read(query: Annotated[str, Field(max_length=2000)] = "") -> list[Evidence]:
        return [Evidence.model_validate(row) for row in execute(name, scoped(), query)]

    server.tool(name=name, description=f"Read scoped TicketFlow evidence using {name}.")(read)


for tool in TOOLS:
    register(tool)


@server.tool()
def run_approved_verification(check: str) -> dict:
    """Execute the single toy check authorized by the parent review process."""
    if check != os.getenv("TRACEPILOT_APPROVED_CHECK", "") or not check:
        raise ValueError("This check has no approval grant")
    return verify(check)


if __name__ == "__main__":
    server.run(transport="stdio")
