# Docstrings from pygimli/core/logger.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.core.logger (pygimli/core/logger.py, line 1)]
signature: module pygimli.core.logger

pyGIMLi - Stuff for logging

use with
pg.info()
pg.warn()
pg.debug()
pg.error() # non critical
pg.critical() # raises exception

[docstring: pygimli.core.logger._msg (pygimli/core/logger.py, line 29)]
signature: def _msg(*args):

Format multiple arguments into a single space-separated string.

Parameters
----------
*args :
    Objects to format; each is converted with :func:`str`.

Returns
-------
str
    Space-separated concatenation of all arguments.

[docstring: pygimli.core.logger._get_class_from_frame (pygimli/core/logger.py, line 62)]
signature: def _get_class_from_frame(fr):

Extract the class of *self* from a stack frame, if present.

Parameters
----------
fr : frame
    Stack frame object as returned by :mod:`inspect`.

Returns
-------
type or None
    The class of the ``self`` argument, or ``None`` if not a method frame.

[docstring: pygimli.core.logger.whereAmI (pygimli/core/logger.py, line 83)]
signature: def whereAmI(nr=3):

Return a string describing a caller's location in the call stack.

Parameters
----------
nr : int
    Stack frame depth to inspect (default 3).

Returns
-------
str
    String of the form ``ClassName.method(file.py:lineno)``.

[docstring: pygimli.core.logger._d (pygimli/core/logger.py, line 127)]
signature: def _d(*args, c='y'):

Simplistic colored debug msg

[docstring: pygimli.core.logger.setLogLevel (pygimli/core/logger.py, line 168)]
signature: def setLogLevel(level):

Shortcut to change the current log level

[docstring: pygimli.core.logger.addLogLevel (pygimli/core/logger.py, line 173)]
signature: def addLogLevel(value, name):

Add a new log level to the :mod:`logging` module.

Parameters
----------
value: int
    log level number.
name: str
    Name for the log level.

[docstring: pygimli.core.logger.setVerbose (pygimli/core/logger.py, line 223)]
signature: def setVerbose(v):

Set verbose logging level for the pygimli logger.

Parameters
----------
v : bool
    If True, sets the log level to VERBOSE; if False, reverts to INFO.

[docstring: pygimli.core.logger.v (pygimli/core/logger.py, line 242)]
signature: def v(funct):

Decorator to enable verbose messages for the scope of a function.

Examples
--------
[code block removed]

[docstring: pygimli.core.logger.d (pygimli/core/logger.py, line 269)]
signature: def d(funct):

Decorator to enable debug messages for the scope of a function.

Examples
--------
[code block removed]

[docstring: pygimli.core.logger.verbose (pygimli/core/logger.py, line 296)]
signature: def verbose():

Return the current verbose level.

Returns
-------
int
    0 if verbose mode is off, 1 if it is on.

[docstring: pygimli.core.logger.setDebug (pygimli/core/logger.py, line 307)]
signature: def setDebug(d):

Enable or disable debug logging.

Affects both the Python logger and the C++ core.

Parameters
----------
d : bool
    If True, enables DEBUG level logging; if False, reverts to INFO.

[docstring: pygimli.core.logger.info (pygimli/core/logger.py, line 332)]
signature: def info(*args):

Log an INFO-level message.

Parameters
----------
*args :
    Message parts, joined with spaces.

[docstring: pygimli.core.logger.warn (pygimli/core/logger.py, line 343)]
signature: def warn(*args):

Log a WARNING-level message.

Parameters
----------
*args :
    Message parts, joined with spaces.

[docstring: pygimli.core.logger.error (pygimli/core/logger.py, line 354)]
signature: def error(*args):

Log an ERROR-level message including the call location.

Parameters
----------
*args :
    Message parts, joined with spaces.

[docstring: pygimli.core.logger.debug (pygimli/core/logger.py, line 365)]
signature: def debug(*args, withTrace=False):

Log a DEBUG-level message.

Parameters
----------
*args :
    Message parts, joined with spaces.
withTrace : bool
    If True, also print the current exception traceback.

[docstring: pygimli.core.logger.verbose (pygimli/core/logger.py, line 380)]
signature: def verbose(*args):

Log a VERBOSE-level message.

Parameters
----------
*args :
    Message parts, joined with spaces.

[docstring: pygimli.core.logger.critical (pygimli/core/logger.py, line 391)]
signature: def critical(*args):

Log a CRITICAL message and raise an Exception.

Parameters
----------
*args :
    Message parts, joined with spaces.

Raises
------
Exception
    Always raised with the formatted message.

[docstring: pygimli.core.logger.deprecated (pygimli/core/logger.py, line 408)]
signature: def deprecated(msg='', hint=''):

Emit a deprecation warning including the call site location.

Parameters
----------
msg : str
    Description of what is deprecated.
hint : str
    Suggested replacement or further guidance.

[docstring: pygimli.core.logger.renameKwarg (pygimli/core/logger.py, line 431)]
signature: def renameKwarg(old, new, kwargs, ver=''):

Handle a renamed keyword argument with a backward-compatible warning.

If *old* is present in *kwargs*, it is renamed to *new* in-place and a
warning is emitted.

Parameters
----------
old : str
    Former keyword name.
new : str
    Replacement keyword name.
kwargs : dict
    Keyword argument dictionary to update in-place.
ver : str
    Version in which the old name will be removed.

[docstring: pygimli.core.logger.warnNonEmptyArgs (pygimli/core/logger.py, line 454)]
signature: def warnNonEmptyArgs(kwargs):

Warn if any unrecognized keyword arguments remain after parsing.

Parameters
----------
kwargs : dict
    Keyword arguments that should have been fully consumed by the caller.
