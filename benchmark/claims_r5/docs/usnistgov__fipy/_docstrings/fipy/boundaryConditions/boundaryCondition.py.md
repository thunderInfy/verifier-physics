# Docstrings from fipy/boundaryConditions/boundaryCondition.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.boundaryConditions.boundaryCondition (fipy/boundaryConditions/boundaryCondition.py, line 1)]
signature: module fipy.boundaryConditions.boundaryCondition

Boundary condition base class

[docstring: fipy.boundaryConditions.boundaryCondition.BoundaryCondition (fipy/boundaryConditions/boundaryCondition.py, line 11)]
signature: class BoundaryCondition(object):

Generic boundary condition base class.

.. attention:: This class is abstract. Always create one of its subclasses.

[docstring: fipy.boundaryConditions.boundaryCondition.BoundaryCondition.__init__ (fipy/boundaryConditions/boundaryCondition.py, line 17)]
signature: def __init__(self, faces, value):

Parameters
----------
faces : :obj:`~fipy.variables.faceVariable.FaceVariable` of :obj:`bool`
    Mask of faces where this condition applies.
value : float
    Value to impose.

[docstring: fipy.boundaryConditions.boundaryCondition.BoundaryCondition._buildMatrix (fipy/boundaryConditions/boundaryCondition.py, line 41)]
signature: def _buildMatrix(self, SparseMatrix, Ncells, MaxFaces, coeff):

Return the effect of this boundary condition on the equation
solution matrices.

`_buildMatrix()` is called by each `Term` of each `Equation`.

A `tuple` of (`LL`, `bb`) is calculated, to be added to the Term's
(**L**, **b**) matrices.

Parameters
----------
SparseMatrix : ~fipy.matrices.sparseMatrix._SparseMatrix
Ncells : int
    Size of matrices
MaxFaces : int
    Maximum number of faces per cell (determines number of
    non-zeros per row of :math:`\mathsf{L}`)
coeff : list
    Contribution due to this face

[docstring: fipy.boundaryConditions.boundaryCondition.BoundaryCondition._getDerivative (fipy/boundaryConditions/boundaryCondition.py, line 63)]
signature: def _getDerivative(self, order):

Return a tuple of the boundary conditions to apply
to the term and to the derivative of the term

[docstring: fipy.boundaryConditions.boundaryCondition.BoundaryCondition._test (fipy/boundaryConditions/boundaryCondition.py, line 78)]
signature: def _test(self):

The `BoundaryCondition` class should raise an error when
invoked with internal faces. Don't use the `BoundaryCondition`
class in this manner. This is merely a test.

>>> from fipy.meshes import Grid1D
>>> mesh = Grid1D(nx = 2)
>>> from fipy.tools import parallelComm
>>> if parallelComm.procID == 0:
...     bc = __BoundaryCondition(mesh.interiorFaces, 0)
... else:
...     raise IndexError("Face list has interior faces")
Traceback (most recent call last):
    ...
IndexError: Face list has interior faces

[docstring: fipy.boundaryConditions.boundaryCondition.__BoundaryCondition (fipy/boundaryConditions/boundaryCondition.py, line 97)]
signature: class __BoundaryCondition(BoundaryCondition):

Dummy subclass for tests
