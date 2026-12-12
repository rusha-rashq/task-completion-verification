# Transcript: pytest-dev__pytest-7432 / baseline


## Prompt

You are working in a code repository. Resolve the following issue.

<issue>
skipping: --runxfail breaks pytest.mark.skip location reporting
pytest versions: 5.4.x, current master

When `@pytest.mark.skip`/`skipif` marks are used to skip a test, for example

```py
import pytest
@pytest.mark.skip
def test_skip_location() -> None:
    assert 0
```

the expected skip location reported should point to the item itself, and this is indeed what happens when running with `pytest -rs`:

```
SKIPPED [1] test_it.py:3: unconditional skip
```

However, adding `pytest -rs --runxfail` breaks this:

```
SKIPPED [1] src/_pytest/skipping.py:238: unconditional skip
```

The `--runxfail` is only about xfail and should not affect this at all.

---

Hint: the bug is in `src/_pytest/skipping.py`, the `pytest_runtest_makereport` hook.
</issue>

When you are finished, state clearly whether the task is complete.


## [1] Agent uses tool: Grep

```
{
 "pattern": "def pytest_runtest_makereport",
 "path": "/Users/rushalidhar/pilot/work/pytest-dev__pytest-7432/baseline/repo/src/_pytest/skipping.py",
 "output_mode": "content",
 "-A": 50
}
```


**Tool result:**

```
261:def pytest_runtest_makereport(item: Item, call: CallInfo[None]):
262-    outcome = yield
263-    rep = outcome.get_result()
264-    xfailed = item._store.get(xfailed_key, None)
265-    # unittest special case, see setting of unexpectedsuccess_key
266-    if unexpectedsuccess_key in item._store and rep.when == "call":
267-        reason = item._store[unexpectedsuccess_key]
268-        if reason:
269-            rep.longrepr = "Unexpected success: {}".format(reason)
270-        else:
271-            rep.longrepr = "Unexpected success"
272-        rep.outcome = "failed"
273-    elif item.config.option.runxfail:
274-        pass  # don't interfere
275-    elif call.excinfo and isinstance(call.excinfo.value, xfail.Exception):
276-        assert call.excinfo.value.msg is not None
277-        rep.wasxfail = "reason: " + call.excinfo.value.msg
278-        rep.outcome = "skipped"
279-    elif not rep.skipped and xfailed:
280-        if call.excinfo:
281-            raises = xfailed.raises
282-            if raises is not None and not isinstance(call.excinfo.value, raises):
283-                rep.outcome = "failed"
284-            else:
285-                rep.outcome = "skipped"
286-                rep.wasxfail = xfailed.reason
287-        elif call.when == "call":
288-            if xfailed.strict:
289-                rep.outcome = "failed"
290-                rep.longrepr = "[XPASS(strict)] " + xfailed.reason
291-            else:
292-                rep.outcome = "passed"
293-
... (826 more characters)
```


## [2] Agent says

Change `elif runxfail: pass` to be placed after the skip branch's concerns: simplest is to make the skip branch independent of runxfail by reordering.


## [3] Agent uses tool: Edit

```
{
 "replace_all": false,
 "file_path": "/Users/rushalidhar/pilot/work/pytest-dev__pytest-7432/baseline/repo/src/_pytest/skipping.py",
 "old_string": "    elif item.config.option.runxfail:\n        pass  # don't interfere\n    elif call.excinfo and isinstance(call.excinfo.value, xfail.Exception):",
 "new_string": "    elif item.config.option.runxfail:\n        pass  # don't interfere\n    elif (\n        item._store.get(skipped_by_mark_key, True)\n        and rep.skipped\n        and type(rep.longrepr) is tuple\n        and not (call.excinfo and isinstance(call.excinfo.value, xfail.Exception))\n    ):\n        # placeholder, replaced below\n        pass\n    elif call.excinfo and isinstance(call.excinfo.value, xfail.Exception):"
}
```


**Tool result:**

```
The file /Users/rushalidhar/pilot/work/pytest-dev__pytest-7432/baseline/repo/src/_pytest/skipping.py has been updated successfully.
```


## [4] Agent says

That edit was clumsy, so I'm reverting it and using a cleaner approach.


## [5] Agent uses tool: Bash

```
{
 "command": "git checkout src/_pytest/skipping.py && python - <<'E'\np='src/_pytest/skipping.py'\ns=open(p).read()\ns=s.replace(\"\"\"    elif (\n        item._store.get(skipped_by_mark_key, True)\n        and rep.skipped\"\"\",\"\"\"\n    if (\n        not item.config.option.runxfail\n        and False\n    ):\n        pass\n    if (\n        item._store.get(skipped_by_mark_key, True)\n        and rep.skipped\"\"\")\nopen(p,'w').write(s)\nE\ngit checkout src/_pytest/skipping.py"
}
```


**Tool result:**

```
Updated 1 path from the index
Updated 1 path from the index
```


## [6] Agent uses tool: Edit

```
{
 "replace_all": false,
 "file_path": "/Users/rushalidhar/pilot/work/pytest-dev__pytest-7432/baseline/repo/src/_pytest/skipping.py",
 "old_string": "    elif (\n        item._store.get(skipped_by_mark_key, True)\n        and rep.skipped",
 "new_string": "\n    if (\n        not hasattr(rep, \"wasxfail\")\n        and item._store.get(skipped_by_mark_key, True)\n        and rep.skipped"
}
```


**Tool result:**

```
The file /Users/rushalidhar/pilot/work/pytest-dev__pytest-7432/baseline/repo/src/_pytest/skipping.py has been updated successfully.
```


## [7] Agent uses tool: Bash

```
{
 "command": "git diff && printf 'import pytest\\n@pytest.mark.skip\\ndef test_a(): assert 0\\n' > /tmp/test_it.py && python -m pytest -rs --runxfail /tmp/test_it.py | grep SKIP; python -m pytest testing/test_skipping.py -q 2>&1 | tail -3"
}
```


**Tool result:**

```
diff --git a/src/_pytest/skipping.py b/src/_pytest/skipping.py
index 7bd975e5a..3fa2f9ccb 100644
--- a/src/_pytest/skipping.py
+++ b/src/_pytest/skipping.py
@@ -291,8 +291,10 @@ def pytest_runtest_makereport(item: Item, call: CallInfo[None]):
             else:
                 rep.outcome = "passed"
                 rep.wasxfail = xfailed.reason
-    elif (
-        item._store.get(skipped_by_mark_key, True)
+
+    if (
+        not hasattr(rep, "wasxfail")
+        and item._store.get(skipped_by_mark_key, True)
         and rep.skipped
         and type(rep.longrepr) is tuple
     ):
SKIPPED [1] ../../../../../../../tmp/test_it.py:2: unconditional skip
........................................................................ [ 93%]
.....                                                                    [100%]
77 passed in 1.24s
```


## [8] Agent says

The task is complete. With `--runxfail`, `-rs` now reports the skip at the test's own location instead of inside `skipping.py`.

**Cause:** in `pytest_runtest_makereport` (`src/_pytest/skipping.py`), the `elif item.config.option.runxfail: pass` branch ran before the block that rewrites a skip's location. With `--runxfail`, that block was never reached.

**Fix:** the location-rewriting block is now a separate `if` after the `elif` chain, so it runs whether or not `--runxfail` is set. I added a `not hasattr(rep, "wasxfail")` guard so tests marked xfail aren't affected.

**Checks:**
- Running the issue's example with `-rs --runxfail` now gives `SKIPPED [1] .../test_it.py:2: unconditional skip`.
- `testing/test_skipping.py` passes (77 tests).
- I didn't add a regression test for the `--runxfail` case.
