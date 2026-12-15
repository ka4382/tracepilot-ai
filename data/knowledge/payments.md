# Payment integration handbook

## Authorization boundary
Compare processor response codes, upstream status and both regions. Correlate a payment key across retries. Distinct ledger entries for one key warrant an idempotency review.

## Contract tests
Validate amount type, minor-unit exponent and invoice agreement before settlement. A successful HTTP response can still violate the payment schema.
