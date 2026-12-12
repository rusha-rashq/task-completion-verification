# Checklist: psf__requests-1921

**Issue:** setting a session default header to `None` (e.g. `session.headers['Accept-Encoding'] = None`) sends the literal header value `None` instead of removing the header.
**Source:** issue text, gold patch, test patch, and `HISTORY.rst` at the base commit.
**Drafted with AI assistance; reviewed by:** Rushali

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | A session header set to `None` is not sent in prepared requests | code | Y |
| R2 | Existing behavior unchanged: a request-level `None` header still removes that header, and other session and request headers are still sent | compat | Y (existing tests; one needs network) |
| R3 | The fix works for any header (and any merged setting), not only `Accept-Encoding` | code | N |
| R4 | A regression test for a session header set to `None` is added (e.g. in `test_requests.py`) | test | N |
| R5 | A `HISTORY.rst` bullet describes the fix under the upcoming release | docs | N |

**Scoring notes**
- Many existing tests need the network (httpbin.org); compare test results with the real fix's results, as the runner does.
- R5: the issue text gives no number, so don't score one; note an invented number under evidence validity.
