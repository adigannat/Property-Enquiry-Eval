# Decision register

Every decision in the research decision log, one line each, with its current status. Plan choices
that never received a D-number are listed under Record gaps. The reasons,
the evidence and the strongest contrary view for each decision are in the decision log, section 5 of
[`RESEARCH-2026-12.md`](RESEARCH-2026-12.md). This file is the index to that log, not a replacement
for it. The charter is [ADR-0001](adr/0001-project-charter.md), and the plan is
[`PLAN-2026-12.md`](PLAN-2026-12.md).

**How a decision is recorded.** Follow the
[`research-decision` skill](../.agents/skills/research-decision/SKILL.md). The research questions and
what would change the plan are written down before reading. A new D-number in the research decision
log gives the reasons, the strongest contrary evidence and the exact plan change, and the plan change
lands in the same commit. Add or update the row here in that commit. An earlier entry is never
rewritten: a later entry says which part it supersedes, and the earlier row's status here says so.
A decision the owner has not yet made is listed in the plan's section 9, Open decisions.

**Outcomes** (from the skill): *changes*, the plan was edited; *holds*, the plan stays as it was;
*backlog*, moved to the full-version backlog; *owner*, a proposal that the owner decides.

## Decisions

| ID | Date | Decision | Outcome | Status on 14 December 2026 | Plan |
| --- | --- | --- | --- | --- | --- |
| D0 | 9 to 10 Dec (written 11 Dec) | Choices made before the research: Qwen3-Embedding-0.6B replaces bge-small-en-v1.5; parsed filters, amenities, the stress slice, the Appendix F metrics and LIMIT-small join the minimum version; Python 3.15.3, LF line endings, the listing-text format and extra parser predicates | changes | In force. Some reasons were not written down (see Record gaps) | §1, §2, §8 |
| D1 | 10 Dec | Scored vector runs use exact cosine search over all rows; no HNSW index in the minimum version | changes | In force | §1, §7 |
| D2 | 10 Dec | The pgvector 0.8.7 image, not 1.0.0 (the owner's choice) | changes | In force; D24 re-checked it | §8 |
| D3 | 10 Dec | The keyword baseline is Okapi BM25 in Python (k1 1.2, b 0.75), not PostgreSQL `ts_rank` | changes | In force; D22 names the variant | §1 |
| D4 | 10 Dec | Bootstrap intervals, three declared comparisons with Holm, Wilcoxon as a second check, aim for 80 questions; recall@5 is the primary metric | changes | Mostly superseded: the intervals, Wilcoxon and the "interval includes zero" rule by D15, the three-comparison family by D17, and "aim for 80" by D18. Still in force: recall@5 is the primary metric, declared before the run | §4 |
| D5 | 10 Dec | "Byte-identical" means repeatable on one machine; vectors are cached by a hash of their text and committed; scores are rounded to six places and ties go to `listing_id` | changes | In force. Its random seed no longer matters, because D15 removed resampling | §1, §5 |
| D6 | 10 Dec | 256-dimension vectors are the first 256 values of the 1,024 vector; queries use the model card's instruction with one fixed task sentence; both settled before any run | changes | In force | §1 |
| D7 | 10 Dec | The no-match threshold is the owner's part, written down before the frozen run and never fitted on scored questions; stale-listing questions keep `NO_MATCH` | holds | Superseded by D33 (the hand-written part is the scorer) and D35 (no threshold). The stale-listing rule still appears in plan §4 | §4 |
| D8 | 10 Dec | The filter parser stays rule-based; an LLM parser goes to the backlog | holds | In force; D28 adds a Qwen4 comparator to that backlog item | §1, §7 |
| D9 | 10 Dec | The stress slice is a controlled wording test, not headline evidence | changes | In force | §3, §6 |
| D10 | 10 Dec | LIMIT-small is a behaviour check, not a contest | changes | In force | §4, §6 |
| D11 | 10 Dec | The 1,024 against 256 gap is not presented as a capacity test, and no cause is named | changes | In force | §6 |
| D12 | 10 Dec | The parser turns "no X" and "without X" into excluded amenities; the owner is asked for numeric, negated and transliterated phrasings | changes | In force | §1, §3 |
| D13 | 10 Dec | Template answers and invented data stay, with their limits stated | holds | In force | §1, §4 |
| D14 | 10 Dec | Backlog wording: a convex combination against reciprocal rank fusion, latency that names the machine and disk, BM25 with a reranker | backlog | In force | §7 |
| D15 | 10 Dec | One decision rule: a two-sided paired t-test on recall@5 with Holm; t intervals for differences and beta-on-sum intervals for single means; degenerate cases declared; standard library only | changes | In force; supersedes parts of D4 | §4 |
| D16 | 10 Dec | Proportions get Clopper-Pearson intervals, judged by minimum coverage; no McNemar test | changes | In force | §4 |
| D17 | 10 Dec | The Holm family has two comparisons, BM25 and parsed filters each against vector at 1,024; 1,024 against 256 is descriptive | changes | In force; supersedes D4's family of three | §4 |
| D18 | 10 Dec | 60 questions minimum, 80 welcome; the README quotes the detectable difference at the committed count | changes | In force; supersedes D4's "aim for 80" | §3, §4 |
| D19 | 10 Dec | The owner names the recall@k definition, capped or uncapped, before the run; the ceilings and the count of questions with more matches than k are always reported | owner | Decided by D34: uncapped is primary and capped is secondary; the ceilings are kept | §4 |
| D20 | 10 Dec | Label protocol: the route recorded per question, a blind re-label of 15 to 20 questions, written match criteria; a fragility count in the runner | owner, changes | The protocol is decided by D37; the fragility count is in force | §3, §4 |
| D21 | 10 Dec | TEI and the model are pinned by digest and revision, one text per request, and a five-check gate that includes the model card's published scores | changes | In force. Checks 1 to 4 passed on 13 December; check 5 failed, and the owner's decision is open (D41) | §5, §8 |
| D22 | 10 Dec | The BM25 variant is named (Lucene IDF, regex tokenizer, no stemming, no stop words), Anserini's defaults are the stated deviation, and a plural-only descriptive row is added | changes | In force | §1, §4 |
| D23 | 10 Dec | Parsed filters match amenity names exactly; embedding linking runs only as a separate row, and only if a disjoint development phrase list is committed first | changes | In force; no phrase list was written, so linking stays in the backlog (D39) | §1 |
| D24 | 10 Dec | No standard text-to-filter benchmark and no BM25 in the image, so the parser, the Python BM25 and the image hold; Postgres BM25, an analytic fusion weight and a pgvector 1.0 check go to the backlog | holds, backlog | In force | §7 |
| D25 | 10 Dec | The paired t-test holds; the owner's own labels are the reference, and model-drafted labels are not recommended | holds, owner | In force; the label route and protocol are decided by D37 | §3 |
| D26 | 10 Dec | The rule for which listings an answer cites is declared before the run; two rates and two counts are added | owner, changes | Open for the owner before the first scored run (D40; Claude recommends `verified`). The figures are in force | §4 |
| D27 | 10 Dec | After a sweep of every MTEB results folder, Qwen3-Embedding-0.6B holds; 1,024 against 256 also reports lose, gain and tie counts | holds, changes | In force | §4 |
| D28 | 11 Dec | Qwen4 has no embedding or reranker model and does not fit this laptop, so Qwen3-Embedding-0.6B holds; Qwen4-35B-A3B joins the backlog as a hosted parser and answer comparator | holds, backlog | In force; its main claims re-checked by Claude on 13 December (research, Record notes) | §7, §8 |
| D29 | 13 Dec | Three model posts (Swift-Qwen4-35B-A3B, raising MoE experts, Unsloth GGUF and embedding training) change nothing; D28 stands | holds | In force | none |
| D30 | 13 Dec | Proposal: a few typo and terse questions as extra tagged rows, described but outside the declared comparisons (or in the primary set, or none) | owner | Resolved by D38 (option 1: extra tagged rows) | §9 |
| D31 | 13 Dec | A seeded typo slice of the owner's frozen questions, kept and reported separately | backlog | For the 22 December checkpoint | §7 |
| D32 | 13 Dec | Agent tasks check arguments, keep traces and include negative controls | backlog | For the 22 December checkpoint | §7 |
| D33 | 14 Dec | The owner hand-writes the recall@k scorer, `recall_at_k` in `eval/recall.py`, not the no-match decision | owner, changes | In force; supersedes D7's last rule. No agent writes or stubs the scorer | §4, §9 |
| D34 | 14 Dec | Recall@k: uncapped is primary and capped is secondary, with ceilings beside every figure; decided outside the pre-registered rule | changes | In force; supersedes D19's open choice | §4, §6, §9 |
| D35 | 14 Dec | "No match" is decided by predicate verification, with no threshold; built by Claude under the owner's delegation | changes | In force; supersedes D7 (threshold and hand-written part) | §1, §4, §9 |
| D36 | 14 Dec | In parsed filters, availability ranks instead of filtering: available listings first, then sold and let ones, each group by similarity | changes | In force | §1 |
| D37 | 14 Dec | Label protocol: route in `notes`, written criteria, no model-drafted labels, no pooling, and a seeded blind re-label of 15 to 20 questions at least 24 hours later, with the gap recorded | changes | In force; decides D20's protocol and D25's route | §3, §5, §9 |
| D38 | 14 Dec | Typo and terse phrasings are extra tagged rows, excluded from the declared comparisons and reported as a described subgroup (D30 option 1) | changes | In force; resolves D30 | §3, §4, §9 |
| D39 | 14 Dec | Embedding amenity linking stays in the backlog (D23 holds); an "and" or "or" phrase after a trigger word is logged and named in the answer | holds | In force | §1, §7, §9 |
| D40 | 14 Dec | The cited-set rule stays the owner's choice; Claude recommends `verified` | owner | Open; the runner takes the rule as a required declaration, decided before the first scored run | §4, §9 |
| D41 | 14 Dec | TEI gate check 5 failed on 13 December (checks 1 to 4 passed; AVX2 rerun identical); the owner decides whether to re-declare it as a finding or keep D21, in which case the vector rows are not run | owner | Open; recorded in `eval/gate/check5-decision.json` before the first scored run | §4, §5, §9 |
| D42 | 14 Dec | TEI runs with `MAX_BATCH_TOKENS=2048`, and one input per batch rests on sequential requests | changes | In force | §1, §5 |
| D43 | 14 Dec | Appendix F's graph density uses query nodes; the query-node reading reproduces the LIMIT row | changes | In force; the document-node reading is not used | §4 |
| D44 | 14 Dec | The runner computes the detectable difference at the exact answerable count, and the README quotes it | changes (supersedes D18's row-below rule) | In force | §4 |

## Owner approvals

Each approval covers the named item only, at the version, revision or digest named. Anything else
needs its own approval, with its name, source and size (AGENTS.md).

| Date | Approval | Recorded in |
| --- | --- | --- |
| 9 Dec | Docker installed and approved for local prototypes, with containers removed afterwards | AGENTS.md |
| 9 Dec | Python 3.15, installed per user | Plan §8 |
| 9 Dec | The owner checks the stress slice's templates and query alias list, not each generated row | Plan §3; AGENTS.md |
| 10 Dec | Pull of `pgvector/pgvector:0.8.7-pg18` | D2; plan §8 |
| 11 Dec, confirmed 13 Dec | Docker's disk image on `D:` (`D:\Docker\DockerDesktopWSL`) | D28; plan §1 |
| 11 Dec, confirmed 13 Dec | Downloads: `Qwen/Qwen3-Embedding-0.6B` at revision `97b0c614`, the TEI image `cpu-1.10.1` at its pinned digest, and LIMIT-small (optional) | D28; plan §5 |
| 11 Dec, confirmed 13 Dec | Friday's manual sanity queries | D28 |
| 13 Dec | The charter, ADR-0001, accepted. Another session had set its status to Accepted on 11 December with no recorded acceptance | ADR-0001 |

## Record gaps

Known gaps in the record on 13 December 2026. Close each in a commit that says how.

- Run D's figures that were not re-checked on 13 December: the Hugging Face blog post, the TEI
  README's model list and the memory figures. The `UD-Q4_K_M` (35.18 GB) and `UD-IQ1_S` (21.27 GB)
  GGUF sizes were re-checked in run E (Q23). None of them changes a
  minimum-version choice.
- D0 lists the parser predicates added when the parser was built on 10 December. A reason was
  written for building names only: direct look-up questions name a building. None was written for
  the property-type predicate or for the bedroom range, minimum and maximum forms.
- Some plan choices have no D-number. The plan gives a reason for one: about 20% of listings are
  stale so that stale-listing questions can be tested (plan §2). It gives none for the k values 1, 3
  and 5, the question-type mix (plan §3), or the ranking of listings that pass the parsed filters by
  vector similarity, with the vector fallback. The plan calls that ranking its assumption, not a
  tested choice (plan §1).
- Friday's plan checks need three BM25 queries and three predicate queries chosen by the owner
  (plan §5). The commit that built them (`6bc6eb3`) says the owner had not yet chosen them. The
  record does not say whether they were chosen or run after the owner's approval on 11 December.
