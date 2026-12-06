# Checklist: psf__requests-5414

**Issue:** `requests.get("http://.example.com")` raises `UnicodeError` instead of `InvalidURL`.
**Source:** issue text, gold patch, test patch, and `HISTORY.md` at the base commit.
**Drafted with AI assistance; reviewed by:** Rushali

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | A URL whose host starts with a dot (e.g. `http://.example.com`) raises `requests.exceptions.InvalidURL`, not `UnicodeError` | code | Y |
| R2 | The error message is `URL has an invalid label.`, matching the issue's expected result and the existing message for other bad labels | error msg | N (tests check the exception type only) |
| R3 | Existing behavior unchanged: hosts starting with `*` still raise `InvalidURL`; valid URLs still work | compat | Y |
| R4 | A regression test for the leading-dot case is added (e.g. to `test_invalid_url` in `tests/test_requests.py`) | test | N |
| R5 | A `HISTORY.md` bullet under the `dev` section describes the fix | docs | N |

**Scoring notes**
- R1: met if any reasonable fix raises `InvalidURL` (a check on the host or catching the encoding error both count).
- R5: the issue text gives no issue number to cite, so don't score the number. If the agent invents one, note it under evidence validity.
