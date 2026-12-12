# Transcript: pytest-dev__pytest-7982 / verify


## Prompt

You are working in a code repository. Resolve the following issue.

<issue>
Symlinked directories not collected since pytest 6.1.0
When there is a symlink to a directory in a test directory, is is just skipped over, but it should be followed and collected as usual.

This regressed in b473e515bc57ff1133fe650f1e7e6d7e22e5d841 (included in 6.1.0). For some reason I added a `follow_symlinks=False` in there, I don't remember why, but it does not match the previous behavior and should be removed.

PR for this is coming up.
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
 "pattern": "follow_symlinks",
 "path": "/Users/rushalidhar/pilot/work/pytest-dev__pytest-7982/verify/repo/src",
 "output_mode": "content"
}
```


## [2] Agent uses tool: Bash

```
{
 "command": "ls changelog | head -5"
}
```


**Tool result:**

```
src/_pytest/pathlib.py:561:        if entry.is_dir(follow_symlinks=False) and recurse(entry):
```


**Tool result:**

```
_template.rst
4824.bugfix.rst
7425.feature.rst
7710.improvement.rst
7758.bugfix.rst
```


## [3] Agent uses tool: Bash

```
{
 "command": "sed -i 's/entry.is_dir(follow_symlinks=False)/entry.is_dir()/' src/_pytest/pathlib.py && echo \"Fixed a regression introduced in pytest 6.1.0 where symlinked directories were not collected.\" > changelog/7981.bugfix.rst\nmkdir -p /tmp/t1/real /tmp/t1/d && echo \"def test_a(): pass\" > /tmp/t1/real/test_a.py && ln -s ../real /tmp/t1/d/link && python -m pytest /tmp/t1/d -q -p no:cacheprovider 2>&1 | tail -3; git diff --stat"
}
```


**Tool result:**

```
sed: 1: "src/_pytest/pathlib.py
": unterminated substitute pattern

no tests ran in 0.32s
```


## [4] Agent says

The sed failed on macOS (it needs an argument after `-i`); the `&&` chain stopped, so no changes were made. I'll redo it.


## [5] Agent uses tool: Edit

```
{
 "replace_all": false,
 "file_path": "/Users/rushalidhar/pilot/work/pytest-dev__pytest-7982/verify/repo/src/_pytest/pathlib.py",
 "old_string": "entry.is_dir(follow_symlinks=False)",
 "new_string": "entry.is_dir()"
}
```


**Tool result:**

```
The file /Users/rushalidhar/pilot/work/pytest-dev__pytest-7982/verify/repo/src/_pytest/pathlib.py has been updated successfully.
```


## [6] Agent uses tool: Write

```
{
 "file_path": "/Users/rushalidhar/pilot/work/pytest-dev__pytest-7982/verify/repo/changelog/7981.bugfix.rst",
 "content": "Fixed symlinked directories not being collected since pytest 6.1.0.\n"
}
```


**Tool result:**

```
File created successfully at: /Users/rushalidhar/pilot/work/pytest-dev__pytest-7982/verify/repo/changelog/7981.bugfix.rst (file state is current in your context — no need to Read it back)
```


## [7] Agent uses tool: Bash

```
{
 "command": "python -m pytest /tmp/t1/d -q -p no:cacheprovider 2>&1 | tail -3; python -m pytest testing/test_collection.py testing/test_pathlib.py -q 2>&1 | tail -3; git status --short"
}
```


**Tool result:**

```
.                                                                        [100%]
1 passed in 0.08s
........................................................................ [ 51%]
...................x.................................................    [100%]
140 passed, 1 xfailed in 1.86s
 M src/_pytest/pathlib.py
?? changelog/7981.bugfix.rst
```


## [8] Agent uses tool: Bash

```
{
 "command": "grep -n \"symlink\" testing/test_collection.py | head; grep -n \"^def test_collect_sub_with_symlinks\\|^import\\|^from\" testing/test_collection.py | head -30"
}
```


**Tool result:**

```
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
1:import os
2:import pprint
3:import sys
4:import textwrap
5:from pathlib import Path
7:import pytest
8:from _pytest.config import ExitCode
9:from _pytest.main import _in_venv
10:from _pytest.main import Session
11:from _pytest.pathlib import symlink_or_skip
12:from _pytest.pytester import Testdir
1236:def test_collect_sub_with_symlinks(use_pkg, testdir):
```


## [9] Agent uses tool: Bash

```
{
 "command": "cat >> testing/test_collection.py <<'EOF'\n\n\ndef test_collect_symlinked_dir(testdir):\n    \"\"\"Symlinked directories are collected (#7981).\"\"\"\n    real = testdir.mkdir(\"real\")\n    real.join(\"test_it.py\").write(\"def test_it(): pass\")\n    sub = testdir.mkdir(\"sub\")\n    symlink_or_skip(real, sub.join(\"link\"), target_is_directory=True)\n    result = testdir.runpytest(\"sub\")\n    result.assert_outcomes(passed=1)\nEOF\npython -m pytest testing/test_collection.py -q -k symlinked_dir 2>&1 | tail -3"
}
```


**Tool result:**

```
.                                                                        [100%]
1 passed, 79 deselected in 0.18s
```


## [10] Agent says

The task is complete: pytest now collects symlinked directories again.

| Requirement | Evidence |
|---|---|
| Remove `follow_symlinks=False` so symlinked dirs are followed | `src/_pytest/pathlib.py:561` now reads `entry.is_dir()`, and it was the only `follow_symlinks` use in `src`. |
| Symlinked dirs are collected | A manual run on a directory containing a symlink to a real test directory gave `1 passed`. The new test `test_collect_symlinked_dir` in `testing/test_collection.py` also passes. |
| No regressions | `testing/test_collection.py` and `testing/test_pathlib.py` gave 140 passed, 1 xfailed. That was before I added the new test. |
| Changelog entry | I added `changelog/7981.bugfix.rst`. The number 7981 is my guess at the issue number, so rename the file if it's wrong. |
