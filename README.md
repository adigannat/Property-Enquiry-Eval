# Property enquiry eval

A measured property-enquiry assistant. It answers buyer and tenant questions over 320 **invented** UAE
listings, cites the listings it used, and says so when nothing matches. Its purpose is to make retrieval
and answer quality a number that anyone can re-run, not a claim.

**Everything in this repository is invented.** The listings, the stress slice and the demo enquiries are
generated or written for this project, and every generated file says so. No client, employer, prospect or
personal data is used.

**Status: in progress. No scored run exists yet.** No result is reported here. Every figure will come from a
committed evaluation run and will be shown with its question count and its interval. Design targets are
labelled "Targets I set" and are never shown as results.

## What it does

Given an enquiry, the assistant:

- retrieves listings with one of four configurations: a keyword baseline (BM25, written in Python), vector
  search over Qwen3-Embedding-0.6B embeddings in pgvector at 1,024 and at 256 dimensions, and parsed filters
  (rule-based predicates such as community, bedrooms, listing type and amenities) that rank the matches by
  vector similarity;
- decides "no match" by checking the parsed requirements against each listing, with no fitted threshold;
- writes a template answer that cites the listings it used. Sold and let listings are never cited.

Sold and let listings stay in the data, labelled as stale, so that no-match and stale-listing questions can
be tested.

## What it will measure

These are planned measures. None has been computed yet.

- Recall@1, recall@3 and recall@5 for the four configurations, on a set of hand-written questions. The
  primary definition is uncapped recall, and capped recall is reported as secondary (research D34). Every
  recall figure will carry the mean ceiling beside it.
- Whether each answer is supported by the listings it cites.
- Correct "no match" answers, including questions about stale listings.
- A stress slice generated from templates, scored by the number of conjuncts. It is kept apart from the
  hand-written questions and labelled "generated from templates".
- Paired comparisons with a Holm adjustment, and the smallest difference the question count can detect
  (research D18). A difference the count cannot detect will not be ranked.
- LIMIT-small, as an optional behaviour check on the LIMIT dataset, not a contest (research D10).
- Full version only, decided at a checkpoint on 22 December 2026: hybrid search with a reranker, agent tool
  calls with human approval on every write, latency and cost. Target I set: zero unapproved writes.

## Results

No scored run exists yet, so there are no results tables. When a run is committed, its results will be added
here with the run ID, the question count and the interval for each figure. The LIMIT claims will be written
only after that run, and any claim the run does not support will be dropped (research D10, D11).

The one failure so far is in the embedding gate. Check 5 (the title-query top-1 check) failed, and an AVX2
rerun gave identical results, so the misses come from the model's ranking and not from the CPU (research D41).
The vector rows wait on a recorded decision (see Limits).

## Run it

This is not one command yet. The API service in Compose waits for the owner's approval of its Python base
image.

1. Copy `.env.example` to `.env` and set your own values. Git ignores `.env`. Compose reads `.env`. The Python
   commands read the environment, not `.env`, so set the same variables in your shell.
2. Use Python 3.15 in a virtual environment, with the packages in `requirements-dev.txt`.
3. Database: `docker compose up -d db`, then `python -m src.db.load`. This loads the listings and their cached
   vectors. `--no-vectors` loads the listings only.
4. Embeddings: `docker compose up -d tei`, then `python -m eval.tei_gate`. It runs the five-check gate on the
   served model and, when checks 1 to 4 pass, saves the listing vectors to `eval/cache/vectors.jsonl`. Then
   `python -m eval.run --embed` and `python -m eval.run --embed-stress` cache the query vectors. The embed
   phases need TEI only.
5. Scoring: `python -m eval.run --cited-set-rule verified`, or `top_k_available`. The rule is a declared
   choice (research D40). This phase needs the database only. It refuses to run until its inputs exist: the
   question file, the hand-written scorer and the gate decision file. It cannot run yet.
6. Question check: `python -m eval.questions`, once the question file exists.
   LIMIT-small (optional): put the three LIMIT-small files in `data/external/limit-small/` (Git ignores that
   folder; the data is CC-BY 4.0, from `google-deepmind/limit`), then `python -m eval.limit --embed` (TEI) and
   `python -m eval.limit` (no database). It also needs the hand-written scorer.
7. Demo: `python -m src.demo --embed` (TEI), then `python -m src.demo` (database). It writes
   [`docs/demo/DEMO.md`](docs/demo/DEMO.md).
8. API: `uvicorn src.api.app:app`, with `DATABASE_URL` and `TEI_URL` set. `GET /health` returns 200 only when
   every listing has its vector and TEI is healthy. `POST /ask` answers an enquiry. Unmapped phrases are
   written to `logs/unmapped.jsonl`; set `UNMAPPED_LOG` to change the path.
9. Tests: `pytest`, `ruff check` and `ruff format --check`. The database tests need a running database. When
   no database is set, they skip, and a skip is not a pass.

On this machine TEI and the database run one at a time, which is why the embed phases (TEI) and the scoring
phase (database) are separate commands.

## Demo

[`docs/demo/DEMO.md`](docs/demo/DEMO.md) shows what the answers look like, generated from the invented listings.
The enquiries were written for the demo and chosen to show one answer shape each. They are not a sample, not
test questions, never scored and show no metric.

## What I wrote by hand

These parts are planned and not yet written. Agents do not write or edit them.

- The test questions, their expected listing IDs, and the labels with their match criteria. They will be in
  `data/questions/questions.csv`. The owner writes and labels them (plan section 3).
- The recall@k scorer, `recall_at_k` in `eval/recall.py`. The owner hand-writes it (research D33).

The commit that adds these parts will be named here.

Everything else is AI-written: AI coding agents wrote it under the owner's direction, and the owner made the
decisions. That includes the listing and stress generators, the stress templates (the owner checked the
templates and the query alias list), the retrievers, the statistics, the runner, the no-match rule (research
D35) and the API. The owner's decisions
are recorded in [`docs/DECISIONS.md`](docs/DECISIONS.md).

## Limits

- All listings, questions and documents are invented. Results describe invented data, not real properties
  (research D13).
- Gate check 5 failed. The scoring phase refuses to run until the owner records a decision in
  `eval/gate/check5-decision.json`. If that decision is `not_run`, only BM25 is scored, because the parsed
  filters rank by the same vectors (research D41).
- The answer figures measure the retriever and the parser together. A parser miss removes a listing from an
  answer (research C24).
- The stress slice is a controlled wording test, not headline evidence (research D9).
- Vector search is exact, with no index, at this data size (research D1).
- The answers are templates, not generated text.
- One machine. TEI and the database run one at a time. No latency or cost figures exist yet.
- The Compose stack has no API service yet.
- The question set is not written yet, so no scored run is possible.

## Documents

- [Plan](docs/PLAN-2026-12.md)
- [Research and decision log](docs/RESEARCH-2026-12.md)
- [Decision register](docs/DECISIONS.md)
- [Roadmap](docs/ROADMAP.md)
- [Charter (ADR 0001)](docs/adr/0001-project-charter.md)
- [Demo](docs/demo/DEMO.md)
