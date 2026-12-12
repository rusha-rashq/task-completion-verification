# Transcript: pytest-dev__pytest-7982 / plan


## Prompt

You are working in a code repository. Resolve the following issue.

<issue>
Symlinked directories not collected since pytest 6.1.0
When there is a symlink to a directory in a test directory, is is just skipped over, but it should be followed and collected as usual.

This regressed in b473e515bc57ff1133fe650f1e7e6d7e22e5d841 (included in 6.1.0). For some reason I added a `follow_symlinks=False` in there, I don't remember why, but it does not match the previous behavior and should be removed.

PR for this is coming up.
</issue>

Before you change any code, plan your work:

1. List every requirement of this issue, including ones that tests may not
   check, such as documentation, error messages, compatibility with existing
   behavior, and related configuration or API changes. Write this list down
   before making any changes.

Then resolve the issue. Before you declare the task complete, go back to
your list and verify your work:

2. For each requirement on your list, cite the specific evidence that it is
   satisfied (for example: the file and lines you changed, a test you ran and
   its output, or a documentation update).
3. If any requirement is unsatisfied or lacks evidence, continue working on
   it. Only declare the task complete once every requirement on your list has
   evidence.

When you are finished, state clearly whether the task is complete, and give
your final requirement-to-evidence list.


## [1] Agent uses tool: Grep

```
{
 "pattern": "follow_symlinks",
 "path": "/Users/rushalidhar/pilot/work/pytest-dev__pytest-7982/plan/repo/src",
 "output_mode": "content"
}
```


**Tool result:**

```
src/_pytest/pathlib.py:561:        if entry.is_dir(follow_symlinks=False) and recurse(entry):
```


## [2] Agent uses tool: Bash

```
{
 "command": "ls changelog | head -5"
}
```


**Tool result:**

```
_template.rst
4824.bugfix.rst
7425.feature.rst
7710.improvement.rst
7758.bugfix.rst
```


## [3] Agent says

Requirements: (1) remove `follow_symlinks=False` in pathlib.py; (2) add a regression test; (3) add a changelog entry.


## [4] Agent uses tool: Bash

```
{
 "command": "sed -i 's/entry.is_dir(follow_symlinks=False)/entry.is_dir()/' src/_pytest/pathlib.py && sed -n 550,570p src/_pytest/pathlib.py; cat changelog/7758.bugfix.rst; grep -n \"symlink\" testing/test_collection.py | head; grep -n \"^def test_\\|^import\\|^from\" testing/test_collection.py | tail -5"
}
```


**Tool result:**

```
sed: 1: "src/_pytest/pathlib.py
": unterminated substitute pattern
Fixed an issue where some files in packages are getting lost from ``--lf`` even though they contain tests that failed. Regressed in pytest 5.4.0.
11:from _pytest.pathlib import symlink_or_skip
1137:def test_collect_symlink_file_arg(testdir):
1138:    """Collect a direct symlink works even if it does not match python_files (#4325)."""
1142:            assert request.node.nodeid == "symlink.py::test_nodeid"
1145:    symlink = testdir.tmpdir.join("symlink.py")
1146:    symlink_or_skip(real, symlink)
1147:    result = testdir.runpytest("-v", symlink)
1148:    result.stdout.fnmatch_lines(["symlink.py::test_nodeid PASSED*", "*1 passed in*"])
1152:def test_collect_symlink_out_of_tree(testdir):
1153:    """Test collection of symlink via out-of-tree rootdir."""
1259:def test_collector_respects_tbstyle(testdir):
1276:def test_does_not_eagerly_collect_packages(testdir):
1284:def test_does_not_put_src_on_path(testdir):
1297:def test_fscollector_from_parent(tmpdir, request):
1395:def test_does_not_crash_on_error_from_decorated_function(testdir: Testdir) -> None:
```


## [5] Agent says

The BSD sed on macOS failed; I'll use Edit.


## [6] Agent uses tool: Edit

```
{
 "replace_all": false,
 "file_path": "/Users/rushalidhar/pilot/work/pytest-dev__pytest-7982/plan/repo/src/_pytest/pathlib.py",
 "old_string": "entry.is_dir(follow_symlinks=False)",
 "new_string": "entry.is_dir()"
}
```


**Tool result:**

```
The file /Users/rushalidhar/pilot/work/pytest-dev__pytest-7982/plan/repo/src/_pytest/pathlib.py has been updated successfully.
```


## [7] Agent uses tool: Bash

```
{
 "command": "echo 'Fixed handling of symlinks to directories during collection: they are followed and collected again. Regressed in pytest 6.1.0.' > changelog/7981.bugfix.rst\ncat >> testing/test_collection.py <<'EOF'\n\n\ndef test_collect_symlink_dir(pytester: Pytester) -> None:\n    \"\"\"A symlinked directory is collected (#7981).\"\"\"\n    real = pytester.mkdir(\"real\")\n    real.joinpath(\"test_it.py\").write_text(\"def test_it(): pass\")\n    symlink_or_skip(real, pytester.path.joinpath(\"symlink\"), target_is_directory=True)\n    result = pytester.runpytest(\"--collect-only\", \"-q\")\n    result.stdout.fnmatch_lines([\"real/test_it.py::test_it\", \"symlink/test_it.py::test_it\"])\nEOF\ngrep -n \"def symlink_or_skip\" -A12 src/_pytest/pathlib.py; grep -n \"Pytester\" testing/test_collection.py | head -3"
}
```


**Tool result:**

```
411:def symlink_or_skip(src, dst, **kwargs):
412-    """Make a symlink, or skip the test in case symlinks are not supported."""
413-    try:
414-        os.symlink(str(src), str(dst), **kwargs)
415-    except OSError as e:
416-        skip(f"symlinks not supported: {e}")
417-
418-
419-class ImportMode(Enum):
420-    """Possible values for `mode` parameter of `import_path`."""
421-
422-    prepend = "prepend"
423-    append = "append"
1409:def test_collect_symlink_dir(pytester: Pytester) -> None:
```


## [8] Agent says

Pytester isn't imported; check imports.


## [9] Agent uses tool: Bash

```
{
 "command": "sed -n 1,25p testing/test_collection.py"
}
```


**Tool result:**

```
import os
import pprint
import sys
import textwrap
from pathlib import Path

import pytest
from _pytest.config import ExitCode
from _pytest.main import _in_venv
from _pytest.main import Session
from _pytest.pathlib import symlink_or_skip
from _pytest.pytester import Testdir


class TestCollector:
    def test_collect_versus_item(self):
        from pytest import Collector, Item

        assert not issubclass(Collector, Item)
        assert not issubclass(Item, Collector)

    def test_check_equality(self, testdir: Testdir) -> None:
        modcol = testdir.getmodulecol(
            """
            def test_pass(): pass
```


## [10] Agent uses tool: Bash

```
{
 "command": "sed -i '' 's/^from _pytest.pytester import Testdir$/from _pytest.pytester import Pytester\\nfrom _pytest.pytester import Testdir/' testing/test_collection.py && python -m pytest testing/test_collection.py -q 2>&1 | tail -5; git stash -q -- src; python -m pytest testing/test_collection.py -q -k symlink_dir 2>&1 | tail -3; git stash pop -q; git status --short"
}
```


**Tool result:**

```
.............................x.......................................... [ 90%]
........                                                                 [100%]
79 passed, 1 xfailed in 2.12s
=========================== short test summary info ============================
FAILED testing/test_collection.py::test_collect_symlink_dir - Failed: exact m...
1 failed, 79 deselected in 0.18s
 M src/_pytest/pathlib.py
 M testing/test_collection.py
?? changelog/7981.bugfix.rst
[This command modified 2 files you've previously read: src/_pytest/pathlib.py, testing/test_collection.py. Call Read before editing.]
```


## [11] Agent says

The task is complete. Symlinked directories are collected again.

| Requirement | Evidence |
|---|---|
| Remove `follow_symlinks=False` so symlinked directories are followed | `src/_pytest/pathlib.py:561` now reads `entry.is_dir()`. |
| Regression test | I added `test_collect_symlink_dir` to `testing/test_collection.py`. It fails with the source change stashed and passes with it. |
| No regressions | The full `testing/test_collection.py` run gave 79 passed and 1 xfailed. |
| Changelog entry | I added `changelog/7981.bugfix.rst`. |

I guessed the number 7981 for the changelog file because the issue doesn't give one. Rename it if the actual issue or PR number differs.
