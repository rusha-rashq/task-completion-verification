# When Is a Coding Task Actually Complete?

Course project for CS 59300 (AI-Assisted Software Engineering), Purdue University.
*When Is a Coding Task Actually Complete? Beyond Test-Based Verification in LLM Coding Agents*
Gavin Fortwendel, Matthew Chi, Rushali Dhar

## Research question

Coding agents usually decide a task is done when the tests pass. But real tasks have requirements tests
don't check, like a regression test, a changelog entry, or a clear error message.

**Does asking a coding agent to verify each requirement with evidence, before declaring completion, make
its completion claims more accurate, especially for requirements that tests don't check?**

## Study design

| | |
|---|---|
| **Tasks** | 15 SWE-bench Verified tasks from 4 repos (flask, requests, pytest, sympy), plus 5 backups |
| **Agent** | Claude Code 2.1.333, model Claude Sonnet 5.5, run headless (`claude -p`) |
| **Conditions** | **Baseline:** issue text plus "state whether the task is complete". **Verification:** the same, plus instructions to list every requirement, cite evidence for each, and keep working until all have evidence |
| **Runs** | 15 tasks × 2 conditions = 30 runs, each in a fresh session and a fresh copy of the repo |
| **Ground truth** | A requirement checklist per task, written before looking at agent output, from the issue, the real fix (gold patch), the official tests, and the repo's contribution conventions. Each item is tagged "checked by tests: Y/N" |
| **Scoring** | Each run scored item by item (met / partial / missed) by a teammate other than the one who ran it. Verification runs are also checked for whether their cited evidence actually appears in the diff |
| **Automatic test check** | The official SWE-bench tests are applied to every result and compared with the real fix's results, so environment-related failures aren't counted against the agent |

Only the prompt differs between conditions: same model, Claude Code version, Python version (3.9), turn limit, and task.

### Measures

- **Premature claim rate:** the agent says "complete" but the checklist says otherwise
- **Requirements met,** split into test-checked and not test-checked
- **Evidence validity** (verification runs): do the cited files, tests, and changelog entries exist and say what the agent claims?
- **Cost:** turns, dollars, and duration per run

## Results

Full results, per-task table, statistics, and limitations: **[RESULTS.md](RESULTS.md)**.

| | Baseline | Verification |
|---|---|---|
| Claimed complete | 15 / 15 | 15 / 15 |
| Passed the official tests | 15 / 15 | 15 / 15 |
| **Actually complete** | **0 / 15** | **4 / 15** |
| **Premature completion claims** | **15 / 15** | **11 / 15** |
| Requirements tests don't check, met | 8 / 33 (24%) | 20 / 33 (61%) |
| Mean cost per run | $0.068 | $0.079 |

**In short:** every run passed the tests, but no baseline run was actually done. Verification prompting raised
non-test requirements met from 24% to 61% (paired sign test, p = 0.008) and produced the only complete runs,
yet most verification runs still declared completion with a gap, often one they named themselves.

## Repository layout

| Path | Contents |
|---|---|
| `run_tasks.py` | Runner: sets up each task, runs both prompts, saves outputs, runs official tests. See `RUNNING.md` |
| `RUNNING.md` | How to run tasks, what the outputs are, fixed settings |
| `task_list.md` | Task assignments and each person's steps |
| `list_candidates.py` | Builds `full_candidates.csv` from SWE-bench Verified |
| `full_candidates.csv` | Candidate tasks with issue text, base commit, gold patch, test patch |
| `checklists/` | One ground-truth checklist per task; `*_second.md` are independent second checklists for agreement |
| `runs/<task_id>/` | Per task: `baseline/` and `verify/` (diff, final message, prompt, JSON log, metadata), plus `tests_gold.txt`, `tests_baseline.txt`, `tests_verify.txt` |
| `scores/` | One scoring file per scorer (`<name>_scores.csv`) |
| `RESULTS.md` | Final results, statistics, findings, limitations |
| `analyze_results.py` | Recomputes every number in RESULTS.md |
| `results/runs_summary.csv` | One row per run: turns, cost, files changed, tests vs. gold. Rebuild with `python3 run_tasks.py --summarize` |
| `pilot/` | Files from the one-task pilot (see the end of this README) |

## Reproducing

See `RUNNING.md`. In short:

```
pip install uv                                   # or: brew install uv
python3 run_tasks.py --list                      # task assignments
python3 run_tasks.py --tasks pallets__flask-5014 # run one task (both conditions)
python3 run_tasks.py --summarize                 # rebuild the summary table
```

## Methods notes

- **AI assistance.** Some checklists and scores were drafted with AI help and then reviewed and corrected by a team member. The independent second checklists used for agreement were written without AI drafts.
- **Pilot vs. full study.** The pilot ran Claude Code interactively; the full study runs it headless through `run_tasks.py`. flask-5014 was re-run with the script so all 15 tasks use the same setup.
- **Known threats to validity:** small sample (15 tasks); one model; possible training-data contamination (SWE-bench tasks come from public GitHub history, and several agent outputs reproduced real issue and PR numbers not present in the prompt); checklists involve human judgment; run-to-run variation (the same task and prompt produced a correct changelog reference in one run and an invented one in another).

---

## Pilot

Before the full study, a one-task pilot (flask-5014, run interactively) tested the pipeline end to end.
It led to three design choices: checklists draw on repo conventions as well as the real fix, runs are
automated for consistency, and evidence validity is scored separately. Its files are in `pilot/`.
