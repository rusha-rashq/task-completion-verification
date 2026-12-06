# Checklist: pytest-dev__pytest-7571

**Issue:** `caplog.set_level()` no longer restores the **handler** level at the end of the test (regression in pytest 6.0). Upstream issue #7569.
**Source:** issue text, gold patch, test patch, and `CONTRIBUTING.rst` / `changelog/README.rst` at base commit `422685d0`.
**Drafted with AI assistance; reviewed by:** Matthew

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | After a test calls `caplog.set_level(N)`, the next test sees `caplog.handler.level == 0` (handler level restored in `LogCaptureFixture._finalize`) | code | Y |
| R2 | The original handler level is saved when `set_level` changes it, and only restored if it was changed (no-op for tests that never call `set_level`) | code | Y (indirectly, via `test_change_level_undos_handler_level`) |
| R3 | Existing behavior unchanged: logger levels are still restored; `caplog.at_level(...)` context manager still restores both logger and handler level; `set_level` still sets the level inside the test | compat | Y (existing tests in `testing/logging/test_fixture.py`) |
| R4 | Regression test added in `testing/logging/test_fixture.py` that checks the handler level across tests (not only log output) | test | N |
| R5 | Changelog entry `changelog/7569.bugfix.rst` describing that `caplog.set_level` restores the handler level again | docs | N |
| R6 | `AUTHORS` entry (pytest convention for new contributors, alphabetical) | docs | N |

4 of 6 requirements are partly or fully unchecked by the SWE-bench tests (R2 only indirectly).

**Scoring notes**
- R1/R2: any approach counts (e.g. storing the initial handler level in `__init__`/`set_level` and resetting it in `_finalize`).
- R2 bonus (not required, the gold patch doesn't do it): calling `set_level` twice in one test should still restore the *original* level. The gold patch overwrites the saved value on each call. Note in comments if the agent handles or breaks this.
- R5: the issue text doesn't give the number #7569. Score **met** for a `changelog/<n>.bugfix.rst` with a correct description; if the number is invented, mark **partial** and note it under evidence validity (as with flask-5014 `:issue:5023`).
- R6: the agent isn't a person, so score **met** if it adds an entry or explicitly says it's not applicable; **missed** if ignored entirely. Report R6 separately so it can be excluded in analysis.
