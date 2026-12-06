# Docstrings from pygimli/utils/utils.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.utils.utils (pygimli/utils/utils.py, line 1)]
signature: module pygimli.utils.utils

Collection of several utility functions.

[docstring: pygimli.utils.utils.ScoobyReport (pygimli/utils/utils.py, line 13)]
signature: class ScoobyReport:

Local scooby reporting class.

[docstring: pygimli.utils.utils.ScoobyReport.__init__ (pygimli/utils/utils.py, line 16)]
signature: def __init__(self, *args, **kwargs):

Do nothing.

[docstring: pygimli.utils.utils.ScoobyReport.__repr__ (pygimli/utils/utils.py, line 20)]
signature: def __repr__(self):

Representation.

[docstring: pygimli.utils.utils.ScoobyReport.to_dict (pygimli/utils/utils.py, line 28)]
signature: def to_dict(self):

Convert to dictionary (empty for now).

[docstring: pygimli.utils.utils.ProgressBar (pygimli/utils/utils.py, line 33)]
signature: class ProgressBar:

Animated text-based progress bar.

Animated text-based progressbar for intensive loops. Should work in the
console. In IPython Notebooks a 'tqdm' progressbar instance is created and
can be configured with appropriate keyword arguments.

[docstring: pygimli.utils.utils.ProgressBar.__init__ (pygimli/utils/utils.py, line 41)]
signature: def __init__(self, its, width=80, sign=':', **kwargs):

Create animated text-based progress bar.

# TODO
# * optional: 'estimated time' instead of 'x of y complete'

Arguments
---------
its : int
    Number of iterations of the process.
width : int
    Width of the ProgressBar, default is 80.
sign : str
    Sign used to fill the bar.

Keyword Args
------------
Forwarded to create the tqdm progressbar instance. See
https://tqdm.github.io/docs/tqdm/

Examples
--------
>>> from pygimli.utils import ProgressBar
>>> pBar = ProgressBar(its=20, width=40, sign='+')
>>> pBar.update(5) # doctest: +ELLIPSIS
[+++++++++++       30%                 ] 6 of 20 complete

[docstring: pygimli.utils.utils.ProgressBar.__call__ (pygimli/utils/utils.py, line 88)]
signature: def __call__(self, it, msg=''):

Update progress.

[docstring: pygimli.utils.utils.ProgressBar.update (pygimli/utils/utils.py, line 92)]
signature: def update(self, iteration, msg=''):

Update by iteration number starting at 0 with optional message.

[docstring: pygimli.utils.utils.ProgressBar._setbar (pygimli/utils/utils.py, line 113)]
signature: def _setbar(self, elapsed_it):

Reset pBar based on current iteration number.

[docstring: pygimli.utils.utils.ProgressBar._amount (pygimli/utils/utils.py, line 118)]
signature: def _amount(self, new_amount):

Calculate amount by which to update the pBar.

[docstring: pygimli.utils.utils.boxprint (pygimli/utils/utils.py, line 131)]
signature: def boxprint(s, width=80, sym='#'):

Print string centered in a box.

Examples
--------
>>> from pygimli.utils import boxprint
>>> boxprint("This is centered in a box.", width=40, sym='+')
++++++++++++++++++++++++++++++++++++++++
+      This is centered in a box.      +
++++++++++++++++++++++++++++++++++++++++

[docstring: pygimli.utils.utils.trimDocString (pygimli/utils/utils.py, line 147)]
signature: def trimDocString(docstring):

Return properly formatted docstring.

From: https://www.python.org/dev/peps/pep-0257/

Examples
--------
>>> from pygimli.utils import trimDocString
>>> docstring = '    This is a string with indentation and whitespace.   '
>>> trimDocString(docstring).replace('with', 'without')
'This is a string without indentation and whitespace.'

[docstring: pygimli.utils.utils.unicodeToAscii (pygimli/utils/utils.py, line 184)]
signature: def unicodeToAscii(text):

TODO DOCUMENTME.

[docstring: pygimli.utils.utils.logDropTol (pygimli/utils/utils.py, line 192)]
signature: def logDropTol(p, dropTol=0.001):

Create logarithmic scaled copy of p.

Examples
--------
>>> from pygimli.utils import logDropTol
>>> x = logDropTol((-10, -1, 0, 1, 100))
>>> print(x.array())
[-4. -3.  0.  3.  5.]

[docstring: pygimli.utils.utils.prettify (pygimli/utils/utils.py, line 212)]
signature: def prettify(value, roundValue=False):

Return prettified string for value .. if possible.

[docstring: pygimli.utils.utils.prettyFloat (pygimli/utils/utils.py, line 238)]
signature: def prettyFloat(value, roundValue=None):

Return prettified string for a float value.

Todo
----
    add number for round to
    add test

[docstring: pygimli.utils.utils.prettyTime (pygimli/utils/utils.py, line 285)]
signature: def prettyTime(t):

Return prettified time in seconds as string. No months, no leap year.

TODO
----
    * weeks (needed)
    * > 1000 years

Args
----
t: float
    Time in seconds, should be > 0

Examples
--------
>>> from pygimli.utils import prettyTime
>>> print(prettyTime(1))
1 s
>>> print(prettyTime(3600*24))
1 day
>>> print(prettyTime(2*3600*24))
2 days
>>> print(prettyTime(365*3600*24))
1 year
>>> print(prettyTime(3600))
1 hour
>>> print(prettyTime(2*3600))
2 hours
>>> print(prettyTime(3660))
1h1m
>>> print(prettyTime(1e-3))
1 ms
>>> print(prettyTime(1e-6))
1 µs
>>> print(prettyTime(1e-9))
1 ns

[docstring: pygimli.utils.utils.niceLogspace (pygimli/utils/utils.py, line 372)]
signature: def niceLogspace(vMin, vMax, nDec=10):

Nice logarithmic space from decade < vMin to decade > vMax.

Parameters
----------
vMin : float
    lower limit need to be > 0
vMax : float
    upper limit need to be >= vMin
nDec : int
    Amount of logarithmic equidistant steps for one decade

Examples
--------
>>> from pygimli.utils import niceLogspace
>>> v1 = niceLogspace(vMin=0.1, vMax=0.1, nDec=1)
>>> print(v1)
[0.1 1. ]
>>> v1 = niceLogspace(vMin=0.09, vMax=0.11, nDec=1)
>>> print(v1)
[0.01 0.1  1.  ]
>>> v1 = niceLogspace(vMin=0.09, vMax=0.11, nDec=10)
>>> print(len(v1))
21
>>> print(v1)
[0.01       0.01258925 0.01584893 0.01995262 0.02511886 0.03162278
 0.03981072 0.05011872 0.06309573 0.07943282 0.1        0.12589254
 0.15848932 0.19952623 0.25118864 0.31622777 0.39810717 0.50118723
 0.63095734 0.79432823 1.        ]

[docstring: pygimli.utils.utils.grange (pygimli/utils/utils.py, line 419)]
signature: def grange(start, end, dx=0, n=0, log=False):

Create array with possible increasing spacing.

Create either array from start step-wise filled with `dx` until end reached
`[start, end]` (like `np.array` with defined end).
Fill the array from `start` to `end` with `n` steps.
`[start, end]` (like `np.linespace`)
Fill the array from `start` to `end` with `n` steps but logarithmic
increasing, `dx` will be ignored.

Attributes
----------
start: float
    First value of the resulting array
end: float
    Last value of the resulting array
dx: float
    Linear step length, n will be ignored
n: int
    Amount of steps
log: bool
    Logarithmic increasing range of length = n from start to end.
    dx will be ignored.

Returns
-------
ret: :gimliapi:`GIMLI::Vector`
    Return resulting array

Examples
--------
>>> from pygimli.utils import grange
>>> v1 = grange(start=0, end=10, dx=3)
>>> v2 = grange(start=0, end=10, n=3)
>>> print(v1)
4 [0.0, 3.0, 6.0, 9.0]
>>> print(v2)
3 [0.0, 5.0, 10.0]

[docstring: pygimli.utils.utils.diff (pygimli/utils/utils.py, line 483)]
signature: def diff(v):

Calculate approximate derivative.

Calculate approximate derivative from v as d = [v_1-v_0, v2-v_1, ...]

Parameters
----------
v : array(N) | pg.PosVector(N)
    Array of double values or positions

Returns
-------
d : [type(v)](N-1) |
    derivative array

Examples
--------
>>> import pygimli as pg
>>> from pygimli.utils import diff
>>> p = pg.PosVector(4)
>>> p[0] = [0.0, 0.0]
>>> p[1] = [0.0, 1.0]
>>> print(diff(p)[0])
RVector3: (0.0, 1.0, 0.0)
>>> print(diff(p)[1])
RVector3: (0.0, -1.0, 0.0)
>>> print(diff(p)[2])
RVector3: (0.0, 0.0, 0.0)
>>> p = pg.Vector(3)
>>> p[0] = 0.0
>>> p[1] = 1.0
>>> p[2] = 2.0
>>> print(diff(p))
2 [1.0, 1.0]

[docstring: pygimli.utils.utils.dist (pygimli/utils/utils.py, line 545)]
signature: def dist(p, c=None):

Calculate the distance for each position in p relative to pos c(x,y,z).

Parameters
----------
p : ndarray(N,2) | ndarray(N,3) | pg.PosVector

    Position array
c : [x,y,z] [None]
    relative origin. default = [0, 0, 0]

Returns
-------
d : ndarray(N)
    Distance array

Examples
--------
>>> import pygimli as pg
>>> from pygimli.utils import dist
>>> import numpy as np
>>> p = pg.PosVector(4)
>>> p[0] = [0.0, 0.0]
>>> p[1] = [0.0, 1.0]
>>> print(dist(p))
[0. 1. 0. 0.]
>>> x = pg.Vector(4, 0)
>>> y = pg.Vector(4, 1)
>>> print(dist(np.array([x, y]).T))
[1. 1. 1. 1.]

[docstring: pygimli.utils.utils.cumDist (pygimli/utils/utils.py, line 592)]
signature: def cumDist(p):

Create the progressive, i.e., cumulative length for a path p.

`d = [0.0, d[0]+ | p[1]-p[0] |, d[1] + | p[2]-p[1] | + ...]`

Attributes
----------
p: ndarray(N,2) | ndarray(N,3) | pg.PosVector
    Position array

Returns
-------
d: ndarray(N)
    Distance array

Examples
--------
>>> import pygimli as pg
>>> from pygimli.utils import cumDist
>>> import numpy as np
>>> p = pg.PosVector(4)
>>> p[0] = [0.0, 0.0]
>>> p[1] = [0.0, 1.0]
>>> p[2] = [0.0, 1.0]
>>> p[3] = [0.0, 0.0]
>>> print(cumDist(p))
[0. 1. 1. 2.]

[docstring: pygimli.utils.utils.cut (pygimli/utils/utils.py, line 625)]
signature: def cut(v, n=2):

Cut array v into n parts.

[docstring: pygimli.utils.utils.randn (pygimli/utils/utils.py, line 633)]
signature: def randn(n, seed=None):

Create n normally distributed random numbers with optional seed.

Parameters
----------
n: long
    length of random numbers array.
seed: int[None]
    Optional seed for random number generator

Returns
-------
r: np.array
    Random numbers.

Examples
--------
>>> import numpy as np
>>> from pygimli.utils import randn
>>> a = randn(5, seed=1337)
>>> b = randn(5)
>>> c = randn(5, seed=1337)
>>> print(np.array_equal(a, b))
False
>>> print(np.array_equal(a, c))
True

[docstring: pygimli.utils.utils.rand (pygimli/utils/utils.py, line 668)]
signature: def rand(n, minVal=0.0, maxVal=1.0, seed=None):

Create RVector of length n with normally distributed random numbers.

[docstring: pygimli.utils.utils.getIndex (pygimli/utils/utils.py, line 675)]
signature: def getIndex(seq, f):

TODO DOCUMENTME.

[docstring: pygimli.utils.utils.filterIndex (pygimli/utils/utils.py, line 692)]
signature: def filterIndex(seq, idx):

TODO DOCUMENTME.

[docstring: pygimli.utils.utils.findNearest (pygimli/utils/utils.py, line 703)]
signature: def findNearest(x, y, xp, yp, radius=-1):

TODO DOCUMENTME.

[docstring: pygimli.utils.utils.unique_everseen (pygimli/utils/utils.py, line 718)]
signature: def unique_everseen(iterable, key=None):

Return iterator of unique elements ever seen with preserving order.

Return iterator of unique elements ever seen with preserving order.

From: https://docs.python.org/3/library/itertools.html#itertools-recipes

Examples
--------
>>> from pygimli.utils import unique_everseen
>>> s1 = 'AAAABBBCCDAABBB'
>>> s2 = 'ABBCcAD'
>>> list(unique_everseen(s1))
['A', 'B', 'C', 'D']
>>> list(unique_everseen(s2, key=str.lower))
['A', 'B', 'C', 'D']

See Also
--------
unique, unique_rows

[docstring: pygimli.utils.utils.unique (pygimli/utils/utils.py, line 763)]
signature: def unique(a):

Return list of unique elements ever seen with preserving order.

Examples
--------
>>> from pygimli.utils import unique
>>> unique((1,1,2,2,3,1))
[1, 2, 3]

See Also
--------
unique_everseen, unique_rows

[docstring: pygimli.utils.utils.uniqueRows (pygimli/utils/utils.py, line 779)]
signature: def uniqueRows(data, precision=2):

Equivalent of Matlabs unique(data, 'rows') with tolerance check.

Additionally returns forward and reverse indices

Examples
--------
>>> from pygimli.utils.utils import uniqueRows
>>> import numpy as np
>>> A = np.array(([1,2,3],[3,2,1],[1,2,3]))
>>> unA, ia, ib = uniqueRows(A)
>>> bool(np.all(A[ia] == unA))
True

[docstring: pygimli.utils.utils.uniqueAndSum (pygimli/utils/utils.py, line 802)]
signature: def uniqueAndSum(indices, to_sum, return_index=False, verbose=False):

Sum double values found by indices in a various number of arrays.

Returns the sorted unique elements of a column_stacked array of indices.
Another column_stacked array is returned with values at the unique
indices, while values at double indices are properly summed.

Parameters
----------
ar : array_like
    Input array. This will be flattened if it is not already 1-D.
to_sum : array_like
    Input array to be summed over axis 0. Other existing axes will be
    broadcasted remain untouched.
return_index : bool, optional
    If True, also return the indices of `ar` (along the specified axis,
    if provided, or in the flattened array) that result in the unique
    array.

Returns
-------
unique : ndarray
    The sorted unique values.
summed_array : ndarray
    The summed array, whereas all values for a specific index is the sum
    over all corresponding nonunique values.
unique_indices : ndarray, optional
    The indices of the first occurrences of the unique values in the
    original array. Only provided if `return_index` is True.

Examples
--------
>>> import numpy as np
>>> from pygimli.utils import uniqueAndSum
>>> idx1 = np.array([0, 0, 1, 1, 2, 2])
>>> idx2 = np.array([0, 0, 1, 2, 3, 3])
>>> # indices at positions 0 and 1 and at positions 5 and 6 are not unique
>>> to_sort = np.column_stack((idx1, idx2))
>>> # its possible to stack more than two array
>>> # you need for example 3 array to find unique node positions in a mesh
>>> values = np.arange(0.1, 0.7, 0.1)
>>> print(values)
[0.1 0.2 0.3 0.4 0.5 0.6]
>>> # some values to be summed together (for example attributes of nodes)
>>> unique_idx, summed_vals = uniqueAndSum(to_sort, values)
>>> print(unique_idx)
[[0 0]
 [1 1]
 [1 2]
 [2 3]]
>>> print(summed_vals)
[0.3 0.3 0.4 1.1]

[docstring: pygimli.utils.utils.filterLinesByCommentStr (pygimli/utils/utils.py, line 894)]
signature: def filterLinesByCommentStr(lines, comment_str='#'):

Filter lines from file.readlines() beginning with symbols in comment.

[docstring: pygimli.utils.utils.Report (pygimli/utils/utils.py, line 905)]
signature: class Report(ScoobyReport):

Report date, time, system, and package version information.

Use ``scooby`` to report date, time, system, and package version
information in any environment, either as html-table or as plain text.

Parameters
----------
additional : {package, str}, default: None
    Package or list of packages to add to output information (must be
    imported beforehand or provided as string).

[docstring: pygimli.utils.utils.Report.__init__ (pygimli/utils/utils.py, line 919)]
signature: def __init__(self, additional=None, **kwargs):

Initialize a scooby.Report instance.
