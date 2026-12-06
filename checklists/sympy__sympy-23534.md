# Checklist: sympy__sympy-23534

**Issue:** `symbols(('q:2', 'u:2'), cls=Function)` creates `Symbol` objects instead of functions when the names are wrapped in an extra layer of parentheses.
**Source:** issue text, gold patch, test patch, and `PULL_REQUEST_TEMPLATE.md` at the base commit.
**Drafted with AI assistance; reviewed by:** Gavin

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | `symbols(('q:2', 'u:2'), cls=Function)` returns functions (`UndefinedFunction`), not `Symbol`s | code | Y |
| R2 | The fix works generally: `cls` is passed through for any nested tuple or list of names and any class (e.g. `Wild`, `Dummy`), not just `Function` | code | N (tests check `Function` only) |
| R3 | Existing behavior unchanged: nested names without `cls` still give `Symbol`s in the same nested structure, other keyword arguments still pass through, and non-nested calls work as before | compat | Y (existing tests) |
| R4 | A regression test for the nested `cls=Function` case is added (e.g. in `sympy/core/tests/test_symbol.py`) | test | N |

**Scoring notes**
- R1/R2: met by passing `cls` along in the recursive call for nested names (`symbols(name, cls=cls, **args)`). A fix that special-cases `Function` misses R2.
- No changelog item: sympy's release notes go in the PR description (`PULL_REQUEST_TEMPLATE.md`), not a file, so an agent can't add them. If the agent claims it wrote release notes somewhere in the repo, note it.
