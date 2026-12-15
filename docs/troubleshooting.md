# Troubleshooting

| Symptom | Check | Resolution |
|---|---|---|
| Dashboard only shows API link | frontend/out/index.html exists before startup | Build frontend, then restart |
| Browser test cannot start Chromium | Chrome installation or Playwright browsers | Run npx playwright install chromium inside frontend |
| Provider checkpoint failed | Open timeline and settings, inspect model identifier and configuration | Correct configuration and start a fresh incident to pick up the new provider identity |
| No Compose engine | docker info | Start local Docker Desktop and wait for readiness |
| Job stays queued | Redis health and worker logs | Restore broker/worker; the sweeper requeues pending work |
| Running job after restart | Last update and lease expiry | Wait up to 95 seconds for reclaim |
| Review returns 409 | Current status and event history | Reload. Review is available once per awaiting-review state |
| Citations missing for uploaded logs | Independently supplied causal observations | Inspect the abstention. Upload text alone is insufficient for a supported deployment diagnosis |
| Wrong vector results after editing a runbook | Current section ID and worker process | Restart to refresh process caches and reindex versioned sections |
| PowerShell script execution restricted | Current shell policy | Run the equivalent cross-platform commands in the README |
