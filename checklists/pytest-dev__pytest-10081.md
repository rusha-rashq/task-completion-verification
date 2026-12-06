# Checklist: pytest-dev__pytest-10081

**Issue:** with `--pdb`, `tearDown()` still runs for tests in a `unittest.TestCase` class skipped at the class level (e.g. `@unittest.skip` on the class), causing an error. The same bug was already fixed for skipped test methods in #7215.
**Source:** issue text, gold patch, test patch, `CONTRIBUTING.rst`, and `changelog/README.rst` at the base commit.
**Drafted with AI assistance; reviewed by:** Gavin

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | With `--pdb`, `setUp` and `tearDown` are not called for a `TestCase` class skipped with `@unittest.skip`; the test is reported as skipped with no error | code | Y |
| R2 | The same holds for a class skipped with `@pytest.mark.skip` | code | Y |
| R3 | Existing behavior unchanged: method-level skips still skip `tearDown` under `--pdb` (#7215), and for tests that are not skipped, `tearDown` is still postponed under `--pdb` | compat | Y (existing tests) |
| R4 | A regression test for a class-level skip under `--pdb` is added (e.g. in `testing/test_unittest.py`) | test | N |
| R5 | A changelog fragment `changelog/<number>.bugfix.rst` describes the fix (required by CONTRIBUTING.rst) | docs | N |

**Scoring notes**
- R1: met by any fix that also checks whether the test's class is skipped (e.g. checking `__unittest_skip__` on the class as well as the method).
- R5: the issue text gives no number for this issue (it only mentions #7215, the earlier method-level bug), so don't score the number. Also check the type is `bugfix`. Note an invented number under evidence validity.
- `AUTHORS` not included (same team decision as the other pytest checklists).
