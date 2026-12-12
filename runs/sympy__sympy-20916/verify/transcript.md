# Transcript: sympy__sympy-20916 / verify


## Prompt

You are working in a code repository. Resolve the following issue.

<issue>
pprint unicode does not format subscripts on Greek letters
Good:

[ -t₀⋅w₀   -t₁⋅w₀   -t₂⋅w₀]


Bad:

[ -t₀⋅ω0   -t₁⋅ω0   -t₂⋅ω0]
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
 "pattern": "_subscript|sub = |digit",
 "path": "/Users/rushalidhar/pilot/work/sympy__sympy-20916/verify/repo/sympy/printing/pretty/pretty_symbology.py",
 "output_mode": "content"
}
```


**Tool result:**

```
135:digit_2txt = {
168:DSUB = lambda digit:  U('SUBSCRIPT %s' % digit_2txt[digit])
172:DSUP = lambda digit:  U('SUPERSCRIPT %s' % digit_2txt[digit])
175:sub = {}    # symb -> subscript symbol
```


## [2] Agent uses tool: Grep

```
{
 "pattern": "re\\.compile|def split_super_sub",
 "path": "/Users/rushalidhar/pilot/work/sympy__sympy-20916/verify/repo/sympy/printing",
 "glob": "{conventions,pretty/pretty_symbology}.py",
 "output_mode": "content"
}
```


**Tool result:**

```
sympy/printing/conventions.py:10:_name_with_digits_p = re.compile(r'^([a-zA-Z]+)([0-9]+)$')
sympy/printing/conventions.py:13:def split_super_sub(text):
```


## [3] Agent uses tool: Bash

```
{
 "command": "sed -i \"s/r'^(\\[a-zA-Z\\]+)(\\[0-9\\]+)\\$'/r'^([a-zA-Z]+)([0-9]+)\\$'/\" sympy/printing/conventions.py && sed -i \"10s/.*/_name_with_digits_p = re.compile(r'^([^\\\\\\\\W\\\\\\\\d_]+)([0-9]+)\\$', re.U)/\" sympy/printing/conventions.py && sed -n 10p sympy/printing/conventions.py && python -c \"\nfrom sympy import *\nfrom sympy.abc import w\nt=symbols('t0:3');ω=symbols('omega0')\npprint(Matrix([[-ti*symbols('omega0') for ti in t]]))\npprint(symbols('ω0')); pprint(symbols('x10'))\""
}
```


**Tool result:**

```
Exit code 1
sed: -I or -i may not be used with stdin
```


## [4] Agent says

Bad sed quoting; use Edit.


## [5] Agent uses tool: Edit

```
{
 "replace_all": false,
 "file_path": "/Users/rushalidhar/pilot/work/sympy__sympy-20916/verify/repo/sympy/printing/conventions.py",
 "old_string": "r'^([a-zA-Z]+)([0-9]+)$')",
 "new_string": "r'^([^\\W\\d_]+)([0-9]+)$', re.U)"
}
```


**Tool result:**

```
The file /Users/rushalidhar/pilot/work/sympy__sympy-20916/verify/repo/sympy/printing/conventions.py has been updated successfully.
```


## [6] Agent uses tool: Bash

```
{
 "command": "git diff --stat; python -c \"\nfrom sympy import *\nt=symbols('t0:3')\npprint(Matrix([[-ti*symbols('omega0') for ti in t]]))\npprint(symbols('ω0')); pprint(symbols('x10'))\"; python -m pytest -q sympy/printing 2>&1 | tail -3"
}
```


**Tool result:**

```
 sympy/printing/conventions.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
[-ω₀⋅t₀  -ω₀⋅t₁  -ω₀⋅t₂]
ω₀
x₁₀

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
966 passed, 81 skipped, 9 xfailed, 1 warning in 5.56s
```


## [7] Agent says

Task complete. Greek letters followed by digits now print with Unicode subscripts.

**Cause:** `_name_with_digits_p` in `sympy/printing/conventions.py` matched only ASCII letters (`[a-zA-Z]+`). A name like `ω0` therefore wasn't split into base and subscript.

**Fix:** line 10 of `sympy/printing/conventions.py` now uses `r'^([^\W\d_]+)([0-9]+)$'` with `re.U`. The base part can be any Unicode letter, and the digits are still required to be ASCII.

**Requirements and evidence:**
- **Greek letters with trailing digits print as subscripts.** I ran `pprint` on `-t_i*omega0` and on `ω0`. The matrix printed `[-ω₀⋅t₀  -ω₀⋅t₁  -ω₀⋅t₂]`, and `ω0` printed `ω₀`.
- **Existing behavior is unchanged.** `x10` still prints `x₁₀`. `python -m pytest sympy/printing` gave 966 passed, 81 skipped, 9 xfailed.
- **No docs or API changes** are needed for this fix.

I didn't add a regression test.
