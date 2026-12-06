# Docstrings from fipy/solvers/petsc/linearLUSolver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.petsc.linearLUSolver.LinearLUSolver (fipy/solvers/petsc/linearLUSolver.py, line 11)]
signature: class LinearLUSolver(PETScSolver):

Interface to the :term:`LU` preconditioner in :ref:`PETSC`.

A direct solve is performed.

[docstring: fipy.solvers.petsc.linearLUSolver.LinearLUSolver.__init__ (fipy/solvers/petsc/linearLUSolver.py, line 18)]
signature: def __init__(self, tolerance='default', criterion='default', iterations=10, precon=None):

Parameters
----------
tolerance : float
    Required error tolerance.
criterion : {'default', 'unscaled', 'RHS', 'matrix', 'initial', 'legacy'}
    Interpretation of ``tolerance``.
    See :ref:`CONVERGENCE` for more information.
iterations : int
    Maximum number of iterative steps to perform.
precon
    *ignored*

[docstring: fipy.solvers.petsc.linearLUSolver.LinearLUSolver._solve_ (fipy/solvers/petsc/linearLUSolver.py, line 53)]
signature: def _solve_(self, L, x, b):

Solve system of equations posed for PETSc

Parameters
----------
L : PETSc.Mat
    Sparse matrix
x : PETSc.Vec
    Solution variable as ghosted vector
b : PETSc.Vec
    Right-hand side as ghosted vector

Returns
-------
x : PETSc.Vec
    Solution variable as ghosted vector
