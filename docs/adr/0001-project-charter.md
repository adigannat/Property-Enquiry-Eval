# ADR-0001: Project charter

**Status:** Accepted (minimum version in progress)
**Date:** 2026-12-09 (updated 2026-12-11 and 2026-12-13; accepted by the owner on 2026-12-13)
**Decision owner:** Repository owner

## Context

Employers hiring applied-AI engineers ask for measured quality: evaluation sets, recall, whether
answers are supported by their sources, correct no-match behaviour, latency and cost. The owner
has built an LLM assistant in production, but its quality figures are design targets, not
measurements, and no public code shows an evaluation. This repository closes that gap with a
system a reviewer can run.

Status of the work on 9 December 2026: nothing is built. Docker is installed and approved for local prototypes. The
build also needs a small local embedding model, whose download needs the owner's approval with its
name, source and size.

## Decision

Build a property-enquiry assistant over invented UAE listings, in two phases.

**Minimum version (about 5 working days).**
- 300+ invented listings, including stale (sold or let) ones.
- 60-80 questions written or checked by the owner, including no-match and stale cases.
- A keyword baseline (Okapi BM25), pgvector embeddings, and rule-based SQL parsed filters, compared on recall@k, supported answers and correct no-match answers.
- FastAPI, PostgreSQL with pgvector, and Docker Compose, started with one command.

**Full version (+4-5 days, not committed).**
- 120+ questions, plus 30 agent tasks with expected tool calls.
- Hybrid search with a reranker, and agent tools over MCP with human approval on every write.
- Latency at the median and 95th percentile, cost per question, and the evaluation run as a
  GitHub Actions regression gate.
- A written case study with a 60-second demo.
- The full version is decided at the 22 December 2026 checkpoint, not now.

**Owner-written parts.** The owner writes or checks every test question. The owner also writes,
by hand and without AI help, the recall@k scorer or the no-match decision, so the owner can
explain that part unaided.

## Scope

In scope: invented listings and questions generated or written in this repository and labelled as
invented; the evaluation harness; the keyword and vector retrievers; the answer and no-match logic;
the API; the Docker Compose stack.

Out of scope: real listings, client, employer or personal data; live portal scraping; an Arabic
test set (the owner cannot check Arabic, so none is labelled); fine-tuning; a hosted demo; and any
published figure before a committed evaluation run.

## Definition of done

- The minimum version runs with one command under Docker Compose.
- The evaluation command reproduces the reported figures from a committed run, with the question
  set and listing data in the repository.
- The keyword baseline, the vector retrieval and the parsed filters are reported, with recall@k,
  supported-answer rate and no-match accuracy, each with its question count.
- The owner's hand-written part (the recall@k scorer, the no-match decision, or both) is in the
  repository, and the README says which parts were hand-written.
- The README reports only measured figures. Design targets are labelled "Targets I set".

## Consequences

- The embedding-model download waits for the owner's approval, given its name, source and size.
  The owner gave it on 11 December 2026 (research D28).
- Every figure depends on the 60-80 hand-written questions, so their quality limits what the
  numbers mean. The question set is committed so that reviewers can check it.
- The full version is not committed. It is a planned extension, decided at the checkpoint.
