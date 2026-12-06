# Docstrings from fipy/boundaryConditions/fixedFlux.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.boundaryConditions.fixedFlux (fipy/boundaryConditions/fixedFlux.py, line 1)]
signature: module fipy.boundaryConditions.fixedFlux

Boundary condition of order 1

[docstring: fipy.boundaryConditions.fixedFlux.FixedFlux (fipy/boundaryConditions/fixedFlux.py, line 13)]
signature: class FixedFlux(BoundaryCondition):

Adds a Neumann contribution to the system of equations.

Implements

.. math::

   \hat{n}\cdot\vec{J}|_\text{faces} = \text{value}

The
contribution, given by `value`, is only added to entries corresponding to
the specified `faces`, and is weighted by the face areas.

[docstring: fipy.boundaryConditions.fixedFlux.FixedFlux.__init__ (fipy/boundaryConditions/fixedFlux.py, line 28)]
signature: def __init__(self, faces, value):

Parameters
----------
faces : :obj:`~fipy.variables.faceVariable.FaceVariable` of :obj:`bool`
    Mask of faces where this condition applies.
value : float
    Value to impose.

[docstring: fipy.boundaryConditions.fixedFlux.FixedFlux._buildMatrix (fipy/boundaryConditions/fixedFlux.py, line 41)]
signature: def _buildMatrix(self, SparseMatrix, Ncells, MaxFaces, coeff):

Leave **L** unchanged and add gradient to **b**

Parameters
----------
SparseMatrix : ~fipy.matrices.sparseMatrix._SparseMatrix
    *unused* (empty matrix)
Ncells : int
    Size of **b** vector
MaxFaces
    *unused*
coeff : list
    *unused*

[docstring: fipy.boundaryConditions.fixedFlux.FixedFlux._test (fipy/boundaryConditions/fixedFlux.py, line 70)]
signature: def _test(self):

The following tests check that `self.contributions` is the same length as
`self.adjacentCellIDs`.

   >>> from fipy import *
   >>> m = Grid1D(nx = 10)
   >>> v = FaceVariable(mesh=m)
   >>> bc = FixedFlux(value=v.globalValue[-1], faces=m.facesRight)
   >>> len(bc.contribution) == len(bc.adjacentCellIDs)
   True
   >>> bc = FixedFlux(value=v, faces=m.facesRight)
   >>> len(bc.contribution) == len(bc.adjacentCellIDs)
   True
