# Trade-offs to defend

- Replaying deterministic fixtures makes CI inexpensive. It cannot measure live-model quality or generalization to new language.
- A small static corpus makes exact vector ranking practical. Scaling the corpus needs a separate index and recall study.
- The lightweight profile uses in-process read tools for startup speed. The full worker uses SDK stdio and pays process startup cost.
- Durable per-node snapshots simplify replay. They increase write amplification and can repeat a model call after a crash.
- The report gate requires a known cause and corroborating evidence. This reduces unsupported diagnoses and makes paraphrases or new causes more likely to abstain.
- The dashboard builds once and shares the API origin. Operators rebuild the export after UI edits.

For an interview, choose one trade-off, show its code path and propose a measurable experiment.
