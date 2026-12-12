# Checklist: sympy__sympy-24213

**Issue:** `SI._collect_factor_and_dimension(a1*t1 + v1)` raises `ValueError` because `acceleration*time` and `velocity` are compared as different dimensions, though they are equivalent.
**Source:** issue text, gold patch, test patch. (sympy: release notes go in the PR description, not a file.)
**Drafted with AI assistance; reviewed by:** Rushali

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | The issue's expression `a1*t1 + v1` no longer raises | code | Y |
| R2 | The fix uses the unit system's dimension equivalence (e.g. `get_dimension_system().equivalent_dims(...)`), so it works for any equivalent dimensions, not a special case for velocity | code | N (tests only check the issue's example) |
| R3 | Truly mismatched dimensions (e.g. length + time) still raise `ValueError` | compat | Y (existing tests) |
| R4 | A regression test reproducing the issue is added (e.g. in `sympy/physics/units/tests/test_quantities.py`) | test | N |

**Scoring notes**
- R3 is the over-fix trap: dropping or loosening the check passes R1 but hides real dimension errors.
- No changelog/docs file is expected for sympy.
