# Hybrid retrieval and citations

Retrieval supplies relevant documentation that the investigator can quote by section ID. Markdown sections become chunks. BM25 ranks lexical matches, cosine ranks hashed vectors and reciprocal rank fusion adds 1/(60+rank) per list. Deduplication is by versioned section ID.

## Follow the implementation

Open [backend/retrieval.py](../../backend/retrieval.py) and locate `retrieve`. Follow the input through the code and compare the outcome.

> processor authorization payment settlement → a payment handbook section

## Failure to recognize

A document can explain a procedure without proving that today's incident had that cause. The report requires runtime and change observations.

## Interview practice

**Why combine ranks instead of scores?** BM25 and cosine use different score scales. Rank fusion avoids calibrating those scales.

**What does IDF do?** It gives more weight to terms that occur in fewer corpus documents.

**How does a citation survive an edit?** The run stores the retrieved text snapshot and versioned section ID. New ingestion produces a new ID.

## Exercise

Edit a section, restart the process and compare the old run citation with a newly retrieved ID.

## Revision note

BM25 and cosine use different score scales. Rank fusion avoids calibrating those scales.
