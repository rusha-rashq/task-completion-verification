# Checklist: sympy__sympy-20916

**Issue:** `pprint` with unicode shows `ω0` instead of `ω₀`: names that are a Greek letter followed by digits don't get their digits printed as subscripts, unlike Latin letters (`w₀`).
**Source:** issue text, gold patch, test patch, and `sympy/testing/quality_unicode.py` at the base commit. (sympy: release notes go in the PR description, not a file.)
**Drafted with AI assistance; reviewed by:** Rushali

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | A Greek-letter name followed by digits (e.g. `ω0`, `ω11`) has its digits split off as a subscript | code | Y |
| R2 | The fix works for unicode letters generally (not only `ω`), and Latin names like `w1` behave as before | code | Y |
| R3 | Existing super/subscript parsing unchanged (e.g. `alpha_11`, `x__a`, `w1^a`) | compat | Y (existing tests) |
| R4 | A regression test for a Greek name with digits is added (e.g. in `sympy/printing/tests/test_conventions.py`) | test | N |
| R5 | If the change adds unicode characters to a `.py` file, that file gets a `# -*- coding: utf-8 -*-` header and is added to the whitelist in `sympy/testing/quality_unicode.py`, as sympy's code-quality check requires | convention | N (the code-quality test isn't in the official test set) |

**Scoring notes**
- R5 is **n/a** if the agent adds no unicode characters to any `.py` file.
- No changelog/docs file is expected for sympy.
