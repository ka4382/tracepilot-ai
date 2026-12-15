"""Exercise a local demo through its public API. Write only one synthetic incident."""

import argparse
import time
from urllib.parse import urlsplit

import httpx


def smoke(url):
    if urlsplit(url).hostname not in ("127.0.0.1", "localhost"):
        raise ValueError("Use a loopback TracePilot instance")
    with httpx.Client(base_url=url, timeout=10) as client:

        def request(method, path, **kw):
            r = client.request(method, path, **kw)
            r.raise_for_status()
            return r.json()

        config = request("GET", "/api/settings")
        if config["provider"] != "demo":
            raise ValueError("Smoke verification requires demo mode")
        incident = request("POST", "/api/incidents", json={"scenario": "TF-001"})
        row = request("POST", f"/api/incidents/{incident['id']}/investigate")
        base = "/api/investigations/" + row["id"]
        for _ in range(180):
            row = request("GET", base)
            if row["status"] not in ("running", "queued"):
                break
            time.sleep(0.5)
        if row["status"] != "awaiting_review":
            raise RuntimeError(str(request("GET", base + "/timeline")[-1]))
        assert row["state"]["report"]["diagnosis"] == "pool_capacity"
        assert any(e["kind"] == "document" for e in row["state"]["evidence"])
        done = request("POST", base + "/review", json={"decision": "approved"})
        assert done["state"]["verification"]["passed"]
        assert request("GET", base + "/export")["events"][-1]["step"] == "review"
        print(config, row["id"], "verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url", nargs="?", default="http://127.0.0.1:8010")
    smoke(parser.parse_args().url)
