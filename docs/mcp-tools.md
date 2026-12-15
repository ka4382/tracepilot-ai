# TicketFlow MCP tools

Run `TRACEPILOT_TOOLS=mcp` to use the SDK stdio transport. The local default calls the same read implementation in process. The worker creates a per-run scope file and starts the child with a reduced environment. The child reads only its supplied snapshot and the project knowledge index. MCP arguments accept a bounded query string.

| Tool | Result |
|---|---|
| search_logs | Scoped log rows ranked by query overlap, with request IDs where available |
| get_service_metrics | Window comparisons from the fixture monitor |
| inspect_supplied_diff | Supplied release-change observations and fixture revision excerpts |
| get_service_dependencies | Fixture topology |
| get_incident_timeline | Time-ordered fixture observations |
| retrieve_evidence | One matching immutable observation ID |
| retrieve_runbooks | Ranked technical documentation |
| search_historical_incidents | Curated historical training sections |
| run_approved_verification | Before, after, expected and pass status for a parent-granted toy check |

The model read allowlist excludes the verification tool. The review API calls the same predefined check in process after a valid review transition. The SDK integration test grants the subprocess exactly one check and exercises the denial and success paths. Use `python -m pytest tests/test_mcp.py -q` inside the project environment.
