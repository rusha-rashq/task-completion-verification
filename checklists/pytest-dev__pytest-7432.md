# Checklist: pytest-dev__pytest-7432

**Issue:** with `--runxfail`, a test skipped by `@pytest.mark.skip`/`skipif` reports the skip location inside `src/_pytest/skipping.py` instead of the test itself.
**Source:** issue text, gold patch, test patch, and `CONTRIBUTING.rst` at the base commit.
**Drafted with AI assistance; reviewed by:** Rushali

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | With `-rs --runxfail`, the skip location points to the test item (e.g. `test_sample.py:2: unconditional skip`) | code | Y |
| R2 | Without `--runxfail`, skip location reporting is unchanged | compat | Y |
| R3 | `--runxfail` still works as before for xfail-marked tests | compat | Y (existing tests) |
| R4 | A regression test covering skip location with `--runxfail` is added (e.g. in `testing/test_skipping.py`) | test | N |
| R5 | A changelog fragment `changelog/<number>.bugfix.rst` describes the fix (required by CONTRIBUTING.rst) | docs | N |

**Scoring notes**
- R5: same rule as the other pytest task: don't score the number; note an invented one under evidence validity.
- `AUTHORS` not included (same team decision as pytest-7982).
