# Docstrings from fipy/boundaryConditions/fixedValue.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.boundaryConditions.fixedValue (fipy/boundaryConditions/fixedValue.py, line 1)]
signature: module fipy.boundaryConditions.fixedValue

Boundary condition of order 0

[docstring: fipy.boundaryConditions.fixedValue.FixedValue (fipy/boundaryConditions/fixedValue.py, line 18)]
signature: class FixedValue(BoundaryCondition):

Adds a Dirichlet contribution to the system of equations.

Implements

.. math::

   \phi|_\text{faces} = \text{value}

The contributions are given by
:math:`-\mathtt{value}\times G_{\text{face}}`
for the RHS vector and :math:`G_{\text{face}}` for
the coefficient matrix. The parameter :math:`G_{\text{face}}` represents the
term's geometric coefficient, which depends on the type of term and the mesh
geometry.

Contributions are only added to entries corresponding to the
specified faces.

[docstring: fipy.boundaryConditions.fixedValue.FixedValue._buildMatrix (fipy/boundaryConditions/fixedValue.py, line 39)]
signature: def _buildMatrix(self, SparseMatrix, Ncells, MaxFaces, coeff):

Set boundary equal to value.

A `tuple` of (`LL`, `bb`) is calculated, to be added to the
Term's (:math:`\mathsf{L}`, :math:`\mathsf{b}`) matrices.

Parameters
----------
SparseMatrix : ~fipy.matrices.sparseMatrix._SparseMatrix
Ncells : int
    Size of matrices
MaxFaces : int
    Maximum number of faces per cell (determines number of
    non-zeros per row of :math:`\mathsf{L}`)
coeff : list
    Contribution to adjacent cell diagonal and
    :math:`\mathsf{b}` vector by this exterior face
