# Architecture

The incident API owns immutable fixture observations. A worker advances a bounded LangGraph and commits evidence, budget and timeline at step boundaries. The browser consumes the event stream and can approve a named isolated recovery test. Evaluation reads labels in a separate process.

```mermaid
flowchart LR
UI[Browser] --> API[FastAPI]
API --> Store[(SQLite or PostgreSQL)]
API --> Worker
Worker --> Graph[LangGraph]
Graph --> Provider
Graph --> MCP[Fixture tools]
MCP --> Index[Hybrid document index]
Worker --> Store
```

Design references: [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api), [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk), [Next.js installation](https://nextjs.org/docs/app/getting-started/installation), [Gemini structured output](https://ai.google.dev/gemini-api/docs/structured-output).
