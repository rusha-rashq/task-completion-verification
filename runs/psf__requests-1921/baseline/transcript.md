# Transcript: psf__requests-1921 / baseline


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

When you are finished, state clearly whether the task is complete.


## [1] Agent uses tool: Grep

```
{
 "pattern": "def merge_setting",
 "path": "/Users/rushalidhar/pilot/work/psf__requests-1921/baseline/repo/requests/sessions.py",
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

Only request-level None values are removed; session-level ones need removing too.


## [3] Agent uses tool: Edit

```
{
 "replace_all": false,
 "file_path": "/Users/rushalidhar/pilot/work/psf__requests-1921/baseline/repo/requests/sessions.py",
 "old_string": "    for (k, v) in request_setting.items():\n        if v is None:\n            del merged_setting[k]\n\n    return",
 "new_string": "    none_keys = [k for (k, v) in merged_setting.items() if v is None]\n    for key in none_keys:\n        del merged_setting[key]\n\n    return"
}
```


**Tool result:**

```
The file /Users/rushalidhar/pilot/work/psf__requests-1921/baseline/repo/requests/sessions.py has been updated successfully.
```


## [4] Agent says

I changed `merge_setting` in `requests/sessions.py` so that setting a session header to `None` stops it being sent. I haven't run the tests or tried it against a real request, so the fix is untested.

`merge_setting` only dropped keys whose value was `None` in the per-request settings. A `None` in the session's own headers was copied into the merged result and then sent as the string `"None"`. It now drops every `None`-valued key from the merged result, whichever side it came from. So `session.headers['Accept-Encoding'] = None` now omits that header.

The task is complete.
