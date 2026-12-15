# Booking and inventory architecture

## Transaction path
The gateway forwards seat claims to booking. Booking borrows a connection, checks the seat ledger, commits the hold and publishes a receipt job. Separate connection checkout time from query execution time. Row lock waits implicate overlapping transactions.

## Inventory consistency
Compare ledger revision, cache age and invalidation subscription before adjusting balances. Releasing one seat should increase available inventory by exactly one.
