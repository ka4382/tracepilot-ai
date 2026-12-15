# Representing text numerically

Similar words can place two texts near each other in a numeric space. The local encoder hashes terms into 192 bins and normalizes the vector. Dot products between unit vectors equal cosine similarity. This lightweight encoder captures term overlap and can suffer collisions.

## Follow the implementation

Open [backend/retrieval.py](../../backend/retrieval.py) and locate `embedding`. Follow the input through the code and compare the outcome.

> Payment authorization text → a 192-dimensional unit vector; empty text → a zero vector

## Failure to recognize

Synonyms with no shared terms can be missed. A learned sentence encoder is an extension and needs a versioned reindex.

## Interview practice

**Why normalize vectors?** It reduces length effects and makes cosine comparison a dot product.

**What is a hash collision?** Distinct terms can occupy the same dimension and create false similarity.

**How would you evaluate a new encoder?** Use a frozen labelled query set and measure ranking improvement, latency and index migration cost.

## Exercise

Add a paraphrased query with minimal word overlap and inspect the top three results.

## Revision note

It reduces length effects and makes cosine comparison a dot product.
