# Docstrings from fipy/solvers/trilinos/trilinosAztecOOSolver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.trilinos.trilinosAztecOOSolver.TrilinosAztecOOSolver (fipy/solvers/trilinos/trilinosAztecOOSolver.py, line 11)]
signature: class TrilinosAztecOOSolver(TrilinosSolver):

.. attention:: This class is abstract, always create on of its subclasses.
   It provides the code to call all solvers from the Trilinos AztecOO package.

[docstring: fipy.solvers.trilinos.trilinosAztecOOSolver.TrilinosAztecOOSolver._solve_ (fipy/solvers/trilinos/trilinosAztecOOSolver.py, line 39)]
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
