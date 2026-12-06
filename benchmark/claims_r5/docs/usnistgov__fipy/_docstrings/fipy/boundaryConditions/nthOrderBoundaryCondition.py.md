# Docstrings from fipy/boundaryConditions/nthOrderBoundaryCondition.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.boundaryConditions.nthOrderBoundaryCondition (fipy/boundaryConditions/nthOrderBoundaryCondition.py, line 1)]
signature: module fipy.boundaryConditions.nthOrderBoundaryCondition

Boundary condition of specified derivative order

[docstring: fipy.boundaryConditions.nthOrderBoundaryCondition.NthOrderBoundaryCondition (fipy/boundaryConditions/nthOrderBoundaryCondition.py, line 13)]
signature: class NthOrderBoundaryCondition(BoundaryCondition):

Adds an appropriate contribution to the system of equations

Implements

.. math::

   \hat{n}\cdot\nabla^\text{order} \phi |_\text{faces} = \text{value}

This boundary condition is generally used in conjunction with a
`ImplicitDiffusionTerm` that has multiple coefficients.  It does not
have any direct effect on the solution matrices, but its derivatives
do.

[docstring: fipy.boundaryConditions.nthOrderBoundaryCondition.NthOrderBoundaryCondition.__init__ (fipy/boundaryConditions/nthOrderBoundaryCondition.py, line 28)]
signature: def __init__(self, faces, value, order):

Creates an `NthOrderBoundaryCondition`.

Parameters
----------
faces : :obj:`~fipy.variables.faceVariable.FaceVariable` of :obj:`bool`
    Mask of faces where this condition applies.
value : float
    Value to impose.
order : int
    Order of the boundary condition. An `order` of `0`
    corresponds to a `FixedValue` and an `order` of `1` corresponds to
    a `FixedFlux`. Even and odd orders behave like `FixedValue` and `FixedFlux` objects,
    respectively, but apply to higher order terms.

[docstring: fipy.boundaryConditions.nthOrderBoundaryCondition.NthOrderBoundaryCondition._buildMatrix (fipy/boundaryConditions/nthOrderBoundaryCondition.py, line 48)]
signature: def _buildMatrix(self, SparseMatrix, Ncells, MaxFaces, coeff):

Leave **L** and **b** unchanged

Parameters
----------
SparseMatrix
    *unused*
Ncells
    *unused*
MaxFaces
    *unused*
coeff
    *unused*
