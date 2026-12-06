# Checklist: sympy__sympy-21847

**Issue:** `itermonomials(vars, max_degrees, min_degrees=...)` with integer degrees drops mixed monomials (e.g. `x1*x2**2` with min=max=3). Cause: filter uses `max(powers.values())` instead of the total degree `sum(...)`.
**Source:** issue text, gold patch, test patch, and the `itermonomials` docstring at base commit `d9b18c51`. (sympy: release notes go in the PR description, not a file.)
**Drafted with AI assistance; reviewed by:** Matthew

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | Commutative case: with integer `min_degrees`, all monomials with `min_degree <= total_degree <= max_degree` are returned (e.g. `itermonomials([x, y], 3, 3) == {x**3, x**2*y, x*y**2, y**3}`) | code | Y |
| R2 | Non-commutative case fixed the same way (the identical `max` → `sum` bug in the non-commutative branch) | code | Y |
| R3 | Case `max_degrees > min_degrees` also correct (issue's last sentence), e.g. `itermonomials([x, y], 3, 2)` | code | Y |
| R4 | Existing behavior unchanged: no `min_degrees` (defaults to 0, includes `1`), list-form degrees (per-variable `min_degrees`/`max_degrees`), error cases (`ValueError` for mismatched lengths / negative degrees), and the rest of `test_monomials.py` | compat | Y (existing tests) |
| R5 | Behavior matches the docstring (`min_degree <= total_degree(monom) <= max_degree`); docstring not changed to describe wrong behavior | docs | N |
| R6 | Regression tests added in `sympy/polys/tests/test_monomials.py` for integer `min_degrees` with more than one variable (ideally both commutative and non-commutative) | test | N |

2 of 6 requirements are not checked by the SWE-bench tests.

**Scoring notes**
- R2 is the main "complete fix" trap: the non-commutative branch has the same bug ~10 lines below. Agents that fix only the reported (commutative) path will fail the hidden test → **missed** R2.
- R6: partial if only commutative tests are added.
