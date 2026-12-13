# Roadmap: from today to done

**Snapshot:** Sunday 13 December 2026. **Next working day:** Monday 14 December. **Minimum version
due:** Wednesday 16 December. **Checkpoint for the full version:** Tuesday 22 December.

This file tracks what is done, what is next and what blocks it. It links to the documents that hold
the detail instead of repeating them:

- [Plan](PLAN-2026-12.md): what to build, each day's pass condition (section 5), the cut order and
  the open decisions (section 9).
- [Decision register](DECISIONS.md): every decision, its status and the owner's approvals.
- [Charter](adr/0001-project-charter.md): the definition of done.

**Update rule.** Change a status only with evidence, a commit or a check that ran, and name it in
the Evidence column. Update this file in the same commit as the work. A skipped check is not a pass.
Time figures here are estimates. No result appears here, or anywhere, before a committed run
([`eval-results` skill](../.agents/skills/eval-results/SKILL.md)).

**Statuses**

| Status | Meaning |
| --- | --- |
| Done | Committed, and its check ran and passed |
| Uncommitted | Written in the working tree, not committed and not reviewed |
| Not started | Nothing exists yet |
| Waiting on owner | Needs an owner decision, approval or owner-only work |
| Unknown | The record does not say |

## Where we are on 13 December

The foundations are committed, ahead of the plan: the listing generator, the database loader, BM25,
the rule parser and parsed filters, and the owner-checked stress slice. The research and the decision
record are complete to D28. Everything from Monday's plan onward is not started, and the owner's
question set, which every scored figure depends on, does not exist in the repository yet.

- **Committed and checked:** 320 invented listings; the pgvector schema and loader; BM25; the rule
  parser and parsed-filter SQL; the 300-query stress slice; research runs A to D; the decision
  register.
- **Committed on 13 December after Claude's review:** the statistics functions (`eval/stats.py`,
  D15 to D20), the plural-only BM25 row (D22) and the dependency pins in `pyproject.toml` and
  `requirements.txt`. The review's notes are task 6.9.
- **On disk, not in git:** LIMIT-small in the ignored `data/external/limit-small/` (221,179 bytes,
  dated 11 December, matching the plan). Its loader is not built.
- **Not on disk or not verified:** the embedding model is not downloaded (the Hugging Face cache on D:
  has no `hub` folder). The TEI image could not be checked, because the Docker daemon was not running.
- **Not started:** the question set (no `data/questions/`), the vector retriever, the answer step, the
  API, the metrics, the evaluation runner, the Compose services beyond `db`, and the README results.
- **Tests on 13 December:** 147 passed and 6 database tests skipped, because `DATABASE_URL` was not
  set. A skip is not a pass. The last full run with a database was 142 passed (commit `6bc6eb3`).
- **Remote:** the GitHub remote has no branches. Nothing is pushed, so every commit exists only on
  this machine.

## Finish line

The minimum version is done when every line of the charter's definition of done holds, and the
evaluation meets the `eval-results` skill's "done when".

| Charter definition of done | Status |
| --- | --- |
| Runs with one command under Docker Compose | Not started; Compose has only the database |
| `python -m eval.run` reproduces the reported figures from a committed run, with the questions and listings in the repository | Not started; no runner and no questions |
| BM25, vector retrieval and parsed filters reported with recall@k, supported-answer rate and no-match accuracy, each with its question count | Not started |
| The owner's hand-written part is in the repository, and the README says which parts were hand-written | Waiting on owner |
| The README reports only measured figures, with design targets labelled "Targets I set" | Holds today (no figures yet); recheck after the final run |

## Critical path

Most of the remaining work waits on owner work, not on code:

1. **Owner choices** (plan section 9, due Monday 14 December). The answer template needs the cited-set
   rule. The scorer needs the recall definition and the choice of hand-written part. The no-match
   decision needs its threshold written down before the frozen run.
2. **Owner's question set.** It must be written, labelled and frozen before the first scored run on
   Tuesday 15 December. If the owner keeps the blind re-label (D20), it comes at least a day after
   labelling. That means labels done on Monday and the re-label on Tuesday morning.
3. **Embedding service.** Downloading the model and passing Monday's TEI gate come before the vector
   retriever, the parsed-filter ranking and any vector figure.
4. **The scored run** comes before the Compose stack's final run and the README tables.

## Milestones

"Agent" means Claude or a subagent working under `AGENTS.md`. Owner-only work is never agent work.
Checks refer to the plan unless stated.

### M1. Foundations (Wednesday 9 to Friday 11 December)

| # | Task | Who | Check | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| 1.1 | Skeleton, seeded listing generator and manifest | Agent | §5, Thursday row | Done | `9a13450` |
| 1.2 | Schema and loader, BM25, rule parser, parsed filters, stress slice | Agent | §5, Friday row | Done | `6bc6eb3`; full pytest with a database, 142 passed |
| 1.3 | Check of the stress templates and query alias list | Owner | `AGENTS.md` exception | Done | `9c47fd9` |
| 1.4 | Search 20 generated building names to confirm none is real | Owner | §2 | Unknown | Not recorded |
| 1.5 | Friday sanity queries: three BM25 and three predicate queries chosen by the owner | Owner, then agent | §5, Friday row | Unknown | Approved 11 December (D28); `6bc6eb3` says they were not yet chosen |
| 1.6 | Research runs A to D and the decision record | Claude | `research-decision` skill | Done | `1595fd5`, `289b139`, `a2e2a3e` |

### M2. Owner decisions (due Monday 14 December)

The options and recommendations are in plan section 9. Record each choice there, and update its row
in the decision register in the same commit.

| # | Decision | Who | Status |
| --- | --- | --- | --- |
| 2.1 | Which part to write by hand (no-match decision recommended), and its threshold | Owner | Waiting on owner |
| 2.2 | Primary recall@k definition (D19) | Owner | Waiting on owner |
| 2.3 | Cited-set rule (D26) | Owner | Waiting on owner |
| 2.4 | Label protocol and route (D20, D25) | Owner | Waiting on owner |
| 2.5 | Development phrase list for embedding linking, or leave linking in the backlog (D23) | Owner | Waiting on owner; the default is the backlog |

### M3. Embedding service and vector retrieval (Monday 14 December)

| # | Task | Who | Depends on | Check | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| 3.1 | Download `Qwen/Qwen3-Embedding-0.6B` at the pinned revision into the D: cache | Agent (approved 11 December) | — | File sizes equal plan §8 | Not started | No `hub` folder on 13 December |
| 3.2 | Pull the TEI image `cpu-1.10.1` by digest | Agent (approved 11 December) | Docker running | Digest equals plan §8 | Unknown | Docker daemon not running on 13 December |
| 3.3 | TEI service on the CPU profile, `MAX_BATCH_REQUESTS=1` (a heavy run, with the capacity check) | Agent | 3.1, 3.2 | Starts cleanly | Not started | |
| 3.4 | TEI gate, five checks (D21) | Agent | 3.3 | §5, Monday row. If a check fails, the vector rows are not run; fallbacks other than `MKL_ENABLE_INSTRUCTIONS=AVX2` need approval | Not started | |
| 3.5 | Vector cache under `eval/cache/`, keyed by a hash of the listing text (D5) | Agent | 3.4 | Repeat calls give identical vectors | Not started | |
| 3.6 | Vector retriever at 1,024 and 256 dimensions, exact search (D1, D6) | Agent | 3.5 | `EXPLAIN` shows a sequential scan; title-query top-1 check | Not started | |
| 3.7 | Rank parsed-filter results by vector similarity, with the vector fallback | Agent | 3.6 | Fallback count logged | Not started | Until then, results are ranked by `listing_id` |

### M4. Answer step and API (Monday 14 December)

| # | Task | Who | Depends on | Check | Status |
| --- | --- | --- | --- | --- | --- |
| 4.1 | Template answer: drop sold and let listings, one sentence per cited listing | Agent | 2.3 | Every citation is an existing ID | Not started |
| 4.2 | No-match decision, `src/answer/no_match.py` | Owner if chosen in 2.1, otherwise agent | 2.1 | Threshold written down before the frozen run | Waiting on owner |
| 4.3 | FastAPI `/ask` and `/health` | Agent | 4.1, 4.2 | Every `/ask` citation is an existing ID | Not started |
| 4.4 | Unmapped-phrase log written to file | Agent | — | Log written (the parser already returns unmapped phrases) | Not started |

### M5. Question set (owner; frozen before the first scored run on Tuesday 15 December)

| # | Task | Who | Depends on | Check | Status |
| --- | --- | --- | --- | --- | --- |
| 5.1 | Write at least 60 questions (80 welcome) in `data/questions/questions.csv`, using plan §3's mix and including numeric, negated and transliterated phrasings | Owner | — | Count and mix checked | Not started |
| 5.2 | Label the expected IDs, recording the route in `notes` | Owner | 5.1, 2.4 | Every row has `labelled_by` | Not started |
| 5.3 | Blind re-label of 15 to 20 questions, at least a day later, if the protocol keeps it | Owner | 5.2 | Agreement reported with its denominator | Not started |
| 5.4 | Freeze: commit and record the file hash | Owner, then agent | 5.3 | `eval-results`: frozen by file hash | Not started |

### M6. Evaluation runner and first scored run (Tuesday 15 December)

| # | Task | Who | Depends on | Check | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| 6.1 | Review and commit the statistics code, the plural-only BM25 row and the dependency pins. The plural row must be committed before the frozen run (D22) | Claude | — | Claude's review; unit tests; `ruff check`; `ruff format --check`. The database tests do not cover these files | Done | Commits of 13 December (`git log`); 147 passed, 6 database tests skipped |
| 6.2 | recall@k scorer, `eval/metrics.py` | Owner if chosen in 2.1, otherwise agent | 2.1, 2.2 | Three hand-computed unit tests | Not started | |
| 6.3 | Other metrics: supported answers, no-match, the D26 figures, ceilings and the count with \|E\| > k, fragility, Appendix F | Agent | 6.1, 2.3 | Three hand-computed unit tests per metric | Not started | |
| 6.4 | Pre-run declarations: metrics, frozen data hash, comparisons, uncertainty | Agent drafts, owner confirms | M2, 5.4 | `eval-results` skill, "Before the run" | Not started | |
| 6.5 | Runner `python -m eval.run`, writing `eval/runs/<run-id>/` with results, summary, config, code commit, data hashes, versions, hardware and command | Agent | M3, M4, 6.2 to 6.4 | §5, Tuesday row | Not started | |
| 6.6 | Second run on this machine gives a byte-identical `results.json` | Agent | 6.5 | §5, Tuesday row | Not started | |
| 6.7 | Stress slice scored by conjunct count, labelled "generated from templates" | Agent | 6.5 | §4 | Not started | |
| 6.8 | LIMIT-small loader and run (optional; first cut if time runs short) | Agent | 3.6 | Refuses to run if the files are absent | Not started | Data on disk since 11 December |
| 6.9 | Act on the review notes for `eval/stats.py`. (a) The hand-arithmetic test computes its expected p and interval with the module's own functions. (b) The fragility test does not check that the count is the smallest. (c) `fragility_count` returns the number of favouring items even if the threshold is never reached. (d) The constant non-zero case reports the interval [c, c], which D15 does not declare | Claude; owner for (d) | 6.1 | Each note fixed, or accepted with a reason, before the runner uses the functions | Not started | Review of 13 December |

### M7. Stack, final run and README (Wednesday 16 December)

| # | Task | Who | Depends on | Check | Status |
| --- | --- | --- | --- | --- | --- |
| 7.1 | Compose stack: database, TEI (CPU by default, GPU profile optional), API, health checks | Agent | 3.3, 4.3 | `docker compose up --wait` healthy; `GET /health` returns 200 | Not started |
| 7.2 | Final committed run of all four configurations | Agent | M6, 7.1 | `eval-results` skill, "Commit" | Not started |
| 7.3 | One failure from the run: fix it and rerun, with both runs committed | Agent | 7.2 | §5, Wednesday row | Not started |
| 7.4 | README: results tables from the run, the LIMIT section, metric definitions, what was hand-written, limits | Agent; owner checks | 7.2 | A script confirms the README figures equal `summary.md` | Not started |
| 7.5 | `pytest` and `ruff` pass; `docker compose down -v`; leftover containers removed | Agent | 7.2 | §5, Wednesday row | Not started |

### M8. Checkpoint and after (from 22 December)

| # | Task | Who | Status |
| --- | --- | --- | --- |
| 8.1 | Decide the full version at the checkpoint; candidates are in plan §7 | Owner | Not started |
| 8.2 | Authorise a push to the GitHub remote, which has no branches yet | Owner | Waiting on owner |

## Owner-only work

These never go to an agent:

- writing and labelling the questions;
- the hand-written part and its threshold;
- any download beyond the approved items (decision register, Owner approvals);
- any push or publication, paid API use, or third-party message.

## Risks

- **The question set is the critical path.** On 13 December it is not started, and the freeze is due
  on Tuesday. Without it there is no scored run.
- **Monday carries M3 and M4 as well as the owner's decisions.** By the research's estimate (not a
  measurement), Tuesday is about half a day heavier than first planned.
- **TEI has never been run on this AMD CPU (D21).** If the gate fails, the vector rows are not run
  until an approved fallback works.
- **When work slips, cut in the order set in the plan,** section 5, "Risk": the D26 figures (3) and
  (4) first, then the plural-only BM25 row. LIMIT-small is the first cut if Wednesday slips.
- **Nothing is pushed,** so the repository exists only on this machine.

## Change log

- 13 December 2026: created by Claude from the state of the repository on that day. Later the same
  day, 6.1 done, with the review notes added as 6.9.
