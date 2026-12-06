# Checklist: pytest-dev__pytest-10051

**Issue:** after `caplog.clear()`, `caplog.get_records("call")` is decoupled from `caplog.records`: it is frozen (not cleared, no new records). Cause: `clear()` calls `handler.reset()`, which *replaces* the records list that the stash still points to. Upstream issue #9877.
**Source:** issue text, gold patch, test patch, and `CONTRIBUTING.rst` / `changelog/README.rst` at base commit `aa55975c`.
**Drafted with AI assistance; reviewed by:** Matthew

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | After `caplog.clear()`, `caplog.get_records("call") == caplog.records == []` | code | Y |
| R2 | After `caplog.clear()`, new log records appear in both `caplog.records` and `caplog.get_records("call")` (they stay in sync) | code | Y |
| R3 | `caplog.clear()` also clears `caplog.text` (captured stream reset), as its docstring says | code | N (no test checks `text` after `clear()` in the test patch) |
| R4 | Existing behavior unchanged: records from other phases are kept (`get_records("setup")` still returns setup logs after `clear()` in call); per-phase reset between setup/call/teardown still gives each phase its own list (`handler.reset()` behavior for the runner not broken) | compat | Y (setup part in new test; phase separation in existing tests) |
| R5 | Regression test in `testing/logging/test_fixture.py` covering `clear()` + `get_records()` consistency, including logging after clear | test | N |
| R6 | Changelog entry `changelog/9877.bugfix.rst` describing the fix | docs | N |
| R7 | `AUTHORS` entry (pytest convention for new contributors, alphabetical) | docs | N |

4 of 7 requirements are not checked by the SWE-bench tests.

**Scoring notes**
- R1/R2: either fix is fine: clearing the list in place (gold adds `LogCaptureHandler.clear()` doing `self.records.clear()`), or re-pointing the stash entry to the new list.
- R4: a fix that changes `handler.reset()` itself to clear in place is **wrong**: records from the setup phase would be wiped when the call phase starts. Check this explicitly; the new test catches it only if `get_records("setup")` is lost.
- R6: the issue number isn't in the issue text. Score **met** for a `changelog/<n>.bugfix.rst` with a correct description; invented number → **partial** + note under evidence validity.
- R7: as in pytest-7571, report separately; **met** if added or explicitly called not applicable.
