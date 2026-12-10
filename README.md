# Property enquiry eval

A measured property-enquiry assistant. It answers buyer and tenant questions over 300+ invented
UAE listings, cites the listings it used, and says so when nothing matches. Each answer is scored
against a set of questions written and checked by hand, so retrieval and answer quality are
reported as numbers that anyone can re-run.

Status: in progress. The invented listings, the generated stress slice, the database loader and
the keyword and parsed-filter retrievers are built. The question set, the vector
retriever and the evaluation runner are not built yet.

## What this will show

- Recall@k for a keyword baseline, compared with pgvector embeddings, on 60-80 hand-written questions.
- Whether each answer is supported by the listings it cites.
- Correct "no match" answers, including questions about stale (sold or let) listings.
- Full version only: hybrid search with a reranker, agent tool calls with human approval on every
  write, latency at the median and 95th percentile, and cost per question. Target I set: zero
  unapproved writes.

Every figure will come from a committed evaluation run, reported with its question count. No
result is reported yet.
