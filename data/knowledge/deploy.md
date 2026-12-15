# Deployment configuration

## Release ordering
Record the manifest revision and migration ledger. Deploy additive columns before new writers. Verify required environment mappings at startup.

## Runtime limits
Compare memory quota, peak resident bytes, batch size and restart timestamps. Route timeouts should accommodate healthy downstream latency.
