# Roadmap: from today to done

**Snapshot:** Monday 14 December 2026. **Next working day:** Tuesday 15 December. **Minimum version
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

## Where we are on 14 December

Most of the minimum version's code from 13 and 14 December is built on `dev` and is not committed, so its
status is Uncommitted, not Done (the legend above). The research and the decision record are complete to D43.
The owner's question set, which every scored figure depends on, is not written yet. Its writing and labelling
are due on Monday, and its blind re-label and freeze on Tuesday.

- **Committed and checked:** 320 invented listings; the pgvector schema and loader; BM25; the rule
  parser and parsed-filter SQL; the 300-query stress slice; research runs A to D; the decision
  register to D32.
- **Committed on 13 December after Claude's review:** the statistics functions (`eval/stats.py`,
  D15 to D20), the plural-only BM25 row (D22) and the dependency pins in `pyproject.toml` and
  `requirements.txt`. The review's notes are task 6.9.
- **Built on 13 and 14 December, uncommitted, on `dev`:** the TEI service in `docker-compose.yml` (pinned
  image and model, `MAX_BATCH_TOKENS=2048`); `src/embeddings.py` and the vector cache `eval/cache/vectors.jsonl`;
  the vector columns and `src/retrieval/vector.py`; ranked parsed filters (`retrieve_ranked`); `src/search.py`,
  the four configurations; `src/answer/` (the no-match rule and the template answer); `src/api/app.py`;
  `src/demo.py` and `docs/demo/DEMO.md`; `src/label_sheet.py`; `eval/tei_gate.py` with its reports in
  `eval/gate/`; `eval/metrics.py`; `eval/questions.py`; `eval/run.py`, the runner, which is still in progress;
  `eval/limit.py` (LIMIT-small); `eval/stats.py` fixes from review notes 6.9 (a) to (c); and `README.md`, rewritten
  as the front page with no figures.
- **Served on 13 December, not committed:** the embedding model at its pinned revision, and the TEI CPU image.
  The gate ran on 13 December. Checks 1 to 4 passed, and check 5 failed (D41). The AVX2 rerun gave identical
  results, so the vector rows are not run until the owner decides.
- **Research:** runs E and F (D29 to D43) are in the working tree of `docs/RESEARCH-2026-12.md`, uncommitted.
- **Not built or not started:** the owner's scorer `eval/recall.py`, which the owner hand-writes (D33); the
  question set (no `data/questions/`); the README results tables. The API service in Compose waits for the owner's
  approval of its base image (AGENTS.md), so the stack check has not been run.
- **Tests on 13 December:** 147 passed and 6 database tests skipped, because `DATABASE_URL` was not
  set. A skip is not a pass. The last full run with a database was 142 passed (commit `6bc6eb3`).
- **Tests on 14 December (the parent's check on the working tree):** `ruff check`, `ruff format --check` and
  `pytest` ran with 323 passed and 19 database tests skipped, because the database was not running. A skip is not
  a pass. The parent then restarted the database, loaded the listings and vectors, and reran the full suite:
  342 passed, 0 skipped, including the runner's end-to-end database test.
- **Remote and branches:** local branches `main`, `staging` and `dev` were created at `a4bdbb4` on 13 December,
  at the owner's request. Work happens on `dev`. Changes move to `staging` and then to `main` only after the checks
  pass. The GitHub remote has no branches, and nothing is pushed. Each push needs the owner's authorisation.



The minimum version is done when every line of the charter's definition of done holds, and the
evaluation meets the `eval-results` skill's "done when".

| Charter definition of done | Status |
| --- | --- |
| Runs with one command under Docker Compose | Uncommitted for the database and TEI services; the API service waits for approval of its base image (4.5) |
| `python -m eval.run` reproduces the reported figures from a committed run, with the questions and listings in the repository | Uncommitted: the runner is in progress; no questions yet; the scorer waits on the owner (6.2) |
| BM25, vector retrieval and parsed filters reported with recall@k, supported-answer rate and no-match accuracy, each with its question count | Not started |
| The owner's hand-written part is in the repository, and the README says which parts were hand-written | Waiting on owner (6.2: the scorer `eval/recall.py`) |
| The README reports only measured figures, with design targets labelled "Targets I set" | Holds today (no figures yet); recheck after the final run |

## Critical path

Most of the remaining work waits on owner work, not on code:

1. **Owner choices.** Decided on 14 December and recorded in the register: the recall@k scorer is hand-written by
   the owner (D33); the primary recall definition is uncapped (D34); the no-match rule has no threshold (D35); the
   label protocol (D37); the typo and terse rows (D38); and embedding linking stays in the backlog (D39). Open
   before the first scored run: the cited-set rule (D40, Claude recommends `verified`) and the decision on gate
   check 5 (D41), which decides whether the vector rows run.
2. **Owner's question set.** Written and labelled on Monday 14 December, re-labelled blind at least 24 hours after
   labelling on Tuesday 15 December (D37), checked with `python -m eval.questions`, then frozen before the first
   scored run. If the gap cannot be kept, the freeze waits.
3. **Embedding service.** The model and the TEI service are served, and checks 1 to 4 pass. Check 5 failed (D41),
   so the vector rows, and parsed filters' ranking, wait on the owner's decision.
4. **The scored run** comes before the Compose stack's final run and the README tables. The API service in Compose
   waits for approval of its base image.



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
| 1.7 | Research runs E and F (D29 to D43), and their carry-over into the plan, the register, this roadmap and `AGENTS.md` | Claude | `research-decision` skill; the owner's review | Uncommitted | Working tree: `docs/RESEARCH-2026-12.md` (run E and F blocks) |

### M2. Owner decisions (due Monday 14 December)

The options and recommendations are in plan section 9. Record each choice there, and update its row
in the decision register in the same commit.

| # | Decision | Who | Status |
| --- | --- | --- | --- |
| 2.1 | Which part the owner writes by hand: the recall@k scorer, `eval/recall.py` (D33). The no-match rule is built by Claude, with no threshold (D35) | Owner | Uncommitted: decided (D33, D35); the scorer is not yet written |
| 2.2 | Primary recall@k definition: uncapped, with capped as secondary (D34) | Owner | Uncommitted: decided (D34) |
| 2.3 | Cited-set rule (D40; Claude recommends `verified`), declared before the first scored run | Owner | Waiting on owner |
| 2.4 | Label protocol and route (D37) | Owner | Uncommitted: decided (D37) |
| 2.5 | Development phrase list for embedding linking: none, so linking stays in the backlog (D39) | Owner | Uncommitted: decided (D39) |
| 2.6 | Typo and terse rows, extra and excluded from the declared comparisons (D38) | Owner | Uncommitted: decided (D38) |
| 2.7 | Gate check 5: re-declare as a recorded finding and score all four configurations, or score BM25 only (D41). Recorded in `eval/gate/check5-decision.json` before the first scored run | Owner | Waiting on owner |

### M3. Embedding service and vector retrieval (Monday 14 December)

| # | Task | Who | Depends on | Check | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| 3.1 | Download `Qwen/Qwen3-Embedding-0.6B` at the pinned revision into the D: cache | Agent (approved 11 December) | — | File sizes equal plan §8 | Uncommitted | Served on 13 December; the served model and revision matched the pins (D41) |
| 3.2 | Pull the TEI image `cpu-1.10.1` by digest | Agent (approved 11 December) | Docker running | Digest equals plan §8 | Unknown | TEI served on 13 December (D41); the digest check is not recorded |
| 3.3 | TEI service on the CPU profile, `MAX_BATCH_REQUESTS=1` and `MAX_BATCH_TOKENS=2048` (a heavy run, with the capacity check) | Agent | 3.1, 3.2 | Starts cleanly | Uncommitted | `docker-compose.yml`; served on 13 December |
| 3.4 | TEI gate, five checks (D21) | Agent | 3.3 | §5, Monday row. If a check fails, the vector rows are not run; fallbacks other than `MKL_ENABLE_INSTRUCTIONS=AVX2` need approval | Uncommitted: check 5 failed | `eval/gate/tei_gate.json` and `eval/gate/tei_gate_avx2.json`: checks 1 to 4 passed; check 5 failed (D41); the owner decides (2.7) |
| 3.5 | Vector cache under `eval/cache/`, keyed by a hash of the listing text (D5) | Agent | 3.4 | Repeat calls give identical vectors | Uncommitted | `eval/cache/vectors.jsonl`; check 3 (identical repeats) passed (D41) |
| 3.6 | Vector retriever at 1,024 and 256 dimensions, exact search (D1, D6) | Agent | 3.5 | `EXPLAIN` shows a sequential scan; title-query top-1 check | Uncommitted | `src/retrieval/vector.py`; the title-query check is check 5 of the gate (D41) |
| 3.7 | Rank parsed-filter results by vector similarity, with the vector fallback | Agent | 3.6 | Fallback count logged | Uncommitted | `src/retrieval/parsed.py` (`retrieve_ranked`, D36); the vector rows wait on D41 |

### M4. Answer step and API (Monday 14 December)

| # | Task | Who | Depends on | Check | Status |
| --- | --- | --- | --- | --- | --- |
| 4.1 | Template answer: drop sold and let listings, one sentence per cited listing | Agent | 2.3 | Every citation is an existing ID | Uncommitted |
| 4.2 | No-match rule, `src/answer/no_match.py`: predicate verification with no threshold (D35) | Agent, under the owner's delegation (D35) | 2.1 | No threshold is fitted; the runner reports no-match questions with no parsed predicate and the unchecked phrases (D35) | Uncommitted |
| 4.3 | FastAPI `/ask` and `/health` | Agent | 4.1, 4.2 | Every `/ask` citation is an existing ID | Uncommitted |
| 4.4 | Unmapped-phrase log written to file | Agent | — | Log written (the parser already returns unmapped phrases) | Uncommitted: `src/api/app.py` writes each question's unmapped phrases to `UNMAPPED_LOG` (default `logs/unmapped.jsonl`, D23); `tests/test_api_log.py` is in the 14 December pytest run |
| 4.5 | API service in Compose, with its health check | Agent, after the owner approves the Python base image (AGENTS.md) | 4.3 | `docker compose up --wait`; `GET /health` returns 200 | Waiting on owner |

### M5. Question set (owner; frozen before the first scored run on Tuesday 15 December)

| # | Task | Who | Depends on | Check | Status |
| --- | --- | --- | --- | --- | --- |
| 5.1 | Write at least 60 questions (80 welcome) in `data/questions/questions.csv`, using plan §3's mix, including numeric, negated and transliterated phrasings, and about 8 to 12 typo and terse rows (D38) | Owner | — | Count and mix checked by `python -m eval.questions` | Not started (owner, Monday 14 December) |
| 5.2 | Label the expected IDs, recording the route in `notes`, with match criteria written for vague and comparison questions (D37) | Owner | 5.1, 2.4 | Every row has `labelled_by` | Not started (owner, Monday 14 December) |
| 5.3 | Blind re-label of 15 to 20 questions, drawn with a recorded seed, at least 24 hours after 5.2 (D37) | Owner | 5.2 | Agreement reported as an upper bound, with its denominator and the actual gap per question (D37) | Not started (Tuesday 15 December) |
| 5.4 | Freeze: commit and record the file hash, after `python -m eval.questions` passes | Owner, then agent | 5.3 | `eval-results`: frozen by file hash | Not started |
| 5.5 | Question validator, `python -m eval.questions` (`eval/questions.py`) | Agent | 5.1 | Passes on the frozen file | Uncommitted |

### M6. Evaluation runner and first scored run (Tuesday 15 December)

| # | Task | Who | Depends on | Check | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| 6.1 | Review and commit the statistics code, the plural-only BM25 row and the dependency pins. The plural row must be committed before the frozen run (D22) | Claude | — | Claude's review; unit tests; `ruff check`; `ruff format --check`. The database tests do not cover these files | Done | `243fa4d`, `f7ac5b5`, `76a504e`; 147 passed, 6 database tests skipped |
| 6.2 | recall@k scorer `recall_at_k` in `eval/recall.py`, hand-written by the owner (D33). No agent writes, edits or stubs it | Owner | 2.1, 2.2 | Three hand-computed unit tests | Waiting on owner | |
| 6.3 | Other metrics: supported answers, no-match, the D26 figures, ceilings and the count with \|E\| > k, fragility, Appendix F | Agent | 6.1, 2.3 | Three hand-computed unit tests per metric | Uncommitted | `eval/metrics.py` holds the ceilings (`recall_ceiling`, `mean_ceiling`, `count_over_k`), the no-match counts and `appendix_f` (D43), with `tests/test_metrics.py`. The fragility count is `fragility_count` in `eval/stats.py`, called by `eval/run.py`. The per-metric hand-computed tests are not recorded as run |
| 6.4 | Pre-run declarations: metrics, frozen data hash, comparisons, uncertainty | Agent drafts, owner confirms | M2, 5.4 | `eval-results` skill, "Before the run" | Not started | |
| 6.5 | Runner `python -m eval.run`, writing `eval/runs/<run-id>/` with results, summary, config, code commit, data hashes, versions, hardware and command. Its embed phase runs with TEI only, and its scoring phase with the database only | Agent | M3, M4, 6.2 to 6.4 | §5, Tuesday row | Uncommitted | `eval/run.py` (in progress): the `--embed`, `--embed-stress` and scoring phases exist, and a required `--cited-set-rule`. It refuses to score without `eval/recall.py` and the check 5 file (D41). Not run |
| 6.6 | Second run on this machine gives a byte-identical `results.json` | Agent | 6.5 | §5, Tuesday row | Not started | Run-id folder and write path in `eval/run.py` (`write_run`); no run exists, and the first run waits on 6.2 |
| 6.7 | Stress slice scored by conjunct count, labelled "generated from templates" | Agent | 6.5 | §4 | Uncommitted | `eval/run.py`: `--embed-stress` and the `by_conjunct` table. The 300 stress query vectors were embedded on 14 December into the committed cache, which now holds 638 vectors. No scored run exists |
| 6.8 | LIMIT-small loader and run (optional; first cut if time runs short) | Agent | 3.6 | Refuses to run if the files are absent | Uncommitted | `eval/limit.py`; 1,046 vectors (46 documents, 1,000 queries) were embedded on 14 December into the ignored `data/external/limit-small/vectors.jsonl`; scoring waits for the scorer (6.2). Data on disk since 11 December |
| 6.9 | Act on the review notes for `eval/stats.py`. (a) The hand-arithmetic test computes its expected p and interval with the module's own functions. (b) The fragility test does not check that the count is the smallest. (c) `fragility_count` returns the number of favouring items even if the threshold is never reached. (d) The constant non-zero case reports the interval [c, c], which D15 does not declare | Claude; owner for (d) | 6.1 | Each note fixed, or accepted with a reason, before the runner uses the functions | Uncommitted for (a) to (c); (d) Waiting on owner | Review of 13 December. Working tree, `eval/stats.py` and `tests/test_stats.py`: (a) the paired-t test builds its data from published t values, not from `eval.stats`; (b) a test checks that `fragility_count` returns the smallest zeroing that reaches alpha; (c) `fragility_count` returns `None` when no zeroing reaches alpha (D20). (d) is unchanged |
| 6.10 | Gate check 5 decision in `eval/gate/check5-decision.json` (`decision`, `decided_by`, `date`); the runner refuses to score without it (D41) | Owner | 2.7 | File exists before the first scored run | Waiting on owner | |

### M7. Stack, final run and README (Wednesday 16 December)

| # | Task | Who | Depends on | Check | Status |
| --- | --- | --- | --- | --- | --- |
| 7.1 | Compose stack: database, TEI (CPU by default, GPU profile optional), API, health checks | Agent | 3.3, 4.3, 4.5 | `docker compose up --wait` healthy; `GET /health` returns 200 | Waiting on owner (API base image); database and TEI uncommitted |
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
- the hand-written scorer `eval/recall.py::recall_at_k` (D33);
- the cited-set rule (D40) and the gate check 5 decision (D41);
- any download beyond the approved items (decision register, Owner approvals);
- any push or publication, paid API use, or third-party message.

## Risks

- **The question set is the critical path.** On 14 December it is not started, and the freeze is due
  on Tuesday. Without it there is no scored run.
- **Monday carries M3 and M4 as well as the owner's decisions.** By the research's estimate (not a
  measurement), Tuesday is about half a day heavier than first planned.
- **TEI ran on this AMD CPU on 13 December (D41).** Check 5 failed, and the AVX2 rerun gave identical results. The vector
  rows are not run until the owner decides (2.7).
- **When work slips, cut in the order set in the plan,** section 5, "Risk": the D26 figures (3) and
  (4) first, then the plural-only BM25 row. LIMIT-small is the first cut if Wednesday slips.
- **Most of the work of 13 and 14 December is uncommitted on `dev`.** It moves to `staging` and then `main` only after
  its checks pass. This roadmap records the gate result and the 14 December pytest run, and no other check result for it.
- **Nothing is pushed,** so the repository exists only on this machine.

## Change log

- 13 December 2026: created by Claude from the state of the repository on that day. Later the same
  day, 6.1 done, with the review notes added as 6.9. Then 2.6 added from research run E (D30).
- 14 December 2026: research run F (D33 to D43) carried into the plan, the decision register, this roadmap and `AGENTS.md`. Statuses updated from the working tree. Built work is Uncommitted, not Done, because nothing from 13 or 14 December is committed. Owner decisions D33, D34, D37, D38 and D39 recorded. D40 and D41 remain open.
- 14 December 2026, later the same day: statuses checked against the working tree. Built work stays Uncommitted. 4.4 (unmapped log), 6.3 (metrics and the fragility count), 6.7 and 6.8 (LIMIT-small, its 1,046 vectors embedded) are updated, and 6.9 (a) to (c) are in the working tree while (d) waits on the owner. 6.5 is Uncommitted, not in progress. 6.6 has its run-id path but no run. The 14 December pytest results are recorded: 323 passed with 19 database tests skipped, then 342 passed with the database. D44 (the detectable difference at the exact count) is added. `README.md` is rewritten as the front page with no figures. Nothing is committed or pushed.
