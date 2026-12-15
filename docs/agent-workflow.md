# Investigation workflow

```mermaid
flowchart TD
Q[Queued checkpoint] --> T[Triage]
T --> P[Plan next observation]
P -->|unused tool and budget| C[Collect and validate evidence]
C --> P
P -->|finish or budget exhausted| R[Validate diagnosis and citations]
R -->|insufficient support| A[Abstain and complete]
R -->|supported cause| H[Interrupt for human review]
H -->|approve| V[Run mapped toy check if available]
H -->|reject| E[Record review]
V --> E
```

Each node emits a patch and next phase. The worker stores both with the event sequence in one transaction. A cancelled or failed investigation can resume from its last committed phase. Triage assigns service category and estimates severity using symptom words. These rules are intentionally simple. The report confidence is qualitative.

The deterministic policy chooses tools using observed evidence. Live adapters receive the remaining allowlist and return a typed proposal. A cause requires supporting runtime and change observations, valid references and no reported contradiction. The taxonomy and phrase-based corroboration limit transfer to novel incidents. See [graph](../backend/graph.py), [providers](../backend/providers.py) and [runtime](../backend/runtime.py).
