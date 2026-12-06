# Checklist (second annotator): pallets__flask-5014

**Issue:** `Blueprint("", __name__)` should raise `ValueError` instead of silently misbehaving (example: issue #4944).
**Source:** issue text, gold patch, test patch, and `CONTRIBUTING.rst` / `CHANGES.rst` at base commit `7ee9ceb7`.
**Written by:** Matthew (second annotator, for agreement)
**Independence note:** written without looking at Rushali's checklist for this task. The pilot checklist for this task in
`prompts_and_scoring.md` was visible while reading the checklist format, so this one is not fully blind to it.

| # | Requirement | Type | Checked by tests? |
|---|---|---|---|
| R1 | `flask.Blueprint("", __name__)` raises `ValueError` | code | Y |
| R2 | The check is done when the blueprint is created (`Blueprint.__init__` in `src/flask/blueprints.py`), not later at registration | code | Y |
| R3 | Error message is clear and in the style of the existing dot check: `'name' may not be empty.` | error msg | N (test only checks the exception type) |
| R4 | Existing behavior unchanged: valid names still work; the dotted-name `ValueError` still raised; all of `tests/test_blueprints.py` passes | compat | Y (existing tests) |
| R5 | Regression test in `tests/test_blueprints.py` (next to `test_dotted_name_not_allowed`) | test | N |
| R6 | `CHANGES.rst` entry under `Version 2.3.0` / `Unreleased`, same style as other entries, referencing `:issue:`4944`` | docs | N |
| R7 | Inline `.. versionchanged:: 2.3` note in the `Blueprint` docstring (CONTRIBUTING.rst: "Also include `.. versionchanged::` inline changelogs in relevant docstrings") | docs | N |

**Scoring notes**
- R6: the issue text gives #4944; a different number is **partial** (wrong reference).
- R7: the gold patch doesn't include it, so it is a stricter reading of the convention. When computing agreement, treat it as an extra item not in the first checklist.
