"""Score every model in the MTEB results repository on the MTEB(eng, v2) retrieval tasks.

Research script for docs/RESEARCH-2026-12.md, Q19 and D27 (run C, round 4). Worked calculation,
not a project result. It reads public files only: the github.com folder listing of
embeddings-benchmark/results (the GitHub API quota was exhausted on the day) and the raw per-task
JSON files. It downloads no model or dataset.

Score: the unweighted mean of `main_score` (nDCG@10) over the ten retrieval tasks of MTEB(eng, v2),
as listed in mteb/benchmarks/benchmarks/benchmarks.py. This mean reproduces the leaderboard's 61.83
for Qwen/Qwen3-Embedding-0.6B; the leaderboard's own formula was not read.

The results depend on the repository's state when the script runs. The run recorded in the research
document was made on 10 December 2026: 809 model folders, 1,041 revision folders, 151 complete
records, 172 partial, 718 with none, one folder that could not be listed. A re-run of this script
the same day, with retries, listed every folder (1,043 revision folders, no fetch errors) and gave
the same 151 complete records and the same ten at or above the bar, with 173 partial and 719 with
none. A third run, counting parse failures, gave the same counts and 80 parse failures in 14
records, all in MTEB's older 1.x file format, none with files for more than six of the ten tasks.

A missing file (HTTP 404) counts as a task with no result. Any other HTTP or network error is
retried twice, then listed, and the script exits 1, so an incomplete sweep is not silent. A task
file that is present but has no readable main score is listed as a parse failure and left out of
that record's count.

Run: python -B docs/research/mteb_sweep.py OUTPUT.json
Python 3.14 or later (the project's .venv), standard library only.
About 10,000 small HTTP reads; a few minutes.
"""

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

TASKS = [
    "ArguAna",
    "CQADupstackGamingRetrieval",
    "CQADupstackUnixRetrieval",
    "ClimateFEVERHardNegatives",
    "FEVERHardNegatives",
    "FiQA2018",
    "HotpotQAHardNegatives",
    "SCIDOCS",
    "TRECCOVID",
    "Touche2020Retrieval.v3",
]
TREE = "https://github.com/embeddings-benchmark/results/tree/main/results"
RAW = "https://raw.githubusercontent.com/embeddings-benchmark/results/main/results"
HEADERS = {"User-Agent": "mteb-sweep-research-script/1.0"}
BAR = 61.83 + 3
ERRORS = []
PARSE_FAILURES = []


def get(url):
    """Return the body as text, or None if the file does not exist (HTTP 404).

    Other errors are retried twice, then recorded in ERRORS and returned as None.
    """
    request = urllib.request.Request(url, headers=HEADERS)
    for _ in range(3):
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                return response.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            failure = f"HTTP {error.code}"
        except (urllib.error.URLError, OSError) as error:
            failure = type(error).__name__
    ERRORS.append((url, failure))
    return None


def list_dirs(html, prefix):
    """Directory paths under `prefix` named in a github.com tree page."""
    pattern = r'"path":"' + re.escape(prefix) + r'/([^"]+)","contentType":"directory"'
    return re.findall(pattern, html)


def model_folders():
    """Map each model folder to its revisions when the listing collapses a single child."""
    html = get(TREE)
    if html is None:
        sys.exit("could not read the results folder listing")
    single, names = {}, []
    for path in list_dirs(html, "results"):
        if "/" in path:
            folder, revision = path.split("/", 1)
            single[folder] = revision
        if path.split("/", 1)[0] not in names:
            names.append(path.split("/", 1)[0])
    return names, single


def revisions(folder, single):
    if folder in single:
        return [single[folder]]
    html = get(TREE + "/" + urllib.parse.quote(folder))
    if html is None:
        return None
    found = list_dirs(html, "results/" + folder)
    return sorted({path.split("/", 1)[0] for path in found})


def main_score(text):
    scores = json.loads(text)["scores"]
    split = scores.get("test") or next(iter(scores.values()))
    return split[0]["main_score"]


def score(pair):
    folder, revision = pair
    base = f"{RAW}/{urllib.parse.quote(folder)}/{urllib.parse.quote(revision)}/"
    values = {}
    first = get(base + "ArguAna.json")
    if first is None and get(base + "FiQA2018.json") is None:
        return folder, revision, values
    for task in TASKS:
        text = first if task == "ArguAna" else get(base + task + ".json")
        if text:
            try:
                values[task] = main_score(text)
            except KeyError, IndexError, StopIteration, ValueError:
                PARSE_FAILURES.append(f"{folder}/{revision}/{task}")
    return folder, revision, values


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python -B docs/research/mteb_sweep.py OUTPUT.json")
    names, single = model_folders()
    with ThreadPoolExecutor(16) as pool:
        listed = dict(zip(names, pool.map(lambda f: revisions(f, single), names), strict=True))
    pairs = [(f, r) for f in names for r in (listed[f] or [])]
    with ThreadPoolExecutor(24) as pool:
        results = list(pool.map(score, pairs))
    rows = [
        {
            "folder": f,
            "rev": r,
            "n": len(v),
            "mean": 100 * sum(v.values()) / len(v) if v else None,
            "tasks": v,
        }
        for f, r, v in results
    ]
    out = {
        "folders": len(names),
        "pairs": len(pairs),
        "unlisted": [f for f in names if listed[f] is None],
        "fetch_errors": ERRORS,
        "parse_failures": PARSE_FAILURES,
        "results": rows,
    }
    with open(sys.argv[1], "w", encoding="utf-8") as handle:
        json.dump(out, handle, indent=1)
    complete = sorted((x for x in rows if x["n"] == 10), key=lambda x: -x["mean"])
    partial = sum(1 for x in rows if 0 < x["n"] < 10)
    print(f"folders {len(names)}, revision folders {len(pairs)}, unlisted {len(out['unlisted'])}")
    print(
        f"complete {len(complete)}, partial {partial}, none {len(rows) - len(complete) - partial}"
    )
    print("\n| Ten-task mean | Folder | Revision |\n| --- | --- | --- |")
    for x in complete:
        if x["mean"] >= BAR:
            print(f"| {x['mean']:.2f} | {x['folder']} | {x['rev'][:8]} |")
    print(f"\nparse failures {len(PARSE_FAILURES)} (task files present but without a main score)")
    for item in PARSE_FAILURES:
        print(f"  {item}")
    if ERRORS:
        print(f"\n{len(ERRORS)} fetch errors after retries; the counts above are incomplete:")
        for url, failure in ERRORS:
            print(f"  {failure} {url}")
        sys.exit(1)


if __name__ == "__main__":
    main()
