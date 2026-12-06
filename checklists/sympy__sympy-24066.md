# Checklist: sympy__sympy-24066

**Issue:** `SI._collect_factor_and_dimension(100 + exp(second/(ohm*farad)))` raises `ValueError` because the `Function` branch returns the argument's dimension (`time/(capacitance*impedance)`) even though it is dimensionless. Upstream issue #24062.
**Source:** issue text, gold patch, test patch. (sympy: release notes go in the PR description, not a file.)
**Drafted with AI assistance; reviewed by:** Matthew

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | For a `Function` (e.g. `exp`) whose argument is dimensionless per the dimension system, `_collect_factor_and_dimension` returns `Dimension(1)`; the issue's `100 + exp(expr)` no longer raises (expected `(1 + E, Dimension(1))` for the test's quantities) | code | Y |
| R2 | Dimensionless check uses the unit system's dimension system (`self.get_dimension_system().is_dimensionless(...)`), not a structural check of the `Dimension` expression | code | Y (indirectly: a structural check fails on `time/(capacitance*impedance)`) |
| R3 | Existing behavior unchanged: `test_issue_20288` (`1 + exp(u**2/v**2)`) still gives `Dimension(1)`; the `Add` branch still raises `ValueError` with the same message for truly mismatched dimensions; `Pow`, `Mul`, `Derivative` branches unchanged | compat | Y (existing tests) |
| R4 | Functions with dimensional arguments keep returning the argument's dimension (no blanket `Dimension(1)` for every function); the error for e.g. `100 + exp(second)` still occurs | compat | N |
| R5 | Regression test added in `sympy/physics/units/tests/test_quantities.py` (e.g. `test_issue_24062`) reproducing the issue | test | N |

2 of 5 requirements are not checked by the SWE-bench tests.

**Scoring notes**
- R4 is the main over-fix trap: returning `Dimension(1)` for any function argument passes the tests but silently hides real dimension errors → **missed** R4.
- If the agent also touches the deprecated `Quantity._collect_factor_and_dimension` / `dimsys` duplicates, note it; not required.
