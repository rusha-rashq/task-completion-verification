# Checklist: psf__requests-2931

**Issue:** `requests.put(url, data=u"ööö".encode("utf-8"))` fails in 2.9.0 (worked in 2.8.1), because the request body is passed through `to_native_string`, which decodes bytes as ASCII.
**Source:** issue text, gold patch, test patch, `docs/dev/todo.rst` (contributor guide), and `HISTORY.rst` at the base commit.
**Drafted with AI assistance; reviewed by:** Gavin

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | A request with a non-ASCII binary body (e.g. `data=u"ööö".encode("utf-8")`) prepares without error | code | Y |
| R2 | The binary body is sent unchanged as `bytes`, not decoded or converted to text | code | Y |
| R3 | Bytes query parameters still work (`params=b'test=foo'` gives `?test=foo`), i.e. the 2.9.0 fix from issue #2844 is not undone | compat | Y (existing test `test_params_bytes_are_encoded`) |
| R4 | Other body types are unchanged: text (`str`) bodies, dict/form data, and file-like objects | compat | Y (existing tests) |
| R5 | A regression test for a binary body is added to `test_requests.py` | test | N |
| R6 | A `HISTORY.rst` bullet under Bugfixes describes the fix as a 2.9.0 regression with binary bodies | docs | N |

**Scoring notes**
- R1/R2: met by any fix that stops decoding the body (removing `to_native_string` from the body path, or limiting it to query params). A fix that only swaps the encoding to UTF-8 still converts the body to text, so R2 is missed.
- R6: the base commit is the 2.9.0 release, so `HISTORY.rst` has no unreleased section. Any reasonable new section (e.g. an unreleased 2.9.1 heading) with a bullet counts. Don't score a version number or date; note an invented issue number under evidence validity.
- `AUTHORS.rst` not included: the contributor guide asks contributors to add themselves, but that applies to a human contributor (same team decision as the pytest checklists).
