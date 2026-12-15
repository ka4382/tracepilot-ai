# Ninety-second pitch

Start with a checkout timeout. One log shows that obtaining a database connection took three seconds, while the query itself took milliseconds. A second observation shows that the release reduced the pool from 24 to two. TracePilot uses those two independent observations to support the diagnosis. A reviewer can replay a small isolated pool test and export the evidence.

Explain the engineering boundary. FastAPI accepts the incident, a worker advances a typed LangGraph, and each step commits a checkpoint with its event. MCP exposes a small set of fixture tools. Runbooks add context through BM25 and vector ranks merged by reciprocal rank fusion. A client reconnecting to the event stream can recover missed steps.

Finish with the evidence. The dataset has 60 fixtures and 12 abstention cases. On the held-out deterministic benchmark, all three designs tied. The graph used more calls and had higher latency. A paid model benchmark is a separate experiment. Development was AI-assisted; demonstrate your understanding by walking through the report gate and its tests.
