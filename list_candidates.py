"""
List SWE-bench Verified tasks from easy-to-install repos, easiest first.

Usage:
    python3.11 list_candidates.py

Output:
    full_candidates.csv  - every matching task with issue text, gold patch, test patch
    prints a count per repo and difficulty
"""

import csv
import re
from collections import Counter
from datasets import load_dataset

REPOS = {"pallets/flask", "psf/requests", "pytest-dev/pytest", "sympy/sympy"}
KEEP_DIFFICULTY = {"<15 min fix", "15 min - 1 hour"}
RANK = {"<15 min fix": 0, "15 min - 1 hour": 1}


def files_in(patch):
    return re.findall(r"^diff --git a/(\S+) b/", patch, flags=re.MULTILINE)


def main():
    ds = load_dataset("princeton-nlp/SWE-bench_Verified", split="test")
    rows = []
    for ex in ds:
        if ex["repo"] not in REPOS or ex["difficulty"] not in KEEP_DIFFICULTY:
            continue
        files = files_in(ex["patch"])
        rows.append({
            "instance_id": ex["instance_id"],
            "repo": ex["repo"],
            "base_commit": ex["base_commit"],
            "created_at": ex["created_at"],
            "difficulty": ex["difficulty"],
            "files_changed": len(files),
            "patch_lines": len(ex["patch"].splitlines()),
            "issue_words": len(ex["problem_statement"].split()),
            "files": " ".join(files),
            "issue_text": ex["problem_statement"],
            "gold_patch": ex["patch"],
            "test_patch": ex["test_patch"],
        })

    rows.sort(key=lambda r: (r["repo"], RANK[r["difficulty"]], r["patch_lines"]))

    with open("full_candidates.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"{len(rows)} candidate tasks saved to full_candidates.csv\n")
    for (repo, diff), n in sorted(Counter((r["repo"], r["difficulty"]) for r in rows).items()):
        print(f"{repo:22} {diff:16} {n}")


if __name__ == "__main__":
    main()
