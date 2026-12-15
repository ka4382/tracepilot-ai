# Queue operations

## Consumer lag
Compare enqueue rate, drain rate, oldest job age and worker count. A single hot partition calls for checking partition keys before adding workers.

## Duplicate delivery
Compare processing time with the ack deadline. Consumers must handle redelivery without duplicate receipts.
