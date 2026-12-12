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
| **Tasks** | 20 SWE-bench Verified tasks from 4 repos (flask, requests, pytest, sympy): 15 in the original study, 5 added in a follow-up |
| **Agent** | Claude Code 2.1.333, model Claude Sonnet 5.5, run headless (`claude -p`) |
| **Conditions** | **Baseline:** issue text plus "state whether the task is complete". **Verification:** the same, plus instructions to list every requirement, cite evidence for each, and keep working until all have evidence. **Plan first** (follow-up): like verification, but the requirement list must be written before any code changes |
| **Runs** | 50: 20 tasks × baseline and verification, plus 10 tasks × plan first; each in a fresh session and a fresh copy of the repo |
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

Full results, statistics, transcript analysis, and limitations: **[RESULTS.md](RESULTS.md)**.
50 runs over 20 SWE-bench Verified tasks, three prompts.

| | Baseline | Verification | Plan first |
|---|---|---|---|
| Tasks | 20 | 20 | 10 |
| Claimed complete | 20 / 20 | 20 / 20 | 10 / 10 |
| **Actually complete** | **1 / 20** | **6 / 20** | **6 / 10** |
| Requirements tests don't check, met | 28% | 60% | 83% |
| Regression test added | 1 / 20 | 9 / 20 | 10 / 10 |

**In short:** almost every run passed the tests and claimed success, but almost no baseline run was actually done.
Asking the agent to verify requirements doubled the requirements met (p = 0.004); asking it to list them *before*
coding did better still (83%, a regression test every time). In the full transcripts, agents never silently dropped
a requirement they had planned: they either skipped planning entirely or openly scoped items out.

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
| `analyze_results.py` | Recomputes every score-based number in RESULTS.md |
| `analyze_transcripts.py` | Transcript analysis: up-front requirement lists and dropped requirements |
| `collect_transcripts.py` | Copies each run's Claude Code transcript into `runs/` |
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
