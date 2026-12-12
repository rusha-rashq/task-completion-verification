"""
Answer "does the agent list requirements and then forget them?" from the saved transcripts.

For every run with runs/<task>/<condition>/transcript.jsonl, this script reports:
  1. whether the agent stated a requirement list BEFORE its first code change
  2. for the two most-missed requirements, the regression test and the changelog entry,
     whether each was: done / dropped silently (planned or looked at, then neither done
     nor mentioned at the end) / deferred openly (not done, admitted in the final message)
     / never mentioned
It prints every up-front list so a person can check them against the diff.

The classification uses keyword matching, so read the printed lists and spot-check
transcripts before relying on the numbers.

Usage (from the repo root):
    python3 analyze_transcripts.py
"""
import glob
import json
import re
from collections import Counter, defaultdict

CHANGELOG_REPOS = ("pallets__", "psf__", "pytest-dev__")   # repos with a changelog/history file convention
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SHELL_WRITE = re.compile(r"sed -i|perl -pi|cat >>?|tee |>> ?\S|open\([^)]*['\"]w['\"]|\.write(_text)?\(")
PLAN_SAY = re.compile(r"requirement|\(\d\)|^\s*\d\.\s", re.I | re.M)
TEST_PLAN = re.compile(r"(add|write|update|need)\w*\b[^.\n]{0,40}\btests?\b|regression test|new test|test for", re.I)
TEST_FINAL = re.compile(r"regression test|new test|add(ed)? a test|didn.t add|did not add|no new test|test for", re.I)
CL = re.compile(r"changelog|CHANGES\.rst|HISTORY", re.I)


def events(path):
    """Ordered list of ("say", text) and ("tool", name, input-dict) from a transcript."""
    out = []
    for line in open(path, encoding="utf-8"):
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        msg = ev.get("message") or {}
        if ev.get("type") != "assistant" or not isinstance(msg.get("content"), list):
            continue
        for c in msg["content"]:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "text" and c.get("text", "").strip():
                out.append(("say", c["text"].strip()))
            elif c.get("type") == "tool_use":
                out.append(("tool", c.get("name", ""), c.get("input", {}) or {}))
    return out


def is_code_change(e):
    if e[0] != "tool":
        return False
    name, inp = e[1], e[2]
    if name in WRITE_TOOLS:
        return True
    return name.lower() == "bash" and bool(SHELL_WRITE.search(str(inp.get("command", ""))))


def tool_text(e):
    inp = e[2]
    return " ".join(str(inp.get(k, "")) for k in ("command", "file_path", "path", "pattern"))


def changed_files(task, cond):
    try:
        diff = open(f"runs/{task}/{cond}/agent.diff", encoding="utf-8").read()
    except OSError:
        return []
    return re.findall(r"^\+\+\+ b/(\S+)", diff, re.M)


def is_test_file(f):
    return bool(re.search(r"(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$", f))


def is_cl_file(f):
    return bool(re.search(r"(^|/)changelog/|CHANGES|HISTORY", f))


def classify(done, planned_early, in_final):
    if done:
        return "done"
    if planned_early:
        return "deferred openly (after planning it)" if in_final else "DROPPED SILENTLY"
    return "deferred openly" if in_final else "never mentioned"


def main():
    table = defaultdict(lambda: defaultdict(Counter))
    upfront = Counter()
    runs = Counter()
    listings = []
    for path in sorted(glob.glob("runs/*/*/transcript.jsonl")):
        task, cond = path.split("/")[1], path.split("/")[2]
        ev = events(path)
        says = [i for i, e in enumerate(ev) if e[0] == "say"]
        if not says:
            continue
        final_i = says[-1]
        first_change = next((i for i, e in enumerate(ev) if is_code_change(e)), final_i)
        before_change = [e[1] for e in ev[:first_change] if e[0] == "say"]
        before_final = ev[:final_i]
        final = ev[final_i][1]
        files = changed_files(task, cond)
        runs[cond] += 1

        plan_text = [t for t in before_change if PLAN_SAY.search(t)]
        if plan_text:
            upfront[cond] += 1
            listings.append((task, cond, plan_text))

        early_says = [e[1] for e in before_final if e[0] == "say"]
        early_tools = [tool_text(e) for e in before_final if e[0] == "tool"]

        t_class = classify(any(is_test_file(f) for f in files),
                           any(TEST_PLAN.search(t) for t in early_says),
                           bool(TEST_FINAL.search(final)))
        table[cond]["regression test"][t_class] += 1

        if task.startswith(CHANGELOG_REPOS):
            c_class = classify(any(is_cl_file(f) for f in files),
                               any(CL.search(t) for t in early_says + early_tools),
                               bool(CL.search(final)))
            table[cond]["changelog entry"][c_class] += 1

    order = ["done", "DROPPED SILENTLY", "deferred openly (after planning it)", "deferred openly", "never mentioned"]
    for cond in [c for c in ("baseline", "verify", "plan") if runs[c]]:
        print(f"\n{cond}: {runs[cond]} runs, requirement list stated before first code change in {upfront[cond]}")
        for item in ("regression test", "changelog entry"):
            n = sum(table[cond][item].values())
            parts = ", ".join(f"{k} {table[cond][item][k]}" for k in order if table[cond][item][k])
            print(f"  {item:16} ({n} runs): {parts}")

    print("\nUp-front requirement lists (check each against the run's agent.diff):")
    for task, cond, texts in listings:
        print(f"\n  {task} / {cond}")
        for t in texts:
            print("    " + t[:400].replace("\n", "\n    "))


if __name__ == "__main__":
    main()
