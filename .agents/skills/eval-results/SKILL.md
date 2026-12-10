---
name: eval-results
description: Run, commit and report an evaluation so every published figure traces to a committed run.
---

# Evaluation results

## Where this skill lives

The canonical copy is `D:\career\.agents\skills\eval-results\SKILL.md`. Each project repository carries
a copy at `.agents/skills/eval-results/SKILL.md`. When this skill changes, update every copy.

## When to use it

- Running an evaluation whose figures may reach the README, a write-up or an interview.
- Comparing configurations, models, retrievers or thresholds.
- Changing a scorer, a metric, a split or the evaluation data.

A development run to check that code works doesn't need any of this. Don't quote its numbers.

## Before the run: declare

Write these in the plan or the run config before the first scored run. Change them later only in a
commit that says why.

- **Metrics:** each metric's exact definition and denominator, and how an item with no answer counts.
- **Data:** the evaluation set, frozen by file hash, and its split. Thresholds and other tuned values
  are fitted only on held-out data, and a check proves no evaluation item was used for fitting.
- **Comparisons:** the configurations compared and the comparison method, normally paired over the
  same items.
- **Uncertainty:** the method (for example, a paired bootstrap with a fixed seed), and the smallest
  difference the item count can detect.
- **Targets I set:** design targets, labelled as such. They are never shown as results.

## The run

Each scored run writes `eval/runs/<run-id>/`, committed with:

- `results.json`, with aggregate and per-item scores;
- the config, the seeds, and the code commit it ran from;
- the data file hashes, library and model versions, and the hardware;
- the exact command that reproduces it.

Failures are loud. An item that errors is scored as a failure and counted. It is never skipped,
dropped, or turned into an empty answer or a zero. A run that crashes, times out or loses items exits
nonzero, and its partial output is never reported. No silent fallback: if a model, index or service a
configuration needs is missing, the run fails. It doesn't quietly switch to another method.

Reproducibility: rerun the committed command and compare. Results must be byte-identical, or within a
stated tolerance that has a stated cause, such as floating-point differences between CPU and GPU.

## Reporting

- Every figure in the README equals a value in a committed run file. A check script compares them where
  the project has one.
- Give each figure with its denominator ("41 of 60 questions"), its interval, and the run ID.
- Don't rank configurations whose difference is within the noise. Say the difference can't be
  detected at this item count.
- Figures from papers are labelled "reported by <paper, table>" and never sit in your own result rows.
- Benchmark variants you built are labelled as yours, with the method that made them.
- Keep these apart: results, targets I set, and others' reported numbers.
- A **Limits** section says what the run does not show: invented data, item count, one machine, missing
  baselines, and anything not compared.
- The README names the parts the owner wrote by hand, by file and function. Agents never write or edit
  those parts.

## Commit

Commit the run outputs with the code state they came from. The commit body says:

- what ran: the command, the run ID and the item counts;
- what passed and failed;
- what the run does not prove.

A README edit that changes a figure cites the run ID in the same commit.

## Done when

- The run reproduces from its committed command.
- Every reported figure traces to a run file, with its denominator and interval.
- The README's limits match the run's actual scope.
