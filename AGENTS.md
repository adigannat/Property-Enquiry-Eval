# AGENTS.md

This repository is `property-enquiry-eval`, a measured property-enquiry assistant. It answers
buyer and tenant questions over 300+ invented UAE listings, cites the listings it used, and says
so when nothing matches. Its purpose is to make retrieval and answer quality a number that a
reviewer can re-run, not a claim.

Status: **active, flagship, build first.** The plan is `docs/PLAN-2026-12.md`; the research and
its decision log are `docs/RESEARCH-2026-12.md`. Docker is installed and approved for local
prototypes (remove containers afterwards). On 11 December the owner approved downloading
`Qwen/Qwen3-Embedding-0.6B` at its pinned revision, the pinned TEI CPU image and LIMIT-small
(research D28); any other model, image or dataset still needs the owner's approval, with its name,
source and size. "Active" means this is the project to build
next. A "parked" repository is plan and research only, with no build until the owner says so.

Precedence: the owner's current instruction, then this guide, then skills and other docs.
`CLAUDE.md` points here and imports the local rules in `.agents/LOCAL.md` when that file exists.

## Working agreement

- Explanation, review and plan requests: inspect and report, with no changes.
- Build and fix requests: implement and verify without asking first. Continue through the
  requested outcome, fix failures the change caused and rerun the affected checks. Stop for a
  concrete blocker or an authorisation boundary. Report unrelated failures separately.
- Before starting, run `git fetch` and compare `dev` and `main` with their remote branches,
  where those exist. If the change already exists remotely or would overlap remote edits, report
  that instead of repeating it.
- Preserve dirty worktrees and unrelated edits. Never reset or broadly clean the tree.
- Work on `dev`. Local branches `main`, `staging` and `dev` were created at commit `a4bdbb4` on
  13 December 2026, at the owner's request. Changes move from `dev` to `staging`, and then to
  `main`, only after the checks pass. Each push, to any branch, needs the owner's authorisation.
- Scratch logs, outputs and one-off scripts go in the ignored `.tmp/` folder. Before handoff,
  delete the scratch files the task created and keep the deliverables.
- State material assumptions. Take reversible defaults for routine choices. Ask one focused
  question before a step where a wrong assumption would be costly to undo, and continue
  independent work while waiting.
- Keep work lean: reuse existing tests and checks. Add a test, script or tool only for a named gap
  that nothing existing can verify.
- Commit messages use `type(scope): imperative summary`, a blank line, then a body saying what
  was wrong, why the change is right, which checks ran and what they do not prove. Add no AI
  co-author or attribution trailer.
- Report passed, failed and not-run checks separately. A skip is not a pass.
- Get the owner's authorisation, each time, before: any push; publishing the repository; creating
  a GitHub repository; any third-party message; paid API use; any model or dataset download. When
  asking, name the item, its source and its size.
- If a rule stops work, name the rule, quote it and explain how it applies.

## How to think

Start from the owner's intended outcome, not the first plausible answer, and look for a better
path to it inside the current scope. On nontrivial work, use four lenses:

- **Speed:** reach the same verified outcome with fewer steps.
- **Altitude:** say what the work is really for, beyond the requested artefact.
- **Depth:** read primary evidence, challenge assumptions and prove the result independently.
- **Range:** borrow fitting methods from adjacent fields, such as statistics, information retrieval or
  testing practice.

In practice: state the outcome and its boundary, read the closest primary evidence, choose an
existing method or explain the alternative, then name the independent proof, the cost and the
stopping point. Set ambitious targets that can be tested, within the honesty rules below. A higher
goal outside scope is a recommendation to the owner, not a change. Simple tasks need no planning
ceremony.

Write for a sceptical reviewer: every decision should be explainable from the repository alone.

## Research

Every approach decision cites `docs/RESEARCH-2026-12.md`, including the strongest contrary
evidence. Redo the research before any major design change. Follow the
[`research-decision` skill](.agents/skills/research-decision/SKILL.md).

## Failures are loud

Never turn an error into a skip, an empty answer or a zero. In an evaluation, an item that errors
counts as a failure. A run that crashes or loses items exits nonzero, and its partial output is
never reported. No silent fallback: if a configuration's model, index or database is missing, the
run fails instead of switching method. Expected outcomes, such as a correct no-match answer, are
not failures.

## Data and honesty rules

- Listings, questions and documents are invented. Scripts in this repository generate them, and
  every generated file says it is invented.
- Keep stale (sold or let) listings in the data, labelled as stale, so the no-match and
  stale-listing cases can be tested.
- No client, employer, prospect or personal data in code, fixtures, logs or the README.
- No secrets in the repository. Configuration goes in `.env.example`; real values stay in ignored
  `.env` files.
- Never invent results. Evaluations and README figures follow the
  [`eval-results` skill](.agents/skills/eval-results/SKILL.md): figures come only from a committed
  run, with their question count. Design targets are labelled "Targets I set" and never shown as
  results.
- The owner writes or checks every test question. The owner also writes the recall@k scorer or
  the no-match decision (at least one; the owner chooses) by hand, without AI help, and the
  README says which parts were hand-written. The owner chose the recall@k scorer,
  `eval/recall.py::recall_at_k` (research D33).
- The one exception is the generated stress slice in `data/stress/`, kept separate from the
  owner's questions and labelled "generated from templates": the owner checks its templates and
  query alias list, not each row.
- No agent writes or edits the owner's hand-written part. Once the owner names the file and
  function, agents may only review it when asked.

## Subagents

Delegation routing and this PC's run limits are local rules, kept in `.agents/LOCAL.md` and the
`luna-subagent` skill, which Git ignores. Follow them when they exist. Whatever the route, Claude
plans, writes briefs, reviews every result and process itself, runs the verifying checks and keeps
every action that needs the owner's authorisation. Subagents never review or audit, and they
inherit no authorisation.

## Verification

`pytest` and `ruff` exist. The evaluation command, `python -m eval.run`, is in progress in
`eval/run.py`. It cannot score until the owner's scorer `eval/recall.py` and the question set
exist. The API health check needs the API Compose service, which waits for approval of its base
image. The checks are:

- `pytest`: unit tests for the retrievers, the scorer and the no-match decision.
- `ruff check` and `ruff format --check`: lint and format.
- Evaluation command, `python -m eval.run`: reproduces recall@k, the supported-answer rate and
  no-match accuracy from the committed question set and listing data.
- `docker compose up`, with a health check on the API.

Let a complete check run finish and collect every failure. Fix them in one batch, rerun the
failures until they pass, then rerun the full set once. Heavy runs (Docker containers, model
inference, embedding builds) go one at a time, under the local run limits.

## Skills

| Skill | Use | Published |
| --- | --- | --- |
| `research-decision` | Research and record an approach decision | yes |
| `eval-results` | Run, commit and report an evaluation | yes |
| `luna-subagent` | Delegation routing and briefs | no, local only |

Canonical copies live outside this repository; `.claude/skills/` holds pointers to `.agents/skills/`.

## Where things live

| Path | Holds | State |
| --- | --- | --- |
| `data/listings/` | Generated invented listings, with stale flags | in place |
| `data/stress/` | Generated stress slice, its templates and query aliases | in place |
| `data/questions/` | Hand-written test questions and their expected listing IDs | planned (the owner writes it on 14 December) |
| `src/` | Keyword and vector retrievers, answer and no-match logic, FastAPI app | in progress: retrievers, search layer, answer step, API, demo |
| `eval/` | Scorer, evaluation runner and committed run outputs | in progress: statistics, metrics, TEI gate, vector cache, question validator, runner with the stress slice, LIMIT-small check; the owner's scorer `eval/recall.py` pending |
| `docs/` | Plan, research and decision records; ADR `0001` is the charter; `ROADMAP.md` tracks progress, updated in the same commit as the work | in place |
| `docker-compose.yml` | One-command local stack | database and TEI services; API service pending approval |
| `docs/demo/` | Demo answers, illustration only, never scored | in place |

## Phases

- Minimum version (about 5 working days): keyword baseline against pgvector embeddings, measured
  on 60-80 questions, with recall@k, supported answers and correct no-match answers.
- Full version (+4-5 days, not committed): hybrid search with a reranker, agent tools over MCP
  with human approval on every write, latency and cost, and the evaluation as a regression gate.
  It is decided at the checkpoint on 22 December 2026.
