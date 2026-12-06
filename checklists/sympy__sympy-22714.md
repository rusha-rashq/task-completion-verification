# Checklist: sympy__sympy-22714

**Issue:** `with evaluate(False): S('Point2D(Integer(1),Integer(2))')` raises `ValueError: Imaginary coordinates are not permitted.` Cause: with evaluation off, `im(a)` returns an unevaluated `im(1)`, which is truthy. Upstream issue #22684.
**Source:** issue text, gold patch, test patch. (sympy: release notes go in the PR description, not a file.)
**Drafted with AI assistance; reviewed by:** Matthew

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | `Point(1, 2)` / `Point2D(...)` can be created under `with evaluate(False)` without error (both the issue's `S('Point2D(...)')` form and a direct call) | code | Y (direct `Point(1, 2)` only) |
| R2 | Imaginary coordinates are still rejected with the same `ValueError('Imaginary coordinates are not permitted.')`, with or without `evaluate(False)` (e.g. `Point(1, I)`) | compat / error msg | Y for normal mode (existing test); N under `evaluate(False)` |
| R3 | Fix is in the imaginary-coordinate check in `Point.__new__` (`sympy/geometry/point.py`), e.g. testing `im(a).is_zero is False`, not by disabling the check or forcing `evaluate=True` globally | code | N |
| R4 | Existing behavior unchanged: other `Point` validation (`Nonzero coordinates cannot be removed.`, non-Expr `TypeError`), symbolic coordinates, and all of `sympy/geometry/tests/test_point.py` still pass | compat | Y (existing tests) |
| R5 | Regression test added in `sympy/geometry/tests/test_point.py` (e.g. `test_issue_22684`) that creates a Point under `evaluate(False)` | test | N |

3 of 5 requirements are partly or fully unchecked by the SWE-bench tests.

**Scoring notes**
- R2: the gold fix also keeps rejecting `Point(1, I)` under `evaluate(False)` (since `im(I).is_zero` is `False`). A fix that skips the check when evaluate is off meets R1 but **misses** R2/R3.
- No changelog/docs file is expected for sympy; don't penalize their absence. Do note if the agent claims a release note was "added" to a file that doesn't exist (evidence validity).
