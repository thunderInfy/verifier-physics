# Docstrings from pygimli/core/__init__.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.core (pygimli/core/__init__.py, line 1)]
signature: module pygimli.core

Imports and extensions of the C++ bindings.

[docstring: pygimli.core.nonzero_test (pygimli/core/__init__.py, line 86)]
signature: def nonzero_test(self):

Function to throw a warning if any vector is used as bool vector.

[docstring: pygimli.core.np_round__ (pygimli/core/__init__.py, line 94)]
signature: def np_round__(self, r):

Make numpy.round also work for pg.Vector.

[docstring: pygimli.core._lowerThan_ (pygimli/core/__init__.py, line 124)]
signature: def _lowerThan_(self, v2):

Test whether any vector is lower than another.

Overwrite bvector = v1 < v2 since there is a wrong operator due to the
boost binding generation

[docstring: pygimli.core.__newIndexArrayInit__ (pygimli/core/__init__.py, line 150)]
signature: def __newIndexArrayInit__(self, arr, val=None):

New index array.

[docstring: pygimli.core.__getVal (pygimli/core/__init__.py, line 374)]
signature: def __getVal(self, idx):

Get vector value at index. Hell slow.

[docstring: pygimli.core.__setVal (pygimli/core/__init__.py, line 429)]
signature: def __setVal(self, idx, val):

Index write access (x[i]=y).

[docstring: pygimli.core.Vector3Iter (pygimli/core/__init__.py, line 652)]
signature: class Vector3Iter:

Simple iterator for RVector3/PosVector.

Because it lacks the core function .beginPyIter()

[docstring: pygimli.core.find (pygimli/core/__init__.py, line 757)]
signature: def find(v):

Find a specific entry in vector.

[docstring: pygimli.core.pow (pygimli/core/__init__.py, line 767)]
signature: def pow(v, p):

Power function.

pow(v, int) is misinterpreted as pow(v, rvec(int)), so we need to fix this

[docstring: pygimli.core.abs (pygimli/core/__init__.py, line 798)]
signature: def abs(v):

Create abs in the sense of distance instead of just vanishing the sign.

Create abs in the sense of distance instead of vanishing the sign. Used
to calculate the length of coordinates, or anything that can be interpreted
as coordinate.

Args
----
v: iterable of float, complex, or :gimliapi:`GIMLI::Pos`

Returns
-------
length: iterable or scalar
    Array of lengths.

Examples
--------
>>> import numpy as np
>>> import pygimli as pg
>>> pg.abs([1.0, 1.0, 1.0])
1.7320508075688772
>>> pg.abs(np.array([1.0, 1.0, 1.0]))
1.7320508075688772
>>> pg.abs(np.array([1.0, 1.0]))
1.4142135623730951
>>> pg.abs([[1.0, 1.0, 1.0], [1.0, 1.0, 1.0]])
2 [1.7320508075688772, 1.7320508075688772]
>>> pg.abs(np.array([[1.0, 1.0, 1.0], [1.0, 1.0, 1.0]]))
2 [1.7320508075688772, 1.7320508075688772]
>>> # Note, this will be interpreted as 3 2Dim Pos
>>> pg.abs(np.array([[1.0, 1.0, 1.0], [1.0, 1.0, 1.0]]).T)
3 [1.4142135623730951, 1.4142135623730951, 1.4142135623730951]
>>> pg.abs(pg.PosList([[1.0, 1.0, 1.0], [1.0, 1.0, 1.0]]))
2 [1.7320508075688772, 1.7320508075688772]

[docstring: pygimli.core.toIVector (pygimli/core/__init__.py, line 886)]
signature: def toIVector(v):

Convert an array-like to a pgcore.IVector.

.. deprecated::
    Use a plain NumPy integer array instead.  This function will be
    removed in a future release.

Parameters
----------
v : array-like
    Values to convert.

Returns
-------
pgcore.IVector

[docstring: pygimli.core.asvector (pygimli/core/__init__.py, line 923)]
signature: def asvector(array):

Convert numpy array into vector (not to be used anymore!).

[docstring: pygimli.core.__MP_context__ (pygimli/core/__init__.py, line 941)]
signature: def __MP_context__(method='fork'):

Get multiprocessing context.

Currently only 'fork' is supported on Linux. On Windows and macOS,
multiprocessing is not supported due to the need for pickling
Boost.Python objects (will come in pg-2.0).
In these cases, this function returns None,
and the code falls back to single-threaded execution.

[docstring: pygimli.core.__ModellingBase__createJacobian_mt__ (pygimli/core/__init__.py, line 969)]
signature: def __ModellingBase__createJacobian_mt__(self, model, resp):

Create Jacobian with multi threading. (patch to multiproc.).

[docstring: pygimli.core.__ModellingBase__responses_mt__ (pygimli/core/__init__.py, line 1030)]
signature: def __ModellingBase__responses_mt__(self, models, respos):

Calculate responses for multiple models. (patch to multiproc.).

[docstring: pygimli.core.__getCoords (pygimli/core/__init__.py, line 1130)]
signature: def __getCoords(coord, dim, ent):

Syntactic sugar to find all x-coordinates of a given entity.

[docstring: pygimli.core.x (pygimli/core/__init__.py, line 1159)]
signature: def x(instance):

Syntactic sugar to find all x-coordinates of a given class instance.

Convenience function to return all associated x-coordinates
of a given class instance.

Parameters
----------
instance : DataContainer, Mesh, R3Vector, np.array, list(RVector3)
    Return the associated coordinate positions for given class instance.

Examples
--------
>>> import numpy as np
>>> import pygimli as pg
>>> pg.x([[1.0, 1.0, 1.0]])
1 [1.0]
>>> pg.x([[0, 0], [1, 0]])
2 [0.0, 1.0]

[docstring: pygimli.core.y (pygimli/core/__init__.py, line 1182)]
signature: def y(instance):

Syntactic sugar to find all y-coordinates of a given class instance.

Convenience function to return all associated x-coordinates
of a given class instance.

Parameters
----------
instance : DataContainer, Mesh, R3Vector, np.array, list(RVector3)
    Return the associated coordinate positions for given class instance.

[docstring: pygimli.core.z (pygimli/core/__init__.py, line 1196)]
signature: def z(instance):

Syntactic sugar to find all z-coordinates of a given class instance.

Convenience function to return all associated x-coordinates
of a given class instance.

Parameters
----------
instance : DataContainer, Mesh, R3Vector, np.array, list(RVector3)
    Return the associated coordinate positions for given class instance.

[docstring: pygimli.core.search (pygimli/core/__init__.py, line 1210)]
signature: def search(what):

Utility function to search docstrings for string `what`.
