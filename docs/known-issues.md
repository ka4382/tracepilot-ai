# Verification boundaries

| Item | Current status | What would verify it |
|---|---|---|
| Live model execution and real-model accuracy | No available configured model, no paid calls authorized | Configure a suitable local model, or separately authorize metered calls with an API credential. Run a separate live evaluation. |
| Hosted Langfuse ingestion | Export contract tested with HTTP test doubles | Configure an authorized endpoint, secret and project ID and inspect a metadata-only trace. |
| Hosted CI | Workflow committed locally; publication requires separate approval | Publish the verified branch and inspect the resulting Actions jobs. |
| External multi-user deployment | Local single-operator scope | Implement authenticated tenancy, enforce ownership and verify cross-tenant denial. |

Docker was unavailable inside the initial sandbox check. The host engine subsequently passed two full-stack investigations. Windows setup and the clean npm install completed. The MCP singleton envelope and benchmark failure-denominator issues have regression coverage.
