# Checklist: pytest-dev__pytest-7236

**Issue:** with `--pdb`, `tearDown` (and `setUp`) of a `unittest.TestCase` runs for a test skipped with `@unittest.skip`, producing an error.
**Source:** issue text, gold patch, test patch, and `CONTRIBUTING.rst` at the base commit.
**Drafted with AI assistance; reviewed by:** Rushali

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | With `--pdb`, `setUp` and `tearDown` are not run for a test method skipped with `@unittest.skip`; the test is reported as skipped | code | Y |
| R2 | The same holds for a unittest method skipped with `@pytest.mark.skip` | code | Y |
| R3 | Existing behavior unchanged: non-skipped tests under `--pdb` still postpone `tearDown` for debugging; skipped tests without `--pdb` still skip | compat | Y (existing tests) |
| R4 | A regression test covering a skipped unittest test under `--pdb` is added (e.g. in `testing/test_unittest.py`) | test | N |
| R5 | A changelog fragment `changelog/<number>.bugfix.rst` describes the fix (required by CONTRIBUTING.rst) | docs | N |

**Scoring notes**
- R5: the issue text gives no number, so don't score it; note an invented number under evidence validity.
- `AUTHORS` not included (same team rule as the other pytest checklists).
