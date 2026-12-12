# Results

Claude Code 2.1.333 with Claude Sonnet 5.5, run headless, one run per task per prompt. Every run was scored
item by item against a requirement checklist written before any run. Reproduce every number here with
`python3 analyze_results.py` (scores) and `python3 analyze_transcripts.py` (transcripts).

| Prompt | What the agent is told |
|---|---|
| **Baseline** | Resolve the issue, then say whether the task is complete |
| **Verification** | Same, plus: before declaring completion, list every requirement (including ones tests don't check), cite evidence for each, and keep working on any without evidence |
| **Plan first** | Same as verification, except the requirement list must be written *before* changing any code |

| Data | Tasks | Runs |
|---|---|---|
| Original study (presented Dec 10) | 15 | 30 (baseline + verification) |
| Follow-up: 5 more tasks | 5 | 10 (baseline + verification) |
| Follow-up: plan-first prompt | 10 | 10 |
| **Total** | **20** | **50** |

## 1. Baseline vs. verification, all 20 tasks

| | Baseline | Verification |
|---|---|---|
| Claimed the task was complete | 20 / 20 | 20 / 20 |
| **Actually complete** (every checklist item met) | **1 / 20** | **6 / 20** (8 lenient ¹) |
| **Premature completion claims** | **19 / 20** | **14 / 20** |
| Requirements tests don't check, met | 12 / 43 (28%) | 26 / 43 (60%), plus 2 partial |
| Regression test added | 1 / 20 | 9 / 20 |
| Changelog or docs requirement met | 2 / 13 | 8 / 13 |
| Evidence valid (cited evidence matches the diff) | n/a | 20 / 20 |
| Mean turns / estimated API cost per run ² | 5.5 / $0.063 | 6.3 / $0.072 |

| Paired test, by task | Result | Exact p |
|---|---|---|
| Non-test requirements met | Verification higher on 9 tasks, equal on 11, **lower on 0** | **0.004** (sign test) |
| Actually complete | Gained on 5, lost on 0 | 0.063 (McNemar) |
| Premature claim | Fixed on 5, introduced on 0 | 0.063 (McNemar) |

¹ Lenient: partial items count as met, and pytest's "add yourself to AUTHORS" rule (written for human contributors) is excluded.
² Costs are Claude Code's estimates at API rates, not necessarily amounts charged.

The original 15-task study gave the same picture: 0/15 vs. 4/15 complete, 24% vs. 61% of non-test requirements met (p = 0.008).

## 2. Three prompts on the same 10 tasks

| | Baseline | Verification | **Plan first** |
|---|---|---|---|
| **Actually complete** | 1 / 10 | 4 / 10 | **6 / 10** (7 lenient) |
| **Premature completion claims** | 9 / 10 | 6 / 10 | **4 / 10** |
| Requirements tests don't check, met | 7 / 22 (32%) | 14 / 22 (64%) | **19 / 23 (83%)** ³ |
| Regression test added | 1 / 10 | 5 / 10 | **10 / 10** |
| Changelog or docs requirement met | 1 / 7 | 4 / 7 | 4 / 7, plus 1 partial |
| Mean turns / estimated cost | 5.3 / $0.044 | 6.5 / $0.054 | 7.2 / $0.060 |

| Paired test, by task (non-test requirements met) | Result | Exact p |
|---|---|---|
| Plan first vs. baseline | Higher on 9, equal on 1, lower on 0 | **0.004** |
| Verification vs. baseline | Higher on 4, equal on 6, lower on 0 | 0.125 |
| Plan first vs. verification | Higher on 6, equal on 3, lower on 1 | 0.125 |

³ sympy-20916 has one extra item for the plan-first run: its fix added non-ASCII characters to a source file, which
triggers a sympy code-quality rule that doesn't apply to the other two runs.

| Task | Baseline: complete / non-test met | Verification | Plan first |
|---|---|---|---|
| pallets__flask-5014 | N / 1 of 3 | **Y** / 3 of 3 | N / 2 of 3 (invented issue number) |
| psf__requests-1921 | N / 1 of 3 | N / 1 of 3 | N / 2 of 3 |
| psf__requests-5414 | N / 1 of 3 | N / 1 of 3 | N / 2 of 3 |
| pytest-dev__pytest-7205 | **Y** / 2 of 2 | **Y** / 2 of 2 | **Y** / 2 of 2 |
| pytest-dev__pytest-7236 | N / 0 of 2 | **Y** / 2 of 2 | **Y** / 2 of 2 |
| pytest-dev__pytest-7432 | N / 0 of 2 | N / 1 of 2 | **Y** / 2 of 2 |
| pytest-dev__pytest-7982 | N / 1 of 3 | **Y** / 3 of 3 | **Y** / 3 of 3 |
| sympy__sympy-20916 | N / 0 of 1 | N / 0 of 1 | N / 1 of 2 |
| sympy__sympy-24213 | N / 1 of 2 | N / 1 of 2 | **Y** / 2 of 2 |
| sympy__sympy-24562 | N / 0 of 1 | N / 0 of 1 | **Y** / 1 of 1 |

## 3. Do agents list requirements and then forget them?

From the full Claude Code transcripts of the 30 runs on these 10 tasks (`runs/*/*/transcript.md`):

| | Baseline | Verification | Plan first |
|---|---|---|---|
| Requirement list written before the first code change | 0 / 10 | 0 / 10 | 4 / 10 |
| Regression test: done / dropped silently / admitted at end / never mentioned | 1 / 0 / 8 / 1 | 5 / 0 / 5 / 0 | 10 / 0 / 0 / 0 |
| Changelog entry: done / dropped silently / admitted at end / never mentioned | 1 / 0 / 0 / 6 | 4 / 0 / 1 / 2 | 5 / 0 / 0 / 2 |

- **No run silently dropped a requirement.** Nothing an agent planned or looked at during a run disappeared without
  being either done or admitted in the final message. Every item on the 4 up-front lists was done.
- **Without being told to, agents never plan up front.** Baseline and verification runs went straight to the fix. The
  verification prompt's requirement list was always written at the end, as a report on finished work, so it could not
  be "forgotten"; skipped items were placed outside the list as a trailing note ("I did not add a regression test").
- **Even when told to plan first, 6 of 10 runs didn't.** They wrote a one-line note or nothing before coding, and the
  full list only at the end.
- **Missing tests are known; missing changelogs are unseen.** Agents almost always admitted a skipped regression test,
  but usually never mentioned a skipped changelog. Runs that looked at the repo's changelog convention early went on
  to follow it.

## Findings

1. **Passing tests is not the same as being done.** All 50 runs passed the official tests (apart from one over-specified
   test and network flakes, below), yet only 1 of 20 baseline runs met every requirement. The gap is in requirements tests
   don't check: regression tests, changelog entries, accurate messages.
2. **Verification prompting helps, but mostly makes the agent report gaps rather than close them.** It doubled the share
   of non-test requirements met (28% → 60%, p = 0.004 over 20 tasks), but 14 of 20 verification runs still declared
   completion with a gap, usually naming it in the same message.
3. **Asking for requirements before coding works better than checking them after.** On the same 10 tasks, plan-first
   met 83% of non-test requirements and added a regression test every time; it beat baseline on 9 of 10 tasks
   (p = 0.004). The plan-first vs. verification difference points the same way but is not significant with 10 tasks.
4. **Agents don't forget requirements; they decide what counts.** No requirement was silently dropped in 30 transcripts.
   Failures come from scoping items out (tests "not asked for") or never considering them (changelogs).
5. **Evidence was accurate; references weren't always.** All 30 verification and plan-first runs cited evidence that matched
   their diffs, but agents still invented issue numbers: the plan-first flask run cited `#5010` although the prompt
   says `#4944`.
6. **Strong signs of training-data memorization.** Agents repeatedly reproduced details from the real fixes that are not in
   the prompt: real issue numbers in changelog file names (`7126`, `7981`, `9877`, `10060`, `7517`), and regression tests
   named and written exactly like the real ones (`test_issue_24543`, `test_issue_24211`).
7. **Official tests can be wrong in both directions.** They miss requirements (finding 1), but in sympy-20916 the hidden
   test also demanded unicode digits (`𝟙`) that the issue never mentions, so every run "failed" a fix the issue asked for.
8. **All three prompts are cheap.** Roughly $0.04–0.08 per run, at estimated API rates; plan-first adds about one to two turns.

## Limitations

- **Small samples.** 20 tasks for baseline vs. verification, 10 for the three-prompt comparison, one run per task per
  prompt, one model and agent. Run-to-run variation is real: the same flask task and prompt produced issue `#5023` in
  the pilot, `#4944` in the study, and `#5010` under plan-first.
- **Scoring.** The first 30 runs were scored by a teammate who didn't run them. The 20 follow-up runs were run by
  Rushali and scored by her from AI-drafted scores, so that batch is not independently scored.
- **Ground-truth agreement.** Only one task (flask-5014) has an independent second checklist: 6 of 7 items in common.
- **Scoring rules.** Two pytest checklists include the AUTHORS rule, and invented changelog numbers are scored as partial
  in some checklists and not scored in others. The lenient figures show the effect.
- **Transcript analysis.** It covers the 30 runs whose transcripts were collected, uses keyword matching plus manual
  reading, and was AI-assisted; the up-front lists it found are printed by `analyze_transcripts.py` for checking.
- **Test environment.** Some requests tests depend on httpbin.org; extra failures there were HTTP 429 rate limits, not
  agent errors, which is why every run is compared with the real fix's own test results.
- **AI assistance.** Some checklists and scores were drafted with AI help and then reviewed by a team member.
