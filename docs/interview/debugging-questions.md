# Debugging discussion

**The browser stopped updating. Where do you look?** Compare the latest persisted version with GET /timeline, then inspect the SSE last-event cursor. A reconnect should replay events after that sequence.

**The planner calls the wrong tool. How do you reproduce it?** Export the checkpoint, record the provider and available tools, then inject the observed structured response into a mock-provider test. Verify that the policy rejects disallowed or repeated calls.

**The backend has green unit tests but MCP fails. Why?** A real stdio handshake and content envelope can differ from an in-process function return. Run tests/test_mcp.py and inspect the typed response.

**The agent is slower than single pass. Is it broken?** Compare calls, retrieval latency, graph dispatch and provider time. On the deterministic fixture the systems tie on accuracy and the agent incurs additional work.

**Why did a correct-looking claim abstain?** Check for both qualifying evidence types, supporting signal text, unresolved references and recorded contradictions in backend/graph.py.
