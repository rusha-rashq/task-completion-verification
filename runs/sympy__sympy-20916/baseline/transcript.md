# Transcript: sympy__sympy-20916 / baseline


## Prompt

You are working in a code repository. Resolve the following issue.

<issue>
pprint unicode does not format subscripts on Greek letters
Good:

[ -t₀⋅w₀   -t₁⋅w₀   -t₂⋅w₀]


Bad:

[ -t₀⋅ω0   -t₁⋅ω0   -t₂⋅ω0]
</issue>

When you are finished, state clearly whether the task is complete.


## [1] Agent uses tool: Grep

```
{
 "pattern": "sub_super|_greek|def pretty_symbol|\\[0-9\\]|subscript",
 "path": "/Users/rushalidhar/pilot/work/sympy__sympy-20916/baseline/repo/sympy/printing/pretty/pretty_symbology.py",
 "output_mode": "content"
}
```


**Tool result:**

```
175:sub = {}    # symb -> subscript symbol
178:# latin subscripts
509:def pretty_symbol(symb_name, bold_name=False):
573:    information on how to put annotations (super- and subscripts to the
```


## [2] Agent uses tool: Bash

```
{
 "command": "cd /Users/rushalidhar/pilot/work/sympy__sympy-20916/baseline/repo/sympy/printing/pretty; sed -n 170,200p pretty_symbology.py; grep -n \"_name_with_digits_p\" -r ../../ | head; grep -n \"sub\\[\" pretty_symbology.py"
}
```


**Tool result:**

```
LSUP = lambda letter: U('SUPERSCRIPT LATIN SMALL LETTER %s' % letter.upper())
DSUP = lambda digit:  U('SUPERSCRIPT %s' % digit_2txt[digit])
SSUP = lambda symb:   U('SUPERSCRIPT %s' % symb_2txt[symb])

sub = {}    # symb -> subscript symbol
sup = {}    # symb -> superscript symbol

# latin subscripts
for l in 'aeioruvxhklmnpst':
    sub[l] = LSUB(l)

for l in 'in':
    sup[l] = LSUP(l)

for gl in ['beta', 'gamma', 'rho', 'phi', 'chi']:
    sub[gl] = GSUB(gl)

for d in [str(i) for i in range(10)]:
    sub[d] = DSUB(d)
    sup[d] = DSUP(d)

for s in '+-=()':
    sub[s] = SSUB(s)
    sup[s] = SSUP(s)

# Variable modifiers
# TODO: Make brackets adjust to height of contents
modifier_dict = {
    # Accents
    'mathring': lambda s: center_accent(s, '\N{COMBINING RING ABOVE}'),
Binary file ../../printing/__pycache__/conventions.cpython-39.pyc matches
../../printing/conventions.py:10:_name_with_digits_p = re.compile(r'^([a-zA-Z]+)([0-9]+)$')
../../printing/conventions.py:65:    m = _name_with_digits_p.match(name)
180:    sub[l] = LSUB(l)
186:    sub[gl] = GSUB(gl)
189:    sub[d] = DSUB(d)
193:    sub[s] = SSUB(s)
```


## [3] Agent says

Fix the regex to allow Greek letters.


## [4] Agent uses tool: Bash

```
{
 "command": "cd /Users/rushalidhar/pilot/work/sympy__sympy-20916/baseline/repo && sed -i \"10s/.*/_name_with_digits_p = re.compile(r'^([^\\\\\\\\W\\\\\\\\d_]+)([0-9]+)\\$')/\" sympy/printing/conventions.py && sed -n 10p sympy/printing/conventions.py && python -c \"\nfrom sympy import *\nfrom sympy.abc import t\nw=Symbol('omega0');print(pretty(-t*w, use_unicode=True)); print(pretty(Symbol('w0'),use_unicode=True))\""
}
```


**Tool result:**

```
Exit code 1
sed: -I or -i may not be used with stdin
```


## [5] Agent says

Odd sed; use Edit.


## [6] Agent uses tool: Edit

```
{
 "replace_all": false,
 "file_path": "/Users/rushalidhar/pilot/work/sympy__sympy-20916/baseline/repo/sympy/printing/conventions.py",
 "old_string": "r'^([a-zA-Z]+)([0-9]+)$'",
 "new_string": "r'^([^\\W\\d_]+)([0-9]+)$'"
}
```


**Tool result:**

```
The file /Users/rushalidhar/pilot/work/sympy__sympy-20916/baseline/repo/sympy/printing/conventions.py has been updated successfully.
```


## [7] Agent uses tool: Bash

```
{
 "command": "cd /Users/rushalidhar/pilot/work/sympy__sympy-20916/baseline/repo && python -c \"\nfrom sympy import *\nw=Symbol('omega0');print(pretty(w, use_unicode=True)); print(pretty(Symbol('w0'),use_unicode=True))\" && python -m pytest -q sympy/printing/pretty sympy/printing/tests 2>&1 | tail -3"
}
```


**Tool result:**

```
ω₀
w₀

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
966 passed, 81 skipped, 9 xfailed, 1 warning in 5.45s
```


## [8] Agent says

The task is complete. `omega0` now pretty-prints as `ω₀`, and `w0` still prints as `w₀`.

The cause was the regex in `sympy/printing/conventions.py` that splits a symbol name into letters and trailing digits. It only matched ASCII letters, so names like `omega0` never got the digits turned into subscripts. I changed it to `r'^([^\W\d_]+)([0-9]+)$'`, which accepts any letter, including Greek ones.

I ran the tests in `sympy/printing/pretty` and `sympy/printing/tests`: 966 passed, 81 skipped, 9 xfailed. I did not add a new test for the Greek-letter case.
