# Docstrings from fipy/solvers/petsc/petscKrylovSolver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.petsc.petscKrylovSolver.PETScKrylovSolver (fipy/solvers/petsc/petscKrylovSolver.py, line 14)]
signature: class PETScKrylovSolver(PETScSolver):

.. attention:: This class is abstract, always create one of its subclasses.
   It provides the code to call all Krylov solvers from the PETSc package.

[docstring: fipy.solvers.petsc.petscKrylovSolver.PETScKrylovSolver.__init__ (fipy/solvers/petsc/petscKrylovSolver.py, line 24)]
signature: def __init__(self, tolerance='default', absolute_tolerance=None, divergence_tolerance=None, criterion='default', iterations='default', precon='default'):

Parameters
----------
tolerance : float
    Required relative error tolerance.
absolute_tolerance : float
    Required absolute error tolerance.
divergence_tolerance : float
    Required divergence error tolerance.
criterion : {'default', 'unscaled', 'RHS', 'matrix', 'initial', 'preconditioned', 'natural', 'legacy'}
    Interpretation of ``tolerance``.
    See :ref:`CONVERGENCE` for more information.
iterations : int
    Maximum number of iterative steps to perform.
precon : ~fipy.solvers.petsc.preconditioners.petscPreconditioner.PETScPreconditioner or str, optional
    Preconditioner to apply to the matrix.  A value of None means
    to perform an unpreconditioned solve.  While, for consistency
    with other solver suites, :term:`FiPy` does implement some
    preconditioner objects for PETSc, you can also simply pass one
    of the `PCType strings`_.  (default:
    :class:`~fipy.solvers.petsc.preconditioners.defaultPreconditioner.DefaultPreconditioner`).

    .. _PCType strings: https://www.mcs.anl.gov/petsc/petsc-current/docs/manualpages/PC/PCType.html

[docstring: fipy.solvers.petsc.petscKrylovSolver.PETScKrylovSolver._convergenceTest (fipy/solvers/petsc/petscKrylovSolver.py, line 64)]
signature: def _convergenceTest(self, ksp, its, rnorm, scale):

Replace `KSPConvergedDefault()` with custom normalization

Modeled on
`KSPConvergedDefault() <https://gitlab.com/petsc/petsc/-/blob/main/src/ksp/ksp/interface/iterativ.c#L1512>`_.
Simplistically, converged if `rnorm <= rtol * scale`.

It would be much nicer (and less expensive) if they would just let
you specify how to calculate `rnorm0`!
`KSPConvergedDefaultSetUIRNorm()` isn't exposed to petsc4py, and it
wouldn't help with "unscaled" or "matrix".

Parameters
----------
ksp : ~petsc4py.PETSc.KSP
    Krylov solver object.
its : int
    Number of iterations performed.
rnorm : float
    Norm of the residual to test.
scale : float
    How to interpret magnitude of tolerance.

Returns
-------
bool
    Whether solution is converged.

[docstring: fipy.solvers.petsc.petscKrylovSolver.PETScKrylovSolver._solve_ (fipy/solvers/petsc/petscKrylovSolver.py, line 156)]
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
