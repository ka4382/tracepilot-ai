# Known limitations

- The demonstrated workload is synthetic. The deterministic provider is coupled to seeded vocabulary; 20/20 on its fixtures does not measure real-model or operational accuracy.
- Local vector generation uses feature hashing. There is no downloaded sentence-transformer model, learned reranker or claim of semantic generalization.
- The cause taxonomy and independent runtime/change gate are deliberately conservative. Custom upload-only incidents generally abstain. Confidence is a qualitative support category.
- Live adapters have contract, retry and schema tests. No metered requests or external Langfuse ingestion were performed. Cost estimates stay null.
- Human approval verifies a predefined, isolated toy component where available. Reviewing other diagnoses records the decision without an executable replay.
- Each graph update copies a JSON checkpoint. The metrics endpoint scans saved checkpoints. These operations need workload testing before high-volume use.
- Durable leases support retry after interruption. A remote read or paid model call could repeat if its result arrives just before an uncommitted process crash.
- Both supported profiles assume one trusted local operator. External access requires authentication, tenant isolation, quotas and operational hardening.
- The static UI requires rebuilding after changes. Linux Compose startup and a real worker investigation were verified; GitHub-hosted CI awaits authorized publication.
