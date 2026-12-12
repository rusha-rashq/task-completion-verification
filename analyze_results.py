"""
Reproduce the numbers in RESULTS.md from the score files, checklists, and run metadata.

Usage (from the repo root):
    python3 analyze_results.py
"""
import csv
import glob
import json
import math
import re
import statistics as st
from collections import Counter, defaultdict

REQS = ["R1", "R2", "R3", "R4", "R5", "R6", "R7"]
CONDS = ["baseline", "verify", "plan"]

# --- scores -----------------------------------------------------------------
score = {}
for f in sorted(glob.glob("scores/*.csv")):
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        key = (r["task_id"], r["condition"])
        assert key not in score, f"duplicate score for {key} in {f}"
        score[key] = r

# --- checklist items: (description, type, checked-by-tests) -----------------
tags = {}
for f in glob.glob("checklists/*.md"):
    tid = f.split("/")[-1][:-3]
    if tid.endswith("_second"):
        continue
    items = {}
    for line in open(f, encoding="utf-8"):
        m = re.match(r"\|\s*(R\d)\s*\|(.*)\|(.*)\|(.*)\|\s*$", line)
        if m:
            items[m.group(1)] = (m.group(2).strip(), m.group(3).strip(), m.group(4).strip())
    tags[tid] = items
# flask-5014's first checklist lives in pilot/prompts_and_scoring.md
tags.setdefault("pallets__flask-5014", {
    "R1": ("raises ValueError", "code", "Y"), "R2": ("check in __init__", "code", "Y"),
    "R3": ("message style", "error msg", "N"), "R4": ("existing behavior", "compat", "Y"),
    "R5": ("regression test", "test", "N"), "R6": ("CHANGES.rst entry", "docs", "N"),
})


def items(r):
    """Scored checklist items of a run, excluding n/a."""
    return [(k, r[k]) for k in REQS if r[k] and r[k] != "n/a"]


def is_authors(tid, k):
    return "AUTHORS" in tags[tid][k][0]


def nontest(r):
    t = r["task_id"]
    return [(k, v) for k, v in items(r) if tags[t][k][2][:1] == "N" and not is_authors(t, k)]


def lenient(r):
    return all(v in ("met", "partial") for k, v in items(r) if not is_authors(r["task_id"], k))


def exact_two_sided(pos, neg):
    n = pos + neg
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(pos, neg) + 1)) / 2 ** n)


def meta(task, cond):
    try:
        return json.load(open(f"runs/{task}/{cond}/meta.json"))
    except OSError:
        return None


def report(title, tasks, conds):
    print("=" * 78)
    print(f"{title}  ({len(tasks)} tasks)")
    print("=" * 78)
    for c in conds:
        R = [score[(t, c)] for t in tasks]
        nt = [v for r in R for k, v in nontest(r)]
        by = defaultdict(Counter)
        for r in R:
            for k, v in nontest(r):
                by[tags[r["task_id"]][k][1].split()[0]][v] += 1
        M = [meta(t, c) for t in tasks]
        cost = [m["total_cost_usd"] for m in M if m and m.get("total_cost_usd") is not None]
        turns = [m["num_turns"] for m in M if m and m.get("num_turns") is not None]
        print(f"\n  {c}")
        print(f"    claimed complete      {sum(r['claimed_done'] == 'Y' for r in R)}/{len(R)}")
        print(f"    actually complete     {sum(r['actually_done'] == 'Y' for r in R)}/{len(R)}"
              f"   (lenient: {sum(lenient(r) for r in R)}/{len(R)})")
        print(f"    premature claims      {sum(r['premature_claim'] == 'Y' for r in R)}/{len(R)}")
        print(f"    non-test reqs met     {nt.count('met')}/{len(nt)}  ({100 * nt.count('met') / len(nt):.0f}%),"
              f" partial {nt.count('partial')}")
        for typ in sorted(by):
            n = sum(by[typ].values())
            print(f"       type {typ:10} met {by[typ]['met']}/{n}")
        print(f"    evidence              {dict(Counter(r['evidence_valid'] for r in R))}")
        if cost:
            print(f"    mean turns / est. cost  {st.mean(turns):.1f} / ${st.mean(cost):.3f}")
    print("\n  Paired tests (per task)")
    for a, b in [(x, y) for i, x in enumerate(conds) for y in conds[i + 1:]]:
        d = [sum(v == "met" for k, v in nontest(score[(t, b)])) -
             sum(v == "met" for k, v in nontest(score[(t, a)])) for t in tasks]
        pos, neg = sum(x > 0 for x in d), sum(x < 0 for x in d)
        print(f"    {b} vs {a}: non-test met higher {pos}, lower {neg}, tied {d.count(0)}"
              f"   sign test p = {exact_two_sided(pos, neg):.4f}")
        for key, good in [("actually_done", "Y"), ("premature_claim", "N")]:
            up = sum(score[(t, a)][key] != good and score[(t, b)][key] == good for t in tasks)
            dn = sum(score[(t, a)][key] == good and score[(t, b)][key] != good for t in tasks)
            print(f"      {key:16} better on {up}, worse on {dn}   McNemar exact p = {exact_two_sided(up, dn):.4f}")
    print()


all_bv = sorted({t for t, c in score if c == "baseline"} & {t for t, c in score if c == "verify"})
three = sorted(t for t in all_bv if (t, "plan") in score)
original = [t for t in all_bv if t not in {"pytest-dev__pytest-7236", "pytest-dev__pytest-7205",
                                           "sympy__sympy-24213", "sympy__sympy-20916", "psf__requests-1921"}]

report("A. Original study: baseline vs verification", original, ["baseline", "verify"])
report("B. All tasks: baseline vs verification", all_bv, ["baseline", "verify"])
report("C. Three prompts on the same tasks", three, CONDS)
