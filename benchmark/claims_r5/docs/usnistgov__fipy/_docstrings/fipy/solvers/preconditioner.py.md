# Docstrings from fipy/solvers/preconditioner.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.preconditioner.Preconditioner (fipy/solvers/preconditioner.py, line 7)]
signature: class Preconditioner(object):

Base class for solver preconditioners.

.. attention:: This class is abstract. Always create one of its subclasses.

[docstring: fipy.solvers.preconditioner.SolverModifyingPreconditioner (fipy/solvers/preconditioner.py, line 16)]
signature: class SolverModifyingPreconditioner(Preconditioner):

Base class for preconditioners that modify a :class:`~fipy.solvers.solver.Solver`.
    

[docstring: fipy.solvers.preconditioner.SolverModifyingPreconditioner._applyToSolver (fipy/solvers/preconditioner.py, line 20)]
signature: def _applyToSolver(self, solver, matrix):

Modify `solver` to apply preconditioning to `matrix`.

Parameters
----------
solver
    The solver to modify with preconditioner.
matrix
    The matrix the preconditioner applies to.

Returns
-------
None

[docstring: fipy.solvers.preconditioner.MatrixModifyingPreconditioner (fipy/solvers/preconditioner.py, line 37)]
signature: class MatrixModifyingPreconditioner(Preconditioner):

Base class for preconditioners that modify a :class:`~fipy.matrices.sparseMatrix._SparseMatrix`.
    

[docstring: fipy.solvers.preconditioner.MatrixModifyingPreconditioner._applyToMatrix (fipy/solvers/preconditioner.py, line 41)]
signature: def _applyToMatrix(self, matrix):

Create a preconditioner for `matrix`.

Returns
-------
preconditioner : object
    Preconditioning object appropriate for this solver suite.
matrix : :class:`~fipy.matrices.sparseMatrix._SparseMatrix`
    Matrix, possibly restructured to facilitate applying
    preconditioner.
