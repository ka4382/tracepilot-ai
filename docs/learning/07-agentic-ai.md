# Tool selection and replanning

The next observation depends on what the investigation already found. The deterministic policy starts with logs. Recognizable symptoms prioritize a supplied release diff. Sparse observations trigger metrics and historical context. Live providers choose among remaining tool names.

## Follow the implementation

Open [backend/providers.py](../../backend/providers.py) and locate `demo`. Follow the input through the code and compare the outcome.

> A checkout wait → inspect_supplied_diff; no matching runtime clue → get_service_metrics

## Failure to recognize

Giving the model execution authority would allow document instructions to alter policy. Tool names and budgets are enforced outside the provider.

## Interview practice

**How do you distinguish the demo from model-driven planning?** The UI identifies DEMO MODE. Live adapters request an explicit model decision on each planning pass.

**Can an agent always improve accuracy?** The deterministic comparison tied on accuracy and the additional tools increased latency.

**Why track used tools?** It prevents a planner from consuming its budget repeating the same read.

## Exercise

Describe a better next tool for ambiguous incidents and test that choice with a controlled fixture.

## Revision note

The UI identifies DEMO MODE. Live adapters request an explicit model decision on each planning pass.
