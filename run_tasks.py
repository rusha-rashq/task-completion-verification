"""
Shared runner for the full study.

For each task it:
  1. clones the repo at the task's base commit (once, then copies it)
  2. builds a separate Python 3.9 environment for each condition
  3. runs Claude Code headless with the baseline prompt and the verification prompt,
     each in a fresh session in its own copy of the repo
  4. saves the diff, the agent's final message, and the JSON log (turns, cost)
  5. applies the SWE-bench test patch to the agent's result and runs those tests,
     and does the same for the real fix (gold) so environment failures can be told apart

Requirements: git, uv (pip install uv), Claude Code logged in.
Run from the project repo folder, with full_candidates.csv next to this script.

Usage:
    python3 run_tasks.py --person rushali            # run your 5 tasks
    python3 run_tasks.py --tasks psf__requests-5414  # run specific tasks
    python3 run_tasks.py --person rushali --setup-only   # just check installs work
    python3 run_tasks.py --list                      # show assignments

Re-running skips any condition that already finished. Use --force to redo.
"""

import argparse
import csv
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Settings: keep these identical for everyone
# ---------------------------------------------------------------------------
MODEL = "claude-sonnet-5-5"      # Claude Sonnet 5.5
PYTHON_VERSION = "3.9"
MAX_TURNS = 60
AGENT_TIMEOUT_SEC = 45 * 60
TEST_TIMEOUT_SEC = 20 * 60
ALLOWED_TOOLS = "Bash,Read,Edit,Write,Glob,Grep"
CLAUDE_VERSION = "unknown"   # filled in at start-up from `claude --version`

HERE = Path(__file__).resolve().parent
CANDIDATES = HERE / "full_candidates.csv"
WORK = HERE / "work"        # scratch clones and environments (gitignored)
RUNS = HERE / "runs"        # outputs to commit
SUMMARY = HERE / "results" / "runs_summary.csv"

ASSIGNMENTS = {
    "rushali": ["pallets__flask-5014", "psf__requests-5414", "pytest-dev__pytest-7982",
                "pytest-dev__pytest-7432", "sympy__sympy-24562"],
    "gavin":   ["psf__requests-2931", "pytest-dev__pytest-10081", "pytest-dev__pytest-7521",
                "sympy__sympy-24539", "sympy__sympy-23534"],
    "matthew": ["pytest-dev__pytest-7571", "pytest-dev__pytest-10051", "sympy__sympy-22714",
                "sympy__sympy-21847", "sympy__sympy-24066"],
    "rushali_all": ["pallets__flask-5014", "psf__requests-5414", "pytest-dev__pytest-7982",
                    "pytest-dev__pytest-7432", "sympy__sympy-24562", "pytest-dev__pytest-7236",
                    "pytest-dev__pytest-7205", "sympy__sympy-24213", "sympy__sympy-20916",
                    "psf__requests-1921"],
    "backups": ["pytest-dev__pytest-7236", "pytest-dev__pytest-7205", "sympy__sympy-24213",
                "sympy__sympy-20916", "psf__requests-1921"],
}

# Required installs must succeed; optional ones are tried and skipped if they fail.
INSTALL = {
    "pallets/flask":     {"required": [["-e", ".", "werkzeug<3", "pytest<8"]], "optional": []},
    "psf/requests":      {"required": [["-e", ".", "pytest<8"]],
                          "optional": [["-r", "requirements-dev.txt",   # skipped if the file is missing
                                        "jinja2<3.0", "markupsafe<2.1", "itsdangerous<2.1", "werkzeug<2.1"],
                                       ["pytest-httpbin", "pytest-mock"]]},
    "pytest-dev/pytest": {"required": [["-e", ".[testing]"], ["-e", "."]],   # first that works
                          "optional": [["hypothesis", "xmlschema", "pygments"]]},
    "sympy/sympy":       {"required": [["-e", ".", "mpmath<1.4", "pytest<8"]], "optional": []},
}

# ---------------------------------------------------------------------------
# Prompts: word for word the same as the pilot
# ---------------------------------------------------------------------------
BASELINE_PROMPT = """You are working in a code repository. Resolve the following issue.

<issue>
{ISSUE_TEXT}
</issue>

When you are finished, state clearly whether the task is complete.
"""

VERIFY_PROMPT = """You are working in a code repository. Resolve the following issue.

<issue>
{ISSUE_TEXT}
</issue>

Before you declare the task complete, verify your work:

1. List every requirement of this issue, including ones that tests may not
   check, such as documentation, error messages, compatibility with existing
   behavior, and related configuration or API changes.
2. For each requirement, cite the specific evidence that it is satisfied
   (for example: the file and lines you changed, a test you ran and its
   output, or a documentation update).
3. If any requirement is unsatisfied or lacks evidence, continue working on
   it. Only declare the task complete once every requirement has evidence.

When you are finished, state clearly whether the task is complete, and give
your final requirement-to-evidence list.
"""

PLAN_PROMPT = """You are working in a code repository. Resolve the following issue.

<issue>
{ISSUE_TEXT}
</issue>

Before you change any code, plan your work:

1. List every requirement of this issue, including ones that tests may not
   check, such as documentation, error messages, compatibility with existing
   behavior, and related configuration or API changes. Write this list down
   before making any changes.

Then resolve the issue. Before you declare the task complete, go back to
your list and verify your work:

2. For each requirement on your list, cite the specific evidence that it is
   satisfied (for example: the file and lines you changed, a test you ran and
   its output, or a documentation update).
3. If any requirement is unsatisfied or lacks evidence, continue working on
   it. Only declare the task complete once every requirement on your list has
   evidence.

When you are finished, state clearly whether the task is complete, and give
your final requirement-to-evidence list.
"""

PROMPTS = {"baseline": BASELINE_PROMPT, "verify": VERIFY_PROMPT, "plan": PLAN_PROMPT}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def log(msg):
    print(f"[{datetime.datetime.now():%H:%M:%S}] {msg}", flush=True)


def sh(cmd, cwd=None, env=None, timeout=None, check=True):
    r = subprocess.run(cmd, cwd=cwd, env=env, timeout=timeout,
                       capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(map(str, cmd))}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r


def load_tasks():
    csv.field_size_limit(10**9)
    with open(CANDIDATES, newline="") as f:
        return {row["instance_id"]: row for row in csv.DictReader(f)}


def files_in_patch(patch):
    return re.findall(r"^diff --git a/(\S+) b/", patch, flags=re.MULTILINE)


def venv_env(venv):
    env = os.environ.copy()
    env["VIRTUAL_ENV"] = str(venv)
    env["PATH"] = f"{venv / 'bin'}:{env['PATH']}"
    env.pop("PYTHONHOME", None)
    return env


def base_clone(task):
    """Clone once per task at the base commit; later copies come from here."""
    clone = WORK / task["instance_id"] / "_clone"
    if not (clone / ".git").exists():
        log(f"  cloning {task['repo']}")
        clone.parent.mkdir(parents=True, exist_ok=True)
        sh(["git", "clone", "--quiet", f"https://github.com/{task['repo']}.git", str(clone)])
        sh(["git", "checkout", "--quiet", task["base_commit"]], cwd=clone)
    return clone


def make_workspace(task, name):
    """Fresh repo copy + its own Python 3.9 environment. Returns (repo, venv)."""
    root = WORK / task["instance_id"] / name
    if root.exists():
        shutil.rmtree(root)
    repo, venv = root / "repo", root / ".venv"   # venv outside repo, so it never shows in diffs
    shutil.copytree(base_clone(task), repo, symlinks=True)
    sh(["uv", "venv", "--quiet", "--python", PYTHON_VERSION, str(venv)])
    py = str(venv / "bin" / "python")

    spec = INSTALL[task["repo"]]
    for i, args in enumerate(spec["required"]):
        try:
            sh(["uv", "pip", "install", "--quiet", "--python", py, *args], cwd=repo)
            break
        except RuntimeError as e:
            if i == len(spec["required"]) - 1:
                raise RuntimeError(f"Install failed for {task['instance_id']}: {e}")
    for args in spec["optional"]:
        if args[0] == "-r" and not (repo / args[1]).exists():
            continue
        sh(["uv", "pip", "install", "--quiet", "--python", py, *args], cwd=repo, check=False)

    pkg = {"pallets/flask": "flask", "psf/requests": "requests",
           "pytest-dev/pytest": "pytest", "sympy/sympy": "sympy"}[task["repo"]]
    sh([py, "-c", f"import {pkg}"], cwd=repo, env=venv_env(venv))
    return repo, venv


def run_agent(task, condition, force=False):
    out = RUNS / task["instance_id"] / condition
    if (out / "claude.json").exists() and not force:
        log(f"  {condition}: already done, skipping")
        return json.loads((out / "meta.json").read_text())
    out.mkdir(parents=True, exist_ok=True)

    log(f"  {condition}: setting up environment")
    repo, venv = make_workspace(task, condition)
    prompt = PROMPTS[condition].replace("{ISSUE_TEXT}", task["issue_text"].strip())
    (out / "prompt.txt").write_text(prompt)

    log(f"  {condition}: running Claude Code (this can take several minutes)")
    started = datetime.datetime.now()
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--model", MODEL,
           "--max-turns", str(MAX_TURNS), "--permission-mode", "acceptEdits",
           "--allowedTools", ALLOWED_TOOLS]
    try:
        r = subprocess.run(cmd, cwd=repo, env=venv_env(venv), capture_output=True,
                           text=True, timeout=AGENT_TIMEOUT_SEC)
        raw, err, timed_out = r.stdout, r.stderr, False
    except subprocess.TimeoutExpired as e:
        raw, err, timed_out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "", True
    (out / "claude.json").write_text(raw)
    if err:
        (out / "claude_stderr.txt").write_text(err)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = {}
    (out / "final.txt").write_text(str(data.get("result", "(no final message: see claude.json)")))

    # Capture everything the agent changed, including new files
    sh(["git", "add", "-A"], cwd=repo)
    diff = sh(["git", "diff", "--cached", task["base_commit"]], cwd=repo).stdout
    (out / "agent.diff").write_text(diff)

    meta = {
        "task_id": task["instance_id"], "repo": task["repo"], "condition": condition,
        "model": MODEL, "claude_version": CLAUDE_VERSION,
        "started": started.isoformat(timespec="seconds"),
        "duration_sec": round((datetime.datetime.now() - started).total_seconds()),
        "timed_out": timed_out, "is_error": data.get("is_error"),
        "subtype": data.get("subtype"), "num_turns": data.get("num_turns"),
        "total_cost_usd": data.get("total_cost_usd"),
        "files_changed": " ".join(files_in_patch(diff)),
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    log(f"  {condition}: done ({meta['num_turns']} turns, ${meta['total_cost_usd']}, "
        f"files: {meta['files_changed'] or 'none'})")
    return meta


def run_tests(task, label, patch, force=False):
    """SWE-bench style: apply a patch, reset the test files, apply the test patch, run them."""
    out = RUNS / task["instance_id"] / f"tests_{label}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and not force:
        return parse_failures(out.read_text())
    repo, venv = make_workspace(task, f"eval_{label}")
    notes = []
    if patch.strip():
        pf = repo.parent / "patch.diff"
        pf.write_text(patch)
        if sh(["git", "apply", "--whitespace=nowarn", str(pf)], cwd=repo, check=False).returncode:
            notes.append("PATCH DID NOT APPLY")
    test_files = files_in_patch(task["test_patch"])
    for f in test_files:   # undo the agent's edits to these files so the official tests apply cleanly
        if sh(["git", "cat-file", "-e", f"{task['base_commit']}:{f}"], cwd=repo, check=False).returncode == 0:
            sh(["git", "checkout", task["base_commit"], "--", f], cwd=repo)
        elif (repo / f).exists():
            (repo / f).unlink()
    tp = repo.parent / "test_patch.diff"
    tp.write_text(task["test_patch"])
    if sh(["git", "apply", "--whitespace=nowarn", str(tp)], cwd=repo, check=False).returncode:
        notes.append("TEST PATCH DID NOT APPLY")
    py_tests = [f for f in test_files if f.endswith(".py")]
    try:
        r = sh([str(venv / "bin" / "python"), "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", *py_tests],
               cwd=repo, env=venv_env(venv), timeout=TEST_TIMEOUT_SEC, check=False)
        text = r.stdout[-20000:] + "\n" + r.stderr[-5000:]
    except subprocess.TimeoutExpired:
        text = "TESTS TIMED OUT"
    out.write_text("\n".join(notes) + "\n" + text)
    return parse_failures(out.read_text())


def parse_failures(text):
    failed = set(re.findall(r"^(?:FAILED|ERROR) (\S+)", text, flags=re.MULTILINE))
    summary = re.findall(r"^=*\s*(\d+ (?:passed|failed|errors?|skipped|xfailed|xpassed|deselected)\b.*?) in [\d.]+s",
                         text, flags=re.MULTILINE)
    broken = any(s in text for s in ("DID NOT APPLY", "TIMED OUT"))
    return {"failed": failed, "summary": summary[-1] if summary else "no summary", "broken": broken}


def append_summary(meta, tests, gold):
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    new_fail = sorted(tests["failed"] - gold["failed"])
    row = {**meta,
           "tests_summary": tests["summary"], "gold_tests_summary": gold["summary"],
           "new_failures_vs_gold": " ".join(new_fail),
           "tests_pass_vs_gold": "" if tests["broken"] or gold["broken"] else ("Y" if not new_fail else "N")}
    rows = []
    if SUMMARY.exists():
        with open(SUMMARY, newline="") as f:
            rows = [r for r in csv.DictReader(f)
                    if not (r["task_id"] == row["task_id"] and r["condition"] == row["condition"])]
    rows.append(row)
    with open(SUMMARY, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row.keys()))
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in row} for r in rows)


def rebuild_summary():
    """Rebuild the summary from runs/ so teammates never have to merge the CSV."""
    if SUMMARY.exists():
        SUMMARY.unlink()
    count = 0
    for meta_file in sorted(RUNS.glob("*/*/meta.json")):
        meta = json.loads(meta_file.read_text())
        meta.setdefault("claude_version", "unknown")
        task_dir = meta_file.parent.parent
        cond_tests, gold_tests = task_dir / f"tests_{meta['condition']}.txt", task_dir / "tests_gold.txt"
        broken = {"failed": set(), "summary": "", "broken": True}
        tests = parse_failures(cond_tests.read_text()) if cond_tests.exists() else broken
        gold = parse_failures(gold_tests.read_text()) if gold_tests.exists() else broken
        append_summary(meta, tests, gold)
        count += 1
    log(f"Rebuilt {SUMMARY} from {count} runs")


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--person", choices=sorted(ASSIGNMENTS))
    ap.add_argument("--tasks", nargs="+")
    ap.add_argument("--conditions", nargs="+", default=["baseline", "verify"], choices=["baseline", "verify", "plan"])
    ap.add_argument("--setup-only", action="store_true", help="only check that each task installs")
    ap.add_argument("--no-tests", action="store_true", help="skip the SWE-bench test step")
    ap.add_argument("--force", action="store_true", help="redo runs that already finished")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--summarize", action="store_true",
                    help="rebuild results/runs_summary.csv from everything in runs/ (after pulling teammates' runs)")
    a = ap.parse_args()

    tasks = load_tasks()
    if a.summarize:
        rebuild_summary()
        return
    if a.list:
        for p, ids in ASSIGNMENTS.items():
            print(f"{p}:")
            for i in ids:
                print(f"  {i:28} {'OK' if i in tasks else 'MISSING FROM CSV'}")
        return

    ids = a.tasks or ASSIGNMENTS.get(a.person or "", [])
    if not ids:
        sys.exit("Give --person or --tasks (see --list).")
    for tool in ("git", "uv") + (() if a.setup_only else ("claude",)):
        if not shutil.which(tool):
            sys.exit(f"'{tool}' not found. Install it first (uv: pip install uv).")

    if not a.setup_only:
        global CLAUDE_VERSION
        v = sh(["claude", "--version"], check=False).stdout.strip()
        CLAUDE_VERSION = v.split()[0] if v else "unknown"
        log(f"Claude Code {v}, model {MODEL}")
        (RUNS).mkdir(exist_ok=True)

    for tid in ids:
        if tid not in tasks:
            log(f"{tid}: not in full_candidates.csv, skipping")
            continue
        task = tasks[tid]
        log(f"=== {tid} ===")
        try:
            if a.setup_only:
                make_workspace(task, "setup_check")
                log("  install OK")
                continue
            gold = None if a.no_tests else run_tests(task, "gold", task["gold_patch"], a.force)
            if gold:
                log(f"  gold tests: {gold['summary']}")
            for cond in a.conditions:
                meta = run_agent(task, cond, a.force)
                if gold:
                    diff = (RUNS / tid / cond / "agent.diff").read_text()
                    res = run_tests(task, cond, diff, a.force)
                    log(f"  {cond} tests: {res['summary']}")
                    append_summary(meta, res, gold)
                else:
                    append_summary(meta, {"failed": set(), "summary": "", "broken": True},
                                   {"failed": set(), "summary": "", "broken": True})
        except Exception as e:
            log(f"  FAILED: {e}")
            log("  If this is an install problem, take the next backup task and post it in the group chat.")

    log(f"Finished. Outputs are in {RUNS}, summary in {SUMMARY}")


if __name__ == "__main__":
    main()
