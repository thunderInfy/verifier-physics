# Docstrings from fipy/solvers/trilinos/linearLUSolver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.trilinos.linearLUSolver.LinearLUSolver (fipy/solvers/trilinos/linearLUSolver.py, line 12)]
signature: class LinearLUSolver(TrilinosSolver):

Interface to the Amesos KLU solver in :ref:`TRILINOS`.

KLU is a direct, serial :term:`LU` solver.

[docstring: fipy.solvers.trilinos.linearLUSolver.LinearLUSolver.__init__ (fipy/solvers/trilinos/linearLUSolver.py, line 19)]
signature: def __init__(self, tolerance='default', criterion='default', precon=None, iterations=10):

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

[docstring: fipy.solvers.trilinos.linearLUSolver.LinearLUSolver._solve_ (fipy/solvers/trilinos/linearLUSolver.py, line 59)]
signature: def _solve_(self, L, x, b):

Solve system of equations posed for PyTrilinos

Parameters
----------
L : Epetra.CrsMatrix
    Sparse matrix
x : Epetra.Vector
    Solution variable as non-ghosted vector
b : Epetra.Vector
    Right-hand side as non-ghosted vector

Returns
-------
x : Epetra.Vector
    Solution variable as non-ghosted vector
