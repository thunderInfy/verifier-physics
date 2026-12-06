# Docstrings from fipy/variables/meshVariable.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.variables.meshVariable.MeshVariable (fipy/variables/meshVariable.py, line 9)]
signature: class MeshVariable(Variable):

Abstract base class for a `Variable` that is defined on a mesh

.. attention:: This class is abstract. Always create one of its subclasses.

[docstring: fipy.variables.meshVariable.MeshVariable.__init__ (fipy/variables/meshVariable.py, line 14)]
signature: def __init__(self, mesh, name='', value=0.0, rank=None, elementshape=None, unit=None, cached=1):

Parameters
----------
mesh : ~fipy.meshes.mesh.Mesh
    the mesh that defines the geometry of this `Variable`
name : str
    the user-readable name of the `Variable`
value : float or array_like
    the initial value
rank : int
    the rank (number of dimensions) of each element of this
    `Variable`. Default: 0
elementshape : :obj:`tuple` of :obj:`int`
    the shape of each element of this variable
    Default: `rank * (mesh.dim,)`
unit : str or ~fipy.tools.dimensions.physicalField.PhysicalUnit
    The physical units of the variable

[docstring: fipy.variables.meshVariable.MeshVariable.constraintMask (fipy/variables/meshVariable.py, line 149)]
signature: def constraintMask(self):

Test that `constraintMask` returns a Variable that updates itself whenever the constraints change.

>>> from fipy import *

>>> m = Grid2D(nx=2, ny=2)
>>> x, y = m.cellCenters
>>> v0 = CellVariable(mesh=m)
>>> v0.constrain(1., where=m.facesLeft)
>>> print(v0.faceValue.constraintMask)
[False False False False False False  True False False  True False False]
>>> print(v0.faceValue)
[ 0.  0.  0.  0.  0.  0.  1.  0.  0.  1.  0.  0.]
>>> v0.constrain(3., where=m.facesRight)
>>> print(v0.faceValue.constraintMask)
[False False False False False False  True False  True  True False  True]
>>> print(v0.faceValue)
[ 0.  0.  0.  0.  0.  0.  1.  0.  3.  1.  0.  3.]
>>> v1 = CellVariable(mesh=m)
>>> v1.constrain(1., where=(x < 1) & (y < 1))
>>> print(v1.constraintMask)
[ True False False False]
>>> print(v1)
[ 1.  0.  0.  0.]
>>> v1.constrain(3., where=(x > 1) & (y > 1))
>>> print(v1.constraintMask)
[ True False False  True]
>>> print(v1)
[ 1.  0.  0.  3.]

[docstring: fipy.variables.meshVariable.MeshVariable._getShapeFromMesh (fipy/variables/meshVariable.py, line 191)]
signature: def _getShapeFromMesh(mesh):

Return the shape of this
:class:`~fipy.variables.meshVariable.MeshVariable` type, given a
particular mesh.

Return `None` if unknown or independent of the mesh.

[docstring: fipy.variables.meshVariable.MeshVariable.shape (fipy/variables/meshVariable.py, line 203)]
signature: def shape(self):

>>> from fipy.meshes import Grid2D
>>> from fipy.variables.cellVariable import CellVariable
>>> mesh = Grid2D(nx=2, ny=3)
>>> var = CellVariable(mesh=mesh)
>>> print(numerix.allequal(var.shape, (6,))) # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(var.arithmeticFaceValue.shape, (17,))) # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(var.grad.shape, (2, 6))) # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(var.faceGrad.shape, (2, 17))) # doctest: +PROCESSOR_0
True

Have to account for zero length arrays

>>> from fipy import Grid1D
>>> m = Grid1D(nx=0)
>>> v = CellVariable(mesh=m, elementshape=(2,))
>>> numerix.allequal((v * 1).shape, (2, 0))
True

[docstring: fipy.variables.meshVariable.MeshVariable._dot (fipy/variables/meshVariable.py, line 231)]
signature: def _dot(a, b, index):

Workhorse method to calculate the scalar product

.. math::

   \mathsf{a} \cdot \mathsf{b}

for all but the last index of `a` and `b`. Both `a` and `b` can be of
arbitrary rank, but at this point, both must be appropriately broadcast
`array` objects.

[docstring: fipy.variables.meshVariable.MeshVariable.__dot (fipy/variables/meshVariable.py, line 252)]
signature: def __dot(A, B, operatorClass):

Workhorse method to return a `_BinaryOperatorVariable` that will
dynamically perform the mesh-element--by--mesh-element (cell-by-cell,
face-by-face, etc.) scalar product

.. math::

   \mathsf{A} \cdot \mathsf{B}

Both `A` and `B` can be of arbitrary rank, but at this point, both must
be appropriately broadcast :class:`~fipy.variables.meshVariable.MeshVariable` objects.

Test for inline bug

>>> from fipy import *
>>> m = Grid2D(nx=2, ny=2)
>>> v = FaceVariable(mesh=m, rank=1, value=m._orientedFaceNormals)

>>> print(len(v.dot(1.).shape))
2
>>> print(numerix.allequal(v.dot(1.).globalValue.shape, (2, 12)))
True
>>> tmp = m._cellDistances * v.dot(1.)
>>> print(numerix.allequal(tmp.globalValue.shape, (2, 12)))
True

The value shouldn't change shape the second time it's
evaluated. The second time is inline and the inline code does
not have the correct shape.

>>> print(numerix.allequal(tmp.globalValue.shape, (2, 12)))
True

More inconsistent shape problems.

>>> m = Grid2D(nx=3, ny=3)
>>> v0 = FaceVariable(mesh=m, rank=1, value=m._orientedFaceNormals)
>>> print(len(v0.dot(m.faceCenters[0]).shape))
2
>>> print(numerix.allequal(v0.dot(m.faceCenters[0]).globalValue.shape, (2, 24)))
True

[docstring: fipy.variables.meshVariable.MeshVariable.dot (fipy/variables/meshVariable.py, line 313)]
signature: def dot(self, other, opShape=None, operatorClass=None):

Return the mesh-element--by--mesh-element (cell-by-cell, face-by-face,
etc.) scalar product

.. math::

   \text{self} \cdot \text{other}

Both `self` and `other` can be of arbitrary rank, and `other` does not
need to be a :class:`~fipy.variables.meshVariable.MeshVariable`.

[docstring: fipy.variables.meshVariable.MeshVariable.rdot (fipy/variables/meshVariable.py, line 332)]
signature: def rdot(self, other, opShape=None, operatorClass=None):

Return the mesh-element--by--mesh-element (cell-by-cell, face-by-face,
etc.) scalar product

.. math::

   \text{other} \cdot \text{self}

Both `self` and `other` can be of arbitrary rank, and `other` does not
need to be a :class:`~fipy.variables.meshVariable.MeshVariable`.

[docstring: fipy.variables.meshVariable.MeshVariable.min (fipy/variables/meshVariable.py, line 382)]
signature: def min(self, axis=None):

>>> from fipy import Grid2D, CellVariable
>>> mesh = Grid2D(nx=5, ny=5)
>>> x, y = mesh.cellCenters
>>> v = CellVariable(mesh=mesh, value=x*y)
>>> print(v.min())
0.25

[docstring: fipy.variables.meshVariable.MeshVariable.std (fipy/variables/meshVariable.py, line 466)]
signature: def std(self, axis=None, **kwargs):

Evaluate standard deviation of all the elements of a :class:`~fipy.variables.meshVariable.MeshVariable`.

Adapted from http://mpitutorial.com/tutorials/mpi-reduce-and-allreduce/

>>> import fipy as fp
>>> mesh = fp.Grid2D(nx=2, ny=2, dx=2., dy=5.)
>>> var = fp.CellVariable(value=(1., 2., 3., 4.), mesh=mesh)
>>> print((var.std()**2).allclose(1.25))
True

[docstring: fipy.variables.meshVariable.MeshVariable._shapeClassAndOther (fipy/variables/meshVariable.py, line 491)]
signature: def _shapeClassAndOther(self, opShape, operatorClass, other):

Determine the shape of the result, the base class of the result, and (if
necessary) a modified form of `other` that is suitable for the
operation.

By default, returns the result of the generic
`Variable._shapeClassAndOther()`, but if that fails, and if each
dimension of `other` is exactly the `Mesh` dimension, do what the user
probably "meant" and project `other` onto the `Mesh`.

>>> from fipy import *
>>> mesh = Grid1D(nx=5)
>>> A = numerix.arange(5)
>>> B = Variable(1.)
>>> import warnings
>>> savedFilters = list(warnings.filters)
>>> warnings.resetwarnings()
>>> warnings.simplefilter("error", UserWarning, append=True)
>>> C = (A * B) * CellVariable(mesh=mesh)
Traceback (most recent call last):
  ...
UserWarning: The expression `(Variable(value=array(1.0)) * [0 1 2 3 4])` has been cast to a constant `CellVariable`
>>> warnings.filters = savedFilters

[docstring: fipy.variables.meshVariable.MeshVariable._axisClass (fipy/variables/meshVariable.py, line 580)]
signature: def _axisClass(self, axis):

if we operate along the mesh elements, then this is no longer a
:class:`~fipy.variables.meshVariable.MeshVariable`, otherwise we
get back a :class:`~fipy.variables.meshVariable.MeshVariable` of
the same class, but lower rank.

[docstring: fipy.variables.meshVariable.MeshVariable.__getstate__ (fipy/variables/meshVariable.py, line 613)]
signature: def __getstate__(self):

Used internally to collect the necessary information to ``pickle`` the
:class:`~fipy.variables.meshVariable.MeshVariable` to persistent storage.

[docstring: fipy.variables.meshVariable._testDot (fipy/variables/meshVariable.py, line 626)]
signature: def _testDot(self):

>>> from fipy import *
>>> mesh = Grid2D(nx=2, ny=3)

>>> s1 = CellVariable(mesh=mesh, value=2)
>>> s2 = CellVariable(mesh=mesh, value=3)

>>> v1 = CellVariable(mesh=mesh, rank=1,
...                   value=numerix.array([2, 3])[..., numerix.newaxis])
>>> v2 = CellVariable(mesh=mesh, rank=1,
...                   value=numerix.array([3, 4])[..., numerix.newaxis])

>>> t21 = CellVariable(mesh=mesh, rank=2,
...                    value=numerix.array([[2, 3],
...                                         [4, 5]])[..., numerix.newaxis])
>>> t22 = CellVariable(mesh=mesh, rank=2,
...                    value=numerix.array([[3, 4],
...                                         [5, 6]])[..., numerix.newaxis])

>>> t31 = CellVariable(mesh=mesh, rank=3,
...                    value=numerix.array([[[3, 4],
...                                         [5, 6]],
...                                        [[5, 6],
...                                         [7, 8]]])[..., numerix.newaxis])
>>> t32 = CellVariable(mesh=mesh, rank=3,
...                    value=numerix.array([[[2, 3],
...                                         [4, 5]],
...                                        [[4, 5],
...                                         [6, 7]]])[..., numerix.newaxis])

[code block removed]

>>> P(v1.dot(v2))
18 (6,)
>>> P(v1.dot(t22))
[21 26] (2, 6)
>>> P(v1.dot(t31))
[[21 26]
 [31 36]] (2, 2, 6)

>>> P(t21.dot(v1))
[13 23] (2, 6)
>>> P(t21.dot(t22))
[[21 26]
 [37 46]] (2, 2, 6)
>>> P(t21.dot(t31))
[[[21 26]
  [31 36]]
<BLANKLINE>
 [[37 46]
  [55 64]]] (2, 2, 2, 6)

>>> P(t31.dot(v1))
[[18 28]
 [28 38]] (2, 2, 6)
>>> P(t31.dot(t21))
[[[22 29]
  [34 45]]
<BLANKLINE>
 [[34 45]
  [46 61]]] (2, 2, 2, 6)
>>> P(t31.dot(t32))
[[[[22 29]
   [36 43]]
<BLANKLINE>
  [[34 45]
   [56 67]]]
<BLANKLINE>
<BLANKLINE>
 [[[34 45]
   [56 67]]
<BLANKLINE>
  [[46 61]
   [76 91]]]] (2, 2, 2, 2, 6)
