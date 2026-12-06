# Docstrings from fipy/terms/abstractDiffusionTerm.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._isotropicOrthogonalCoeff (fipy/terms/abstractDiffusionTerm.py, line 113)]
signature: def _isotropicOrthogonalCoeff(self, coeff, mesh):

Geometric coefficient for isotropic diffusion on orthogonal mesh

Parameters
----------
coeff : array_like
    Diffusion coefficient.
mesh : ~fipy.meshes.mesh.Mesh
    Geometry and topology.

Returns
-------
~fipy.variables.faceVariable.FaceVariable
    Contribution to the matrix, consisting of a rank-1 vector at
    each face, composed of the normal contribution.

Notes
-----
.. math::

   \left(\Gamma_0 \frac{A_f}{d_{AP}}\right)^T

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._anisotropicOrNonorthogonalCoeff (fipy/terms/abstractDiffusionTerm.py, line 143)]
signature: def _anisotropicOrNonorthogonalCoeff(self, coeff, mesh, anisotropicRank):

Geometric coefficient for anisotropic diffusion or non-orthogonal mesh

Parameters
----------
coeff : array_like
    Diffusion coefficient.
mesh : ~fipy.meshes.mesh.Mesh
    Geometry and topology.
anisotropicRank : int
    ???

Returns
-------
~fipy.variables.faceVariable.FaceVariable
    Contribution to the matrix, consisting of a rank-1 vector at
    each face, composed of the normal contribution and the
    tangential contribution(s).

Notes
-----
.. math::

   \hat{n}\cdot\Gamma_0\cdot\mathsf{R} A_f

where :math:`\mathsf{R}` is the rotation tensor.  The normal
component of the rotation tensor is scaled by the cell distances.

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._calcGeomCoeff (fipy/terms/abstractDiffusionTerm.py, line 185)]
signature: def _calcGeomCoeff(self, var):

Geometric coefficient

Combination of diffusion coefficient and geometric factor.

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    Solution variable.

Returns
-------
~fipy.variables.faceVariable.FaceVariable
    Contribution to the matrix, consisting of a rank-1 vector at
    each face, composed of the normal contribution and (for
    nonorthogonal meshes or anisotropic diffusion) the tangential
    contribution(s).

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._constrainValue (fipy/terms/abstractDiffusionTerm.py, line 268)]
signature: def _constrainValue(self, var):

Determine value constraint contributions to matrix and RHS

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    Constrained solution variable

Returns
-------
L : ~fipy.matrices.sparseMatrix.SparseMatrix
    The :math:`N \times N` sparse matrix contribution.
b : array_like
    The length-N right-hand-side vector contribution.

Notes
-----
For the variable :math:`\phi`, with its value constrained to
:math:`\phi\rvert_{\partial\Omega_V} = V` on boundary faces
:math:`\partial\Omega_V`, determines the matrix contribution

.. math::

     \begin{align}
        \mathsf{L} &= -\nabla\cdot\left(\frac{\Gamma}{d_{fP}}\hat{n}\right)_{f\in\partial\Omega_V} V_P
        \\
        &\approx -\sum_{f\in\partial\Omega_V}(\frac{\Gamma}{d_{fP}}\hat{n}\cdot\hat{n})_f A_f
     \end{align}

and the right-hand-side vector contribution

.. math::

     \begin{align}
        \mathbf{b} &= -\nabla\cdot\left(\frac{\Gamma V}{d_{fP}}\hat{n}\right)_{f\in\partial\Omega_V} V_P
        \\
        &\approx -\sum_{f\in\partial\Omega_V}(\frac{\Gamma V}{d_{fP}}\hat{n}\cdot\hat{n})_f A_f
     \end{align}

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._constrainGradient (fipy/terms/abstractDiffusionTerm.py, line 331)]
signature: def _constrainGradient(self, var):

Determine gradient constraint contributions to matrix and RHS

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    Constrained solution variable of N cells.

Returns
-------
L : ~fipy.matrices.sparseMatrix.SparseMatrix
    The :math:`N \times N` sparse matrix contribution.
b : array_like
    The length-N right-hand-side vector contribution

Notes
-----
For the variable :math:`\phi`, with its gradient constrained to
:math:`\nabla\phi\rvert_{\partial\Omega_G} = \vec{G}` on boundary
faces :math:`\partial\Omega_G`, determines the matrix contribution

.. math::

     \begin{align}
        \mathsf{L} &= \mathsf{0}
     \end{align}

and the right-hand-side vector contribution

.. math::

     \begin{align}
         \mathbf{b} &= -\nabla\cdot\left(\Gamma\vec{G}\right)_{f\in\partial\Omega_G} V_P
         \\
         &\approx -\sum_{f\in\partial\Omega_G}(\Gamma\vec{G}\cdot\hat{n})_f A_f
     \end{align}

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._calcConstraints (fipy/terms/abstractDiffusionTerm.py, line 388)]
signature: def _calcConstraints(self, var):

Determine contributions to matrix and RHS due to constraints on `var`

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    The constrained variable

Returns
-------
None

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._buildMatrix (fipy/terms/abstractDiffusionTerm.py, line 411)]
signature: def _buildMatrix(self, var, SparseMatrix, boundaryConditions=(), dt=None, transientGeomCoeff=None, diffusionGeomCoeff=None):

Test to ensure that a changing coefficient influences the boundary conditions.

>>> from fipy import *
>>> m = Grid2D(nx=2, ny=2)
>>> v = CellVariable(mesh=m)
>>> c0 = Variable(1.)
>>> v.constrain(c0, where=m.facesLeft)

Diffusion will only be in the y-direction

>>> coeff = Variable([[0., 0.], [0., 1.]])
>>> eq = DiffusionTerm(coeff)
>>> eq.solve(v, solver=DummySolver())
>>> print(v)
[ 0.  0.  0.  0.]

Change the coefficient.

>>> coeff[0, 0] = 1.
>>> eq.solve(v)
>>> print(v)
[ 1.  1.  1.  1.]

Change the constraints.

>>> c0.setValue(2.)
>>> v.constrain(3., where=m.facesRight)
>>> print(v.faceValue.constraintMask)
[False False False False False False  True False  True  True False  True]
>>> eq.solve(v)
>>> print(v)
[ 2.25  2.75  2.25  2.75]

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._calcCoeffDict (fipy/terms/abstractDiffusionTerm.py, line 475)]
signature: def _calcCoeffDict(self, var):

Matrix contributions to cells on either side of face

Returns
-------
dict
    .. table:: Stencil contributions
       :widths: auto

       ==============  ============
             key           value
       ==============  ============
       `cell1diag`     `-geomCoeff`
       `cell1offdiag`  `geomCoeff`
       `cell2offdiag`  `geomCoeff`
       `cell2diag`     `-geomCoeff`
       ==============  ============

Notes
-----
For 2nd-order diffusion, if the diffusion coefficient is
anisotropic or the mesh is nonorthogonal, also sets
:prop:`~fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm.anisotropySource`.

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._higherOrderBuildMatrix (fipy/terms/abstractDiffusionTerm.py, line 521)]
signature: def _higherOrderBuildMatrix(self, var, SparseMatrix, boundaryConditions=(), dt=None, transientGeomCoeff=None, diffusionGeomCoeff=None):

Recursively build matrix and RHS vector

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    Solution variable of N cells.
SparseMatrix : class
    ~fipy.matrices.sparseMatrix.SparseMatrix class to build into.
boundaryConditions : tuple of ~fipy.boundaryConditions.boundaryCondition.BoundaryCondition
    Old-style (pre-contraint) boundary conditions to apply.
dt : float
    Time step.
transientGeomCoeff : ~fipy.variables.cellVariable.CellVariable
    Unused.
diffusionGeomCoeff : ~fipy.variables.faceVariable.FaceVariable
    Unused.

Returns
-------
var : ~fipy.variables.cellVariable.CellVariable
    Solution variable of N cells.
    Why pass in `var` and then pass it back out?
L : ~fipy.matrices.sparseMatrix.SparseMatrix
    The :math:`N \times N` sparse matrix from this and all lower-order
    contributions.
b : array_like
    The length-N right-hand-side vector from this and all
    lower-order contributions.

Notes
-----
Given an :math:`O^{th}`-order diffusion term

.. math::

     \nabla\cdot\{\Gamma_2 \nabla [\nabla\cdot(\Gamma_4 \nabla \cdots \{ \Gamma_O \nabla \phi \})]\}

recursively determines the matrix

.. math::

     \mathsf{L} = \mathsf{L}_O \mathsf{L}_{O-2} \frac{1}{V_P} \mathsf{I}

and the right-hand-side vector

.. math::

     \mathbf{b} = \mathbf{b}_O + \mathsf{L}_O \mathbf{b}_{O-2} \frac{1}{V_P}

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._secondOrderBuildMatrix (fipy/terms/abstractDiffusionTerm.py, line 611)]
signature: def _secondOrderBuildMatrix(self, var, SparseMatrix, boundaryConditions=(), dt=None, transientGeomCoeff=None, diffusionGeomCoeff=None):

Build the 2nd-order matrix and RHS vector

.. math::

   \nabla\cdot(\Gamma_0 \nabla \phi)

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    Solution variable of N cells.
SparseMatrix : class
    ~fipy.matrices.sparseMatrix.SparseMatrix class to build into.
boundaryConditions : tuple of ~fipy.boundaryConditions.boundaryCondition.BoundaryCondition
    Old-style (pre-contraint) boundary conditions to apply.
dt : float
    Time step.
transientGeomCoeff : ~fipy.variables.cellVariable.CellVariable
    Unused.
diffusionGeomCoeff : ~fipy.variables.faceVariable.FaceVariable
    Unused.

Returns
-------
var : ~fipy.variables.cellVariable.CellVariable
    Solution variable of N cells.
    Why pass in `var` and then pass it back out?
L : ~fipy.matrices.sparseMatrix.SparseMatrix
    The :math:`N \times N` sparse matrix from this second-order contribution.
b : array_like
    Right-hand-side vector from this second-order contribution.

Notes
-----
Given a 2nd-order diffusion term

.. math::

     \nabla\cdot(\Gamma_0 \nabla \phi)

determines the matrix

.. math::

     \mathsf{L} = \mathsf{L}_2

and the right-hand-side vector

.. math::

     \mathbf{b} = \mathbf{b}_2

[docstring: fipy.terms.abstractDiffusionTerm._AbstractDiffusionTerm._zerothOrderBuildMatrix (fipy/terms/abstractDiffusionTerm.py, line 694)]
signature: def _zerothOrderBuildMatrix(self, var, SparseMatrix, boundaryConditions=(), dt=None, transientGeomCoeff=None, diffusionGeomCoeff=None):

Recursively build the 0th-order matrix and RHS vector

The purpose of diffusion order 0 is to enable recursive
construction of higher-order diffusion terms.

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    Solution variable of N cells.
SparseMatrix : class
    ~fipy.matrices.sparseMatrix.SparseMatrix class to build into.
boundaryConditions : tuple of ~fipy.boundaryConditions.boundaryCondition.BoundaryCondition
    Unused.
dt : float
    Unused.
transientGeomCoeff : ~fipy.variables.cellVariable.CellVariable
    Unused.
diffusionGeomCoeff : ~fipy.variables.faceVariable.FaceVariable
    Unused.

Returns
-------
var : ~fipy.variables.cellVariable.CellVariable
    Solution variable of N cells.
    Why pass in `var` and then pass it back out?
L : ~fipy.matrices.sparseMatrix.SparseMatrix
    The :math:`N \times N` sparse matrix from this zeroth-order contribution.
b : array_like
    Right-hand-side vector from this zeroth-order contribution.

Notes
-----
Given a 0th-order diffusion term

.. math::

     \phi

determines the matrix

.. math::

     \mathsf{L} = V_P \mathsf{I}

and the right-hand-side vector

.. math::

     \mathbf{b} = \mathbf{0}
