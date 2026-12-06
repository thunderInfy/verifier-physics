# Docstrings from pygimli/core/base.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.core.base (pygimli/core/base.py, line 1)]
signature: module pygimli.core.base

Misc stuff also needed for core imports and monkey patching

[docstring: pygimli.core.base.isInt (pygimli/core/base.py, line 9)]
signature: def isInt(v, val=None):

Check if v is int , i.e. int, np.int32, np.int64.

Examples
--------
>>> import pygimli as pg
>>> print(pg.isInt(0))
True
>>> print(pg.isInt(np.int32(1)))
True
>>> print(pg.isInt(1.0))
False

[docstring: pygimli.core.base.isScalar (pygimli/core/base.py, line 26)]
signature: def isScalar(v, val=None):

Check if v is scalar, i.e. int, float or complex.

Optional compare with val.

Examples
--------
>>> import pygimli as pg
>>> print(pg.isScalar(0))
True
>>> print(pg.isScalar(1.0))
True
>>> print(pg.isScalar(1.0, 0.0))
False
>>> print(pg.isScalar(1.0, 1.0))
True
>>> print(pg.isScalar(1+1j))
True
>>> print(pg.isScalar([0.0, 1.0]))
False

[docstring: pygimli.core.base.isIterable (pygimli/core/base.py, line 53)]
signature: def isIterable(v, N=None):

Check if `v` is iterable with optional size `N`.

Examples
--------
>>> import pygimli as pg
>>> import numpy as np
>>> print(pg.isIterable([0, 1]))
True
>>> print(pg.isIterable([pg.Vector(5), pg.Vector(2)], N=2))
True

[docstring: pygimli.core.base.isArray (pygimli/core/base.py, line 71)]
signature: def isArray(v, N=None):

Check if `v` is a 1D array or a vector, with optional size `N`.

Examples
--------
>>> import pygimli as pg
>>> import numpy as np
>>> print(pg.isArray([0, 1]))
True
>>> print(pg.isArray(np.ones(5)))
True
>>> print(pg.isArray(pg.Vector(5)))
True
>>> print(pg.isArray(pg.Vector(5), N=5))
True
>>> print(pg.isArray(pg.Vector(5), N=2))
False
>>> print(pg.isArray('foo'))
False

[docstring: pygimli.core.base.isComplex (pygimli/core/base.py, line 101)]
signature: def isComplex(vals):

Check numpy or pg.Vector if have complex data type

[docstring: pygimli.core.base.isPos (pygimli/core/base.py, line 110)]
signature: def isPos(v):

Check if v is an array of size(3), [x,y,z], or pg.Pos.

Examples
--------
>>> import pygimli as pg
>>> print(pg.isPos([0.0, 0.0, 1.]))
True
>>> print(pg.isPos(pg.Pos(0.0, 0.0, 0.0)))
True
>>> print(pg.isPos(np.ones(3)))
True
>>> print(pg.isPos(np.ones(4)))
False

[docstring: pygimli.core.base.isR3Array (pygimli/core/base.py, line 127)]
signature: def isR3Array(v, N=None):

Check if v is an array of size(N,3), a R3Vector or a list of pg.Pos.

Examples
--------
>>> import pygimli as pg
>>> print(pg.isR3Array([[0.0, 0.0, 1.], [1.0, 0.0, 1.]]))
True
>>> print(pg.isR3Array(np.ones((33, 3)), N=33))
True
>>> print(pg.isR3Array(pg.meshtools.createGrid(2,2).positions()))
True

[docstring: pygimli.core.base.isMatrix (pygimli/core/base.py, line 149)]
signature: def isMatrix(v, shape=None):

Check is v has ndim=2 or is comparable list
