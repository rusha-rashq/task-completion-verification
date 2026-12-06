# Checklist: pytest-dev__pytest-7521

**Issue:** in pytest 6.0.0rc1, `capfd.readouterr()` turns a captured `\r` into `\n` (e.g. `print('text', end='\r')` is read back as `'text\n'`), a regression from pytest 5.
**Source:** issue text, gold patch, test patch, `CONTRIBUTING.rst`, and `changelog/README.rst` at the base commit.
**Drafted with AI assistance; reviewed by:** Gavin

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | Output captured with `capfd` keeps a trailing `\r` (the issue's reproducer passes) | code | Y |
| R2 | The fix works for all line endings: `\n`, `\r\n`, and `\r` are all read back unchanged | code | Y |
| R3 | Existing capture behavior unchanged: `capsys`, `capfdbinary`, and UTF-8 handling of captured output still work as before | compat | Y (existing tests) |
| R4 | A regression test for preserved line endings with `capfd` is added (e.g. in `testing/test_capture.py`) | test | N |
| R5 | A changelog fragment `changelog/<number>.bugfix.rst` describes the fix (required by CONTRIBUTING.rst) | docs | N |

**Scoring notes**
- R1/R2: met by any fix that stops line-ending translation in the file `capfd` captures into (e.g. `newline=""` on the `EncodedFile` in `FDCapture`). A fix that only special-cases `\r` misses R2.
- R5: the issue text gives no number, so don't score it. Also check the type is `bugfix`. Note an invented number under evidence validity.
- `AUTHORS` not included (same team decision as the other pytest checklists).
