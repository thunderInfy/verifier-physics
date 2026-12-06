# Docstrings from fipy/solvers/trilinos/trilinosSolver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.trilinos.trilinosSolver.TrilinosSolver (fipy/solvers/trilinos/trilinosSolver.py, line 10)]
signature: class TrilinosSolver(Solver):

.. attention:: This class is abstract. Always create one of its subclasses.

[docstring: fipy.solvers.trilinos.trilinosSolver.TrilinosSolver._Lxb (fipy/solvers/trilinos/trilinosSolver.py, line 85)]
signature: def _Lxb(self):

Matrix, solution vector, and right-hand side vector

Returns
-------
L : Epetra.CrsMatrix
    Sparse matrix
x : Epetra.Vector
    Solution variable as non-ghosted vector
b : Epetra.Vector
    Right-hand side as non-ghosted vector

[docstring: fipy.solvers.trilinos.trilinosSolver.TrilinosSolver._scatterGhosts (fipy/solvers/trilinos/trilinosSolver.py, line 108)]
signature: def _scatterGhosts(self, x):

Distribute ghost values (if any) across processes
        
