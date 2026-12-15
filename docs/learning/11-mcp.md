# Typed tools across a process boundary

MCP gives the investigator a standard way to discover and call tools. The parent writes one scoped snapshot to a temporary directory, starts the SDK stdio server and opens a ClientSession. The integration test discovers tools, reads logs and exercises a scoped verification grant.

## Follow the implementation

Open [backend/mcp_client.py](../../backend/mcp_client.py) and locate `session`. Follow the input through the code and compare the outcome.

> list_tools → search_logs; call_tool(search_logs) → validated evidence records

## Failure to recognize

Protocol envelopes can differ for object and list responses. The integration test caught a singleton verification payload decoded as a list.

## Interview practice

**Who selects the fixture scope?** The parent process, before the model can call any tool.

**Can a tool name grant approval?** Approval is a separate parent-controlled capability. The unapproved MCP verification call fails.

**Why exercise a real subprocess?** An in-process unit test cannot detect transport negotiation or response-envelope mismatches.

## Exercise

Run tests/test_mcp.py and compare the allowed and refused verification calls.

## Revision note

The parent process, before the model can call any tool.
