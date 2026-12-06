# Docstrings from deploy/scripts/plottools/plottools.py (Python; signature line and docstring only, code bodies not shown)

[docstring: deploy.scripts.plottools.plottools.cache_to_file (deploy/scripts/plottools/plottools.py, line 15)]
signature: def cache_to_file(targetbase, update=False, arg0=False):

Factory for a decorator that caches the result of
function and stores it to a target file.

targetbase: base path to cache file
update: force cache update
arg0: append cache name by first argument converted to string

Example: Creates file "_cache_7.pickle" with `int(7)`.

@cache_to_file("_cache.pickle", arg0=True)
[code block removed]
F(7)

[docstring: deploy.scripts.plottools.plottools.units (deploy/scripts/plottools/plottools.py, line 172)]
signature: def units(s):

Extracts space separated words and:
* adds thin spaces if word is '/'
* wraps by \mathrm{} if word consists of [a-zA-Z] and does not start with '\'
Then removes spaces before '^'.

Example:
>>> units('Pa \cdot s / m ^3')
'\mathrm{Pa} \cdot \mathrm{s} \,/\, \mathrm{m}^3'

[docstring: deploy.scripts.plottools.plottools.savelegend (deploy/scripts/plottools/plottools.py, line 244)]
signature: def savelegend(fig, ax, path, detect_codes=False, **kwargs):

detect_codes: prepend labels with style codes detected from lines

[docstring: deploy.scripts.plottools.plottools.code_to_style (deploy/scripts/plottools/plottools.py, line 279)]
signature: def code_to_style(code):

code: `str` or array-like
    Line code (line, color, marker).
    Examples: '123', [1, 2, 3]
