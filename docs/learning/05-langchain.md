# LangChain ecosystem and provider boundaries

An integration library can normalize model interfaces while an application retains execution policy. LangGraph depends on LangChain Core. TracePilot calls Gemini, OpenAI and Ollama HTTP APIs directly. Their different response shapes converge into the same Decision object and usage fields.

## Follow the implementation

Open [backend/providers.py](../../backend/providers.py) and locate `Decision`. Follow the input through the code and compare the outcome.

> Gemini candidates and OpenAI choices → Decision(tool, query, hypotheses)

## Failure to recognize

Abstraction can hide provider errors or token accounting. The three adapter tests verify each native response envelope.

## Interview practice

**Does TracePilot use a LangChain chat-model wrapper?** Its active provider path uses HTTPX and Pydantic. LangGraph supplies orchestration.

**How would a LangChain chat model fit?** Implement the same decide contract, translate structured output and usage, and keep the existing permission checks.

**What would you test before replacing an adapter?** Retry bounds, JSON validation, known tool selection, token usage and explicit failures.

## Exercise

Sketch an adapter using a chat model's structured-output interface and compare its envelope to the existing tests.

## Revision note

Its active provider path uses HTTPX and Pydantic. LangGraph supplies orchestration.
