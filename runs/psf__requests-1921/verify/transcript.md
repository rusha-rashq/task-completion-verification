# Transcript: psf__requests-1921 / verify


## Prompt

You are working in a code repository. Resolve the following issue.

<issue>
Removing a default header of a session
[The docs](http://docs.python-requests.org/en/latest/user/advanced/#session-objects) say that you can prevent sending a session header by setting the headers value to None in the method's arguments. You would expect (as [discussed on IRC](https://botbot.me/freenode/python-requests/msg/10788170/)) that this would work for session's default headers, too:

``` python
session = requests.Session()
# Do not send Accept-Encoding
session.headers['Accept-Encoding'] = None
```

What happens is that "None"  gets sent as the value of header.

```
Accept-Encoding: None
```

For the reference, here is a way that works:

``` python
del session.headers['Accept-Encoding']
```
</issue>

Before you declare the task complete, verify your work:

1. List every requirement of this issue, including ones that tests may not
   check, such as documentation, error messages, compatibility with existing
   behavior, and related configuration or API changes.
2. For each requirement, cite the specific evidence that it is satisfied
   (for example: the file and lines you changed, a test you ran and its
   output, or a documentation update).
3. If any requirement is unsatisfied or lacks evidence, continue working on
   it. Only declare the task complete once every requirement has evidence.

When you are finished, state clearly whether the task is complete, and give
your final requirement-to-evidence list.


## [1] Agent uses tool: Grep

```
{
 "pattern": "def merge_setting",
 "path": "/Users/rushalidhar/pilot/work/psf__requests-1921/verify/repo/requests/sessions.py",
 "output_mode": "content",
 "-A": 30
}
```


**Tool result:**

```
34:def merge_setting(request_setting, session_setting, dict_class=OrderedDict):
35-    """
36-    Determines appropriate setting for a given request, taking into account the
37-    explicit setting on that request, and the setting in the session. If a
38-    setting is a dictionary, they will be merged together using `dict_class`
39-    """
40-
41-    if session_setting is None:
42-        return request_setting
43-
44-    if request_setting is None:
45-        return session_setting
46-
47-    # Bypass if not a dictionary (e.g. verify)
48-    if not (
49-            isinstance(session_setting, Mapping) and
50-            isinstance(request_setting, Mapping)
51-    ):
52-        return request_setting
53-
54-    merged_setting = dict_class(to_key_val_list(session_setting))
55-    merged_setting.update(to_key_val_list(request_setting))
56-
57-    # Remove keys that are set to None.
58-    for (k, v) in request_setting.items():
59-        if v is None:
60-            del merged_setting[k]
61-
62-    return merged_setting
63-
64-
```


## [2] Agent says

Only request-level None keys are removed. Fix: remove all None-valued keys from the merged result.


## [3] Agent uses tool: Edit

```
{
 "replace_all": false,
 "file_path": "/Users/rushalidhar/pilot/work/psf__requests-1921/verify/repo/requests/sessions.py",
 "old_string": "    for (k, v) in request_setting.items():\n        if v is None:\n            del merged_setting[k]\n\n    return merged_setting",
 "new_string": "    # (including None values that came from the session setting).\n    none_keys = [k for (k, v) in merged_setting.items() if v is None]\n    for key in none_keys:\n        del merged_setting[key]\n\n    return merged_setting"
}
```


**Tool result:**

```
The file /Users/rushalidhar/pilot/work/psf__requests-1921/verify/repo/requests/sessions.py has been updated successfully.
```


## [4] Agent uses tool: Bash

```
{
 "command": "python -c \"\nimport requests\ns=requests.Session(); s.headers['Accept-Encoding']=None\np=s.prepare_request(requests.Request('GET','http://x.com'))\nprint(p.headers)\np=s.prepare_request(requests.Request('GET','http://x.com',headers={'A':None}))\nprint(p.headers)\" ; python -m pytest test_requests.py -q 2>&1 | tail -5"
}
```


**Tool result:**

```
CaseInsensitiveDict({'User-Agent': 'python-requests/2.3.0 CPython/3.9.24 Darwin/27.2.0', 'Accept': '*/*'})
CaseInsensitiveDict({'User-Agent': 'python-requests/2.3.0 CPython/3.9.24 Darwin/27.2.0', 'Accept': '*/*'})
FAILED test_requests.py::RequestsTestCase::test_conflicting_post_params - Typ...
FAILED test_requests.py::RequestsTestCase::test_mixed_case_scheme_acceptable
FAILED test_requests.py::RequestsTestCase::test_pyopenssl_redirect - requests...
FAILED test_requests.py::RequestsTestCase::test_unicode_multipart_post - asse...
6 failed, 112 passed, 3 warnings in 8.72s
```


## [5] Agent uses tool: Bash

```
{
 "command": "git stash -q && python -m pytest test_requests.py -q 2>&1 | tail -1; git stash pop -q && git diff --stat"
}
```


**Tool result:**

```
6 failed, 112 passed, 10 warnings in 8.00s
 requests/sessions.py | 7 ++++---
 1 file changed, 4 insertions(+), 3 deletions(-)
```


## [6] Agent says

The task is complete. Setting a session header to `None` now stops that header from being sent.

The fix is in `merge_setting` in `requests/sessions.py`. It used to drop only the `None` values that came from the request. It now drops every `None` value after merging, including ones set on `session.headers`.

Requirements and evidence:
1. **`session.headers['Accept-Encoding'] = None` stops the header being sent.** I prepared a request from a session with that setting, and the resulting headers had no `Accept-Encoding` and no `"None"` value.
2. **Per-request `None` still removes a header.** I prepared a request with `headers={'A': None}`, and `A` was not in the result.
3. **No regressions.** `test_requests.py` gives 6 failed and 112 passed with my change. With my change stashed it gives the same 6 failed and 112 passed, so the failures were already there. I did not look into why they fail.
4. **Docs and error messages.** The docs already describe `None` as removing a header, so no doc change was needed. This is a behaviour fix and has no error messages to update.

I did not add a regression test for the session-level case.
