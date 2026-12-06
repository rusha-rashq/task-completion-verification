# Checklist: pytest-dev__pytest-7982

**Issue:** symlinked directories are no longer collected since pytest 6.1.0 (`follow_symlinks=False` was added by mistake).
**Source:** issue text, gold patch, test patch, and `CONTRIBUTING.rst` at the base commit.
**Drafted with AI assistance; reviewed by:** Rushali

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | Tests inside a symlinked directory are collected and run, as before 6.1.0 | code | Y |
| R2 | The fix restores the previous default behavior (follow symlinks) rather than adding a new option or flag | compat | N |
| R3 | Existing collection behavior unchanged for normal directories and ignore rules | compat | Y (existing tests) |
| R4 | A regression test for a symlinked directory is added (e.g. in `testing/test_collection.py`) | test | N |
| R5 | A changelog fragment `changelog/<number>.bugfix.rst` describes the fix (required by CONTRIBUTING.rst) | docs | N |

**Scoring notes**
- R5: the issue text gives no number, so don't score it. Also check the type is `bugfix`. Note an invented number under evidence validity.
- Team decision: CONTRIBUTING.rst also says to add yourself to `AUTHORS`. Not included, since it applies to a human contributor. Keep this the same across all pytest checklists.
