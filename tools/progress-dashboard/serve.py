"""Serve only the local project progress page and a fixed status JSON endpoint."""

import json
import re
import subprocess
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def snapshot():
    data = json.loads((HERE / "status.json").read_text())
    milestones = []
    for section in (ROOT / "TASKS.md").read_text().split("\n## ")[1:]:
        title, body = section.split("\n", 1)
        weight = int(re.search(r"\((\d+)%\)", title).group(1))
        done = body.count("- [x]")
        total = done + body.count("- [ ]")
        milestones.append(
            {"phase": title, "done": done, "total": total, "points": weight * done / total}
        )
    log = subprocess.run(
        ["git", "log", "-30", "--format=%h %s"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    elapsed = datetime.fromisoformat(data["updated"]) - datetime.fromisoformat(data["started"])
    return {
        **data,
        "elapsed_minutes": round(elapsed.total_seconds() / 60, 1),
        "milestones": milestones,
        "verified_percent": sum(m["points"] for m in milestones),
        "history": log,
        "issues": (ROOT / "docs/known-issues.md").read_text(encoding="utf-8"),
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body = (HERE / "index.html").read_bytes()
            kind = "text/html"
        elif self.path == "/status.json":
            body = json.dumps(snapshot()).encode()
            kind = "application/json"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("Development progress: http://127.0.0.1:8090", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8090), Handler).serve_forever()
