# Docstrings from fipy/solvers/petsc/preconditioners/defaultPreconditioner.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.petsc.preconditioners.defaultPreconditioner.DefaultPreconditioner (fipy/solvers/petsc/preconditioners/defaultPreconditioner.py, line 7)]
signature: class DefaultPreconditioner(PETScPreconditioner):

Apply PETSc's default preconditioning to :class:`~fipy.solvers.petsc.petscSolver.PETScSolver`.

"The default preconditioner for sparse matrices is `PCILU` or `PCICC` with
0 fill on one process and block Jacobi (`PCBJACOBI`) with `PCILU` or `PCICC`
in parallel." [#PETSc_Default_Preconditioner]_

.. [#PETSc_Default_Preconditioner] https://petsc.org/main/manualpages/PC/PCCreate/#note

[docstring: fipy.solvers.petsc.preconditioners.defaultPreconditioner.DefaultPreconditioner._applyToSolver (fipy/solvers/petsc/preconditioners/defaultPreconditioner.py, line 19)]
signature: def _applyToSolver(self, solver, matrix):

Leave solver alone.
        
