# Gateway troubleshooting

## Partial failures
Compare regional probes and upstream paths. Check path prefixes, body limits and drained targets in the route manifest.

## Retry policy
Count attempts per unique trace. Multiple retry layers multiply traffic. Review backoff policy and route budget.
