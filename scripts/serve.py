"""Local launcher with an owner-only stop file for graceful worker shutdown."""

import asyncio
import os
from pathlib import Path

import uvicorn


async def serve():
    port = int(os.getenv("TRACEPILOT_LOCAL_PORT", "8000"))
    flag = Path(f".runtime/stop-{port}.flag")
    flag.unlink(missing_ok=True)
    server = uvicorn.Server(uvicorn.Config("backend.main:app", host="127.0.0.1", port=port))
    task = asyncio.create_task(server.serve())
    while not task.done():
        if flag.exists():
            server.should_exit = True
            flag.unlink(missing_ok=True)
        await asyncio.sleep(0.25)
    await task


if __name__ == "__main__":
    asyncio.run(serve())
