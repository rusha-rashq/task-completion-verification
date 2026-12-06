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

## Status

- [x] Pilot on one task (see below)
- [x] Task selection, runner script, environment checks for all 20 tasks
- [x] Checklists for all 15 tasks
- [x] All 30 runs complete
- [ ] Scoring (in progress)
- [ ] Team decisions on two scoring rules (see below)
- [ ] Combined results and analysis
- [ ] Optional: repeat runs per condition (runs cost about $0.03–0.07 each)
- [ ] Presentation (Dec 10)

### Open scoring decisions

The checklists don't yet treat these the same way, and need one rule before results are combined:

1. **Invented issue numbers in changelog entries.** When the issue text gives no number, count an invented number as *partial*, or don't score the number and only note it under evidence validity?
2. **pytest's `AUTHORS` rule.** Include it as a requirement (it's written for human contributors), or leave it out?

One option is to report both a strict and a lenient version of "actually complete".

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
| `results/runs_summary.csv` | One row per run: turns, cost, files changed, tests vs. gold. Rebuild with `python3 run_tasks.py --summarize` |
| Pilot files (repo root) | `filter_tasks.py`, `candidates.csv`, `prompt_*.txt`, `prompts_and_scoring.md`, `baseline.diff`, `verify.diff`, `*_final.txt` |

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

## Pilot (Oct 29)

A one-task pilot to test the pipeline end to end before scaling up.

**What was done:** filtered SWE-bench Verified for tasks whose fix touched non-code files (only 10 of 500
matched), selected `pallets__flask-5014` ("Require a non-empty name for Blueprints"), wrote a 6-item checklist
(3 items not checked by the tests), ran Claude Code 2.1.312 interactively under both prompts, and scored both runs.

| | Baseline | Verification |
|---|---|---|
| Requirements fully met | 4 / 6 | 5 / 6 |
| Missed | regression test, changelog | none |
| Partial | none | changelog (wrong issue number) |
| Claimed done | Yes | Yes |
| Tests pass | 59/59 | 60/60 |

**What it showed:** the baseline knowingly skipped the test and changelog but still declared completion;
verification closed most of the gap but invented an issue number (`5023` instead of `4944`, which was in
the prompt); and the verification run's new test was identical to the real one, an early sign of contamination.
These shaped the full study: checklists draw on repo conventions as well as gold patches, runs are automated
for consistency, and evidence validity is scored separately.
