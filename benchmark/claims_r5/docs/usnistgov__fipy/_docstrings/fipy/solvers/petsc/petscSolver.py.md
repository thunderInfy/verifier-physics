# Docstrings from fipy/solvers/petsc/petscSolver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.petsc.petscSolver.PETScSolver (fipy/solvers/petsc/petscSolver.py, line 9)]
signature: class PETScSolver(Solver):

.. attention:: This class is abstract. Always create one of its subclasses.

[docstring: fipy.solvers.petsc.petscSolver.PETScSolver._Lxb (fipy/solvers/petsc/petscSolver.py, line 53)]
signature: def _Lxb(self):

Matrix, solution vector, and right-hand side vector

Returns
-------
L : PETSc.Mat
    Sparse matrix
x : PETSc.Vec
    Solution variable as ghosted vector
b : PETSc.Vec
    Right-hand side as ghosted vector

[docstring: fipy.solvers.petsc.petscSolver.PETScSolver._scatterGhosts (fipy/solvers/petsc/petscSolver.py, line 78)]
signature: def _scatterGhosts(self, x):

Distribute ghost values (if any) across processes
        
