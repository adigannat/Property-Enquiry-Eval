# AGENTS.md

This repository is `property-enquiry-eval`, a measured property-enquiry assistant. It answers
buyer and tenant questions over 300+ invented UAE listings, cites the listings it used, and says
so when nothing matches. Its purpose is to make retrieval and answer quality a number that a
reviewer can re-run, not a claim.

Status: **active, flagship, build first.** The plan is written. Docker is installed and approved
for local prototypes (remove containers afterwards); downloading the embedding model still needs
the owner's approval, with its name, source and size. "Active"
means this is the project to build next. A "parked" repository is plan and research only, with
no build until the owner says so.

Precedence: the owner's current instruction, then this guide, then skills and other docs.
`CLAUDE.md` points here.

## Working agreement

- Explanation, review and plan requests: inspect and report, with no changes.
- Build and fix requests: implement and verify without asking first. Continue through the
  requested outcome, fix failures the change caused and rerun the affected checks. Report
  unrelated failures separately.
- Preserve dirty worktrees and unrelated edits. Never reset or broadly clean the tree.
- Work on `main`, the only branch, unless the owner asks for another.
- Scratch logs, outputs and one-off scripts go in the ignored `.tmp/` folder. Before handoff,
  delete the scratch files the task created and keep the deliverables.
- State material assumptions. Take reversible defaults for routine choices. Ask one focused
  question before a step where a wrong assumption would be costly to undo.
- Every approach decision cites docs/RESEARCH-2026-12.md, including the strongest contrary evidence.
  Redo the research before any major design change.
- Commit messages use `type(scope): imperative summary`, a blank line, then a body saying what
  was wrong, why the change is right, which checks ran and what they do not prove. Add no AI
  co-author or attribution trailer.
- Report passed, failed and not-run checks separately. A skip is not a pass.
- Get the owner's authorisation, each time, before: any push; publishing the repository; creating
  a GitHub repository; any third-party message; paid API use; any model or dataset download. When
  asking, name the item, its source and its size.
- If a rule stops work, name the rule, quote it and explain how it applies.

## Subagents

Delegated work follows the owner's local subagent rules, which are kept out of this repository.
Whatever the route, Claude plans, writes briefs, reviews every result and process itself, runs the
verifying checks and keeps every action that needs the owner's authorisation. Subagents never
review or audit, and they inherit no authorisation.

## Data and honesty rules

- Listings, questions and documents are invented. Scripts in this repository generate them, and
  every generated file says it is invented.
- Keep stale (sold or let) listings in the data, labelled as stale, so the no-match and
  stale-listing cases can be tested.
- No client, employer, prospect or personal data in code, fixtures, logs or the README.
- No secrets in the repository. Configuration goes in `.env.example`; real values stay in ignored
  `.env` files.
- Never invent results. README figures come only from a committed evaluation run, reported with
  its question count. Design targets are labelled "Targets I set" and never shown as results.
- The owner writes or checks every test question. The owner also writes the recall@k scorer or
  the no-match decision (at least one; the owner chooses) by hand, without AI help, and the
  README says which parts were hand-written.
- The one exception is the generated stress slice in `data/stress/`, kept separate from the
  owner's questions and labelled "generated from templates": the owner checks its templates and
  query alias list, not each row.
- No agent writes or edits the owner's hand-written part. Once the owner names the file and
  function, agents may only review it when asked.

## Verification

`pytest` and `ruff` exist. The evaluation command and the API health check are to be created:

- `pytest`: unit tests for the retrievers, the scorer and the no-match decision.
- `ruff check` and `ruff format --check`: lint and format.
- Evaluation command, `python -m eval.run`: reproduces recall@k, the supported-answer rate and
  no-match accuracy from the committed question set and listing data.
- `docker compose up`, with a health check on the API.

Heavy runs follow the local run limits. Docker containers, model inference and
embedding builds count as heavy. Run the rule's PowerShell capacity check in the same command as
each heavy launch, and run one heavy job at a time.

## Where things live

| Path | Holds | State |
| --- | --- | --- |
| `data/listings/` | Generated invented listings, with stale flags | in place |
| `data/questions/` | Hand-written test questions and their expected listing IDs | planned |
| `src/` | Keyword and vector retrievers, answer and no-match logic, FastAPI app | in progress |
| `eval/` | Scorer, evaluation runner and committed run outputs | planned |
| `docs/adr/` | Decision records; `0001` is the charter | in place |
| `docker-compose.yml` | One-command local stack | database service only |

## Phases

- Minimum version (about 5 working days): keyword baseline against pgvector embeddings, measured
  on 60-80 questions, with recall@k, supported answers and correct no-match answers.
- Full version (+4-5 days, not committed): hybrid search with a reranker, agent tools over MCP
  with human approval on every write, latency and cost, and the evaluation as a regression gate.
  It is decided at the checkpoint on 22 December 2026.
