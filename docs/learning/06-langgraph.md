# Conditional graphs and checkpoint boundaries

A graph lets an investigation gather more evidence when the first source is inconclusive. START routes to the checkpoint phase. Triage leads to planning. The planner selects collection or reporting. Each collection decrements the budget and returns to planning.

## Follow the implementation

Open [backend/graph.py](../../backend/graph.py) and locate `build`. Follow the input through the code and compare the outcome.

> triage → plan → collect → plan → report

## Failure to recognize

A loop without a budget can repeat a tool indefinitely. The graph checks previously completed names and remaining capacity.

## Interview practice

**What does a node return?** A state update, which LangGraph merges before choosing the next edge.

**How does recovery select a starting node?** The stored phase is the destination of the last committed step.

**Why have a terminal report node?** It applies the same application-level citation rules regardless of provider.

## Exercise

Trace the budget-one test and draw every state transition.

## Revision note

A state update, which LangGraph merges before choosing the next edge.
