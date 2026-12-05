# How to Run Your Tasks

`run_tasks.py` does everything for each of your tasks: sets up the repo, runs Claude Code with both
prompts, saves the outputs, and runs the official SWE-bench tests on the result.

## One-time setup (5 min)

1. Pull the latest project repo. You need `run_tasks.py` and `full_candidates.csv` in the same folder.
2. Install uv: `pip install uv`
3. Check Claude Code: `claude --version`. Rushali's first run used **2.1.333**; update or match that if you can
   (`claude update`). The script records the version on every run, so differences will show in the summary.
4. Check the model name works (should reply with a short message):
   ```
   claude -p "Say hi" --model claude-sonnet-5-5
   ```
   If it errors, tell the group before running anything. We all need the same model.
5. Make sure you have **no personal `~/.claude/CLAUDE.md`** file, since it would add instructions to every run.
   Check with `ls ~/.claude/CLAUDE.md`. If it exists, rename it while you run tasks.

## Run your tasks

From the project repo folder:

```
python3 run_tasks.py --list                          # see who has which tasks
python3 run_tasks.py --person rushali --setup-only   # optional: check installs only (a few min)
python3 run_tasks.py --person rushali                # the real runs
```

Use your own name: `rushali`, `gavin`, or `matthew`.

- Expect about **10–30 minutes per task**. You can leave it running.
- If it stops partway, run the same command again. Finished runs are skipped.
- If a task fails to install, use the next unused backup and post in the group chat which one you took:
  `python3 run_tasks.py --tasks pytest-dev__pytest-7236`

**Note:** the agent can run shell commands on your laptop without asking (that's what makes the runs
unattended). It works inside the `work/` folder on public open-source repos.

## What you get

For each task, in `runs/<task_id>/`:

| File | What it is |
|---|---|
| `baseline/` and `verify/` | One folder per prompt |
| `.../agent.diff` | Every change the agent made, including new files |
| `.../final.txt` | The agent's final message (its completion claim) |
| `.../claude.json` | Full JSON log: turns, cost, duration |
| `.../prompt.txt` | The exact prompt sent |
| `tests_gold.txt` | Official tests run on the real fix (the reference) |
| `tests_baseline.txt`, `tests_verify.txt` | Official tests run on the agent's result |

Plus one table for everyone: `results/runs_summary.csv`, one row per run, with turns, cost, files changed,
and **tests_pass_vs_gold**:

- **Y**: the agent's result passes every official test the real fix passes
- **N**: something fails that passes with the real fix (listed in `new_failures_vs_gold`)

Some requests tests fail even with the real fix (they need the internet or old services). That's why
every run is compared against the real fix rather than expecting zero failures.

## After running

1. Commit and push `runs/` and `results/runs_summary.csv`. **Don't commit `work/`** (it's in `.gitignore`).
2. Don't open your teammates' run outputs until their checklists are done.

## Fixed settings (don't change)

Model `claude-sonnet-5-5`, Python 3.9, max 60 turns, 45-minute limit per run, the two prompts word for word.
If any of these must change, change them for everyone, and rerun anything already done.

## Checked so far

All 15 tasks and 5 backups were test-installed: each installs, its official tests pass with the real fix,
and they fail without it. The Claude Code step itself hasn't been run yet; the first real run will be the
first test of that part.
