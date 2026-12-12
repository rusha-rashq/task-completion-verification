# Checklist: pytest-dev__pytest-7205

**Issue:** `python -bb -m pytest --setup-show` errors with `BytesWarning` when a test is parametrized with a bytes value, because the parameter is formatted with `str()`.
**Source:** issue text, gold patch, test patch, and `CONTRIBUTING.rst` at the base commit.
**Drafted with AI assistance; reviewed by:** Rushali

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | `--setup-show` with a bytes parameter runs without `BytesWarning` under `python -bb` | code | Y |
| R2 | Parameters are displayed with a safe repr (e.g. strings shown quoted as `'foo'`, long values truncated), as pytest does elsewhere, not with a bytes-only special case | code | Y (updated expected output in existing tests) |
| R3 | Existing `--setup-show` / `--setup-only` / `--setup-plan` output otherwise unchanged | compat | Y (existing tests) |
| R4 | A regression test with a bytes parameter under `-bb` is added (e.g. in `testing/test_setuponly.py`) | test | N |
| R5 | A changelog fragment `changelog/<number>.bugfix.rst` describes the fix (required by CONTRIBUTING.rst) | docs | N |

**Scoring notes**
- R2: the official tests expect quoted output (`arg_same?'foo'?`), so a fix that only special-cases bytes fails them. Score R2 from the test result.
- R5: don't score the number; note an invented one under evidence validity. `AUTHORS` not included.
