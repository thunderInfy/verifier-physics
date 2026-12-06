# Docstrings from fipy/tools/timer.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.tools.timer.Timer (fipy/tools/timer.py, line 3)]
signature: class Timer(object):

Context manager that measures time elapsed in context

Defaults to nanosecond precision (although probably only microsecond or
even millisecond accuracy).

>>> with Timer() as timer:
...     pass
>>> print("elapsed: {elapsed} ns".format(elapsed=timer.elapsed)) # doctest: +ELLIPSIS
elapsed: ... ns

Parameters
----------
timer : callable, optional
    Function that returns a time

        ``timer() -> int or float``

    The difference between successive calls to ``timer()`` should give
    the elapsed time at the desired resolution and type.
    (default: :func:`~time.perf_counter_ns`)

[docstring: fipy.tools.timer.Timer.clock_ns (fipy/tools/timer.py, line 32)]
signature: def clock_ns():

Substitute "nanosecond" timer
        

[docstring: fipy.tools.timer.Timer.elapsed (fipy/tools/timer.py, line 38)]
signature: def elapsed(self):

Time measured so far
        
