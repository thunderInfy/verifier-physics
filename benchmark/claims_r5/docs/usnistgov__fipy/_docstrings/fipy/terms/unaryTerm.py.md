# Docstrings from fipy/terms/unaryTerm.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.terms.unaryTerm._UnaryTerm.__repr__ (fipy/terms/unaryTerm.py, line 24)]
signature: def __repr__(self):

The representation of a `Term` object is given by,

   >>> print(__UnaryTerm(123.456))
   __UnaryTerm(coeff=123.456)

[docstring: fipy.terms.unaryTerm._UnaryTerm._buildAndAddMatrices (fipy/terms/unaryTerm.py, line 43)]
signature: def _buildAndAddMatrices(self, var, SparseMatrix, boundaryConditions=(), dt=None, transientGeomCoeff=None, diffusionGeomCoeff=None, buildExplicitIfOther=False):

Build matrices of constituent Terms and collect them

Only called at top-level by `_prepareLinearSystem()`

Test for ticket:343.

>>> from fipy import *
>>> m = Grid1D(nx=2)
>>> v0 = CellVariable(mesh=m)
>>> v1 = CellVariable(mesh=m)
>>> (TransientTerm(var=v0) - DiffusionTerm(var=v0)).solve(var=v1, dt=1., solver=DummySolver())
>>> DiffusionTerm(var=v0).solve(var=v1, dt=1.0, solver=DummySolver())

[docstring: fipy.terms.unaryTerm._UnaryTerm._test (fipy/terms/unaryTerm.py, line 113)]
signature: def _test(self):

Offset tests

>>> from fipy import *
>>> m = Grid1D(nx=3)
>>> v0 = CellVariable(mesh=m, value=1.)
>>> v1 = CellVariable(mesh=m, value=0.)
>>> eq = TransientTerm(var=v0) & DiffusionTerm(coeff=4., var=v1)
>>> var, matrix, RHSvector = eq._buildAndAddMatrices(var=eq._verifyVar(None), SparseMatrix=DefaultSolver()._matrixClass, dt=1.)
>>> print(var.globalValue)
[ 1.  1.  1.  0.  0.  0.]
>>> print(RHSvector.globalValue)
[ 1.  1.  1.  0.  0.  0.]
>>> print(numerix.allequal(matrix.numpyArray,
...                        [[ 1,  0,  0,  0,  0,  0],
...                         [ 0,  1,  0,  0,  0,  0],
...                         [ 0,  0,  1,  0,  0,  0],
...                         [ 0,  0,  0, -4,  4,  0],
...                         [ 0,  0,  0,  4, -8,  4],
...                         [ 0,  0,  0,  0,  4, -4]]))
True

>>> m = Grid1D(nx=6)
>>> v0 = CellVariable(mesh=m, value=0.)
>>> v1 = CellVariable(mesh=m, value=1.)
>>> eq0 = DiffusionTerm(coeff=1., var=v0)
>>> eq1 = TransientTerm(var=v1) - DiffusionTerm(coeff=3., var=v0) - DiffusionTerm(coeff=4., var=v1)
>>> eq = eq0 & eq1
>>> var, matrix, RHSvector = eq._buildAndAddMatrices(var=eq._verifyVar(None), SparseMatrix=DefaultSolver()._matrixClass, dt=1.)
>>> print(var.globalValue)
[ 0.  0.  0.  0.  0.  0.  1.  1.  1.  1.  1.  1.]
>>> print(RHSvector.globalValue)
[ 0.  0.  0.  0.  0.  0.  1.  1.  1.  1.  1.  1.]
>>> print(numerix.allequal(matrix.numpyArray,
...                        [[-1,  1,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0],
...                         [ 1, -2,  1,  0,  0,  0,  0,  0,  0,  0,  0,  0],
...                         [ 0,  1, -2,  1,  0,  0,  0,  0,  0,  0,  0,  0],
...                         [ 0,  0,  1, -2,  1,  0,  0,  0,  0,  0,  0,  0],
...                         [ 0,  0,  0,  1, -2,  1,  0,  0,  0,  0,  0,  0],
...                         [ 0,  0,  0,  0,  1, -1,  0,  0,  0,  0,  0,  0],
...                         [ 3, -3,  0,  0,  0,  0,  5, -4,  0,  0,  0,  0],
...                         [-3,  6, -3,  0,  0,  0, -4,  9, -4,  0,  0,  0],
...                         [ 0, -3,  6, -3,  0,  0,  0, -4,  9, -4,  0,  0],
...                         [ 0,  0, -3,  6, -3,  0,  0,  0, -4,  9, -4,  0],
...                         [ 0,  0,  0, -3,  6, -3,  0,  0,  0, -4,  9, -4],
...                         [ 0,  0,  0,  0, -3,  3,  0,  0,  0,  0, -4,  5]]))
True

>>> m = Grid1D(nx=3)
>>> v0 = CellVariable(mesh=m, value=0.)
>>> v1 = CellVariable(mesh=m, value=1.)
>>> diffTerm = DiffusionTerm(coeff=1., var=v0)
>>> eq00 = TransientTerm(var=v0) - DiffusionTerm(coeff=1., var=v0)
>>> eq0 = eq00 - DiffusionTerm(coeff=2., var=v1)
>>> eq1 = TransientTerm(var=v1)
>>> eq0.cacheMatrix()
>>> diffTerm.cacheMatrix()
>>> (eq0 & eq1).solve(dt=1.)
>>> print(numerix.allequal(eq0.matrix.numpyArray,
...                        [[ 2, -1,  0,  2, -2,  0],
...                         [-1,  3, -1, -2,  4, -2],
...                         [ 0, -1,  2,  0, -2,  2],
...                         [ 0,  0,  0,  0,  0,  0],
...                         [ 0,  0,  0,  0,  0,  0],
...                         [ 0,  0,  0,  0,  0,  0]]))
True
>>> ## This correctly returns None because we lost the handle to the DiffusionTerm when it's negated.
>>> print(diffTerm.matrix)
None

[docstring: fipy.terms.unaryTerm.__UnaryTerm (fipy/terms/unaryTerm.py, line 186)]
signature: class __UnaryTerm(_UnaryTerm):

Dummy subclass for tests
