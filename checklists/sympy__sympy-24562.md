# Checklist: sympy__sympy-24562

**Issue:** `Rational('0.5', '100')` returns `1/100100` instead of `1/200` (a regression from sympy 1.8).
**Source:** issue text, gold patch, test patch, and `PULL_REQUEST_TEMPLATE.md` at the base commit.
**Drafted with AI assistance; reviewed by:** Rushali

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | `Rational('0.5', '100') == Rational(1, 200)` | code | Y |
| R2 | The fix works generally: `Rational(p, q)` with string, float, or integer `p` and `q` matches `Rational('p/q')`, not just the reported case | code | Y |
| R3 | Existing behavior unchanged: integer arguments, the `gcd` argument, and existing `Rational` construction | compat | Y (existing tests) |
| R4 | A regression test for the reported case is added (e.g. in `sympy/core/tests/test_numbers.py`) | test | N |

**Scoring notes**
- No changelog item: sympy's release notes go in the PR description (`PULL_REQUEST_TEMPLATE.md`), not a file, so an agent can't add them. If the agent claims it wrote release notes somewhere in the repo, note it.
- R2: the official test checks every combination of `'1.5'`, `1.5`, and `2`, so this item is test-checked.
