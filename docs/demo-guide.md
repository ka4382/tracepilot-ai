# Five-minute demonstration

1. Start the local profile using the README. Open **Overview** and select **Investigate sample**. The badge identifies the deterministic provider.
2. In the investigation workspace, inspect the request trace and release manifest. The booking service waited three seconds for a connection while query execution stayed near four milliseconds. The pool limit dropped from 24 to 2 before the incident.
3. Open the report, follow both citation IDs back to the evidence inspector and return to **Report**. Approve the recommendation. The predefined toy pool serves one checkout before the change and three afterward. Download the JSON export.
4. Open **New incident**, select TF-003 and start it. Compare its abstention with the first report. For a custom case, upload a small synthetic .log or .txt file. Uploaded lines alone cannot establish release causality.
5. Open **Evaluation**. All three deterministic systems tied on held-out labels. Compare the additional tool calls and latency. Open **History** to revisit either incident.

[Desktop workspace](screenshots/investigation.png) · [Mobile report](screenshots/mobile-report.png)
