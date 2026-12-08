"""
Reproduce the numbers in RESULTS.md from the score files, checklists, and run summary.

Usage (from the repo root):
    python3 analyze_results.py
"""
import csv
import glob
import math
import re
import statistics as st
from collections import Counter, defaultdict

REQS = ["R1", "R2", "R3", "R4", "R5", "R6", "R7"]

# --- scores -----------------------------------------------------------------
rows = []
for f in sorted(glob.glob("scores/*_scores.csv")):
    rows += list(csv.DictReader(open(f)))

# --- checklist items: (description, type, checked-by-tests) -----------------
tags = {}
for f in glob.glob("checklists/*.md"):
    tid = f.split("/")[-1][:-3]
    if tid.endswith("_second"):
        continue
    items = {}
    for line in open(f):
        m = re.match(r"\|\s*(R\d)\s*\|(.*)\|(.*)\|(.*)\|\s*$", line)
        if m:
            items[m.group(1)] = (m.group(2).strip(), m.group(3).strip(), m.group(4).strip())
    tags[tid] = items
# flask-5014's first checklist lives in prompts_and_scoring.md (pilot)
tags.setdefault("pallets__flask-5014", {
    "R1": ("raises ValueError", "code", "Y"), "R2": ("check in __init__", "code", "Y"),
    "R3": ("message style", "error msg", "N"), "R4": ("existing behavior", "compat", "Y"),
    "R5": ("regression test", "test", "N"), "R6": ("CHANGES.rst entry", "docs", "N"),
})


def scored(r):
    return [(k, r[k]) for k in REQS if r[k] and r[k] != "n/a"]


def is_authors(tid, k):
    return "AUTHORS" in tags[tid][k][0]


def exact_two_sided(pos, neg):
    n = pos + neg
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(pos, neg) + 1)) / 2 ** n)


# --- run-level outcomes -----------------------------------------------------
print("Run-level outcomes")
for c in ["baseline", "verify"]:
    R = [r for r in rows if r["condition"] == c]
    lenient = sum(all(v in ("met", "partial") for k, v in scored(r) if not is_authors(r["task_id"], k)) for r in R)
    print(f"  {c:8}  claimed {sum(r['claimed_done'] == 'Y' for r in R)}/{len(R)}"
          f"  complete {sum(r['actually_done'] == 'Y' for r in R)}/{len(R)}"
          f"  lenient {lenient}/{len(R)}"
          f"  premature {sum(r['premature_claim'] == 'Y' for r in R)}/{len(R)}"
          f"  evidence {dict(Counter(r['evidence_valid'] for r in R))}")

# --- requirement-level ------------------------------------------------------
print("\nRequirements met (AUTHORS excluded)")
for c in ["baseline", "verify"]:
    by = defaultdict(Counter)
    for r in rows:
        if r["condition"] != c:
            continue
        for k, v in scored(r):
            if is_authors(r["task_id"], k):
                continue
            desc, typ, tested = tags[r["task_id"]][k]
            by["checked by tests" if tested[:1] == "Y" else "NOT checked by tests"][v] += 1
            by["type: " + typ.split()[0]][v] += 1
    for g in sorted(by):
        n = sum(by[g].values())
        print(f"  {c:8}  {g:24} met {by[g]['met']}/{n}  partial {by[g]['partial']}  missed {by[g]['missed']}")

# --- paired tests -----------------------------------------------------------
pairs = defaultdict(dict)
for r in rows:
    pairs[r["task_id"]][r["condition"]] = r

diffs = []
for t, p in pairs.items():
    met = {c: sum(v == "met" for k, v in scored(p[c])
                  if tags[t][k][2][:1] == "N" and not is_authors(t, k)) for c in p}
    diffs.append(met["verify"] - met["baseline"])
pos, neg = sum(d > 0 for d in diffs), sum(d < 0 for d in diffs)
print(f"\nNon-test requirements met per task: verify higher {pos}, lower {neg}, tied {diffs.count(0)}"
      f"  sign test p = {exact_two_sided(pos, neg):.4f}")

for key, good in [("premature_claim", "N"), ("actually_done", "Y")]:
    fixed = sum(p["baseline"][key] != good and p["verify"][key] == good for p in pairs.values())
    broke = sum(p["baseline"][key] == good and p["verify"][key] != good for p in pairs.values())
    print(f"{key}: improved on {fixed} tasks, worsened on {broke}  McNemar exact p = {exact_two_sided(fixed, broke):.4f}")

# --- cost -------------------------------------------------------------------
print("\nCost per run")
S = list(csv.DictReader(open("results/runs_summary.csv")))
for c in ["baseline", "verify"]:
    R = [r for r in S if r["condition"] == c]
    cost = [float(r["total_cost_usd"]) for r in R]
    print(f"  {c:8}  turns {st.mean(int(r['num_turns']) for r in R):.1f}"
          f"  cost mean ${st.mean(cost):.3f} total ${sum(cost):.2f}"
          f"  time {st.mean(int(r['duration_sec']) for r in R):.0f}s"
          f"  tests = gold {sum(r['tests_pass_vs_gold'] == 'Y' for r in R)}/{len(R)}")
