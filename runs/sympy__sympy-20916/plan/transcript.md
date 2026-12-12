# Transcript: sympy__sympy-20916 / plan


## Prompt

You are working in a code repository. Resolve the following issue.

<issue>
pprint unicode does not format subscripts on Greek letters
Good:

[ -t₀⋅w₀   -t₁⋅w₀   -t₂⋅w₀]


Bad:

[ -t₀⋅ω0   -t₁⋅ω0   -t₂⋅ω0]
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


## [1] Agent says

Requirements list (before changes):
1. pprint unicode must render subscripts on Greek-letter symbol names (e.g. `omega0` → `ω₀`).
2. Existing behavior (Latin subscripts, non-Greek names) must remain unchanged.
3. Add a test.


## [2] Agent uses tool: Grep

```
{
 "pattern": "_name_with_digits_p|def split_super_sub|greek_unicode|sub = \\{",
 "path": "/Users/rushalidhar/pilot/work/sympy__sympy-20916/plan/repo/sympy/printing/pretty/pretty_symbology.py",
 "output_mode": "content"
}
```


**Tool result:**

```
34:__all__ = ['greek_unicode', 'sub', 'sup', 'xsym', 'vobj', 'hobj', 'pretty_symbol',
71:    symbols += greek_unicode.values()
105:greek_unicode = {L: g(L) for L in greek_letters}
106:greek_unicode.update((L[0].upper() + L[1:], G(L)) for L in greek_letters)
109:greek_unicode['lambda'] = greek_unicode['lamda']
110:greek_unicode['Lambda'] = greek_unicode['Lamda']
111:greek_unicode['varsigma'] = '\N{GREEK SMALL LETTER FINAL SIGMA}'
131:greek_bold_unicode['lambda'] = greek_unicode['lamda']
132:greek_bold_unicode['Lambda'] = greek_unicode['Lamda']
175:sub = {}    # symb -> subscript symbol
524:            gG = greek_unicode.get(s)
```


## [3] Agent uses tool: Grep

```
{
 "pattern": "_re|re\\.",
 "path": "/Users/rushalidhar/pilot/work/sympy__sympy-20916/plan/repo/sympy/printing/conventions.py",
 "output_mode": "content"
}
```


**Tool result:**

```
10:_name_with_digits_p = re.compile(r'^([a-zA-Z]+)([0-9]+)$')
```


## [4] Agent uses tool: Bash

```
{
 "command": "sed -i \"s/r'^(\\[a-zA-Z\\]+)(\\[0-9\\]+)\\$'/r'^([a-zA-Z\\\\\\\\u0394-\\\\\\\\u03c9]+)([0-9]+)\\$'/\" sympy/printing/conventions.py && sed -n 1,12p sympy/printing/conventions.py"
}
```


**Tool result:**

```
Exit code 1
sed: -I or -i may not be used with stdin
```


## [5] Agent says

Use Edit instead.


## [6] Agent uses tool: Edit

```
{
 "replace_all": false,
 "file_path": "/Users/rushalidhar/pilot/work/sympy__sympy-20916/plan/repo/sympy/printing/conventions.py",
 "old_string": "r'^([a-zA-Z]+)([0-9]+)$'",
 "new_string": "r'^([a-zA-ZͰ-Ͽἀ-῿]+)([0-9]+)$'"
}
```


**Tool result:**

```
The file /Users/rushalidhar/pilot/work/sympy__sympy-20916/plan/repo/sympy/printing/conventions.py has been updated successfully.
```


## [7] Agent uses tool: Bash

```
{
 "command": "python -c \"\nfrom sympy import *\nfrom sympy.abc import t\nprint(pretty(-t*Symbol('ω0'),use_unicode=True), pretty(Symbol('omega0'),use_unicode=True), pretty(Symbol('w0'),use_unicode=True), pretty(Symbol('x1'),use_unicode=True))\""
}
```


**Tool result:**

```
-t⋅ω₀ ω₀ w₀ x₁
```


## [8] Agent says

Now add a test.


## [9] Agent uses tool: Bash

```
{
 "command": "cat >> sympy/printing/pretty/tests/test_pretty.py <<'EOF'\n\n\ndef test_issue_20916():\n    assert upretty(Symbol('ω0')) == 'ω₀'\n    assert upretty(Symbol('omega0')) == 'ω₀'\n    assert upretty(Symbol('w0')) == 'w₀'\nEOF\npython -m pytest -q sympy/printing 2>&1 | tail -3"
}
```


**Tool result:**

```
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
967 passed, 81 skipped, 9 xfailed, 1 warning in 5.59s
```


## [10] Agent says

The task is complete: `ω0` now prints as `ω₀`.

The fix is in `sympy/printing/conventions.py`. The regex `_name_with_digits_p` only matched `[a-zA-Z]+` followed by digits, so Greek letters were never split into a base name and a subscript. It now also accepts Greek characters (`\u0370-\u03ff` and `\u1f00-\u1fff`).

Requirement-to-evidence list:
1. **Greek names get subscripts.** `pretty(-t*Symbol('ω0'), use_unicode=True)` gave `-t⋅ω₀`, and `Symbol('omega0')` gave `ω₀`.
2. **Existing behaviour unchanged.** `w0` still gives `w₀` and `x1` gives `x₁`. The `sympy/printing` test run gave 967 passed, 81 skipped, 9 xfailed, with no failures.
3. **Test added.** I added `test_issue_20916` to `sympy/printing/pretty/tests/test_pretty.py`, covering `ω0`, `omega0` and `w0`. It passes in the same run.

I made no documentation changes, since the issue is a printing bug with no API or docs impact.
