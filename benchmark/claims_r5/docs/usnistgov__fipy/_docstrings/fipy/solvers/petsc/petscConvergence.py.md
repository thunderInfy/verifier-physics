# Docstrings from fipy/solvers/petsc/petscConvergence.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.petsc.petscConvergence.KSP_AbsoluteToleranceConvergence (fipy/solvers/petsc/petscConvergence.py, line 24)]
signature: class KSP_AbsoluteToleranceConvergence(AbsoluteToleranceConvergence):

Residual 2-norm less than abstol

[docstring: fipy.solvers.petsc.petscConvergence.KSP_RelativeToleranceConvergence (fipy/solvers/petsc/petscConvergence.py, line 30)]
signature: class KSP_RelativeToleranceConvergence(RelativeToleranceConvergence):

Residual 2-norm decreased by a factor of `rtol`, from 2-norm of right
hand side.

[docstring: fipy.solvers.petsc.petscConvergence.KSP_IterationConvergence (fipy/solvers/petsc/petscConvergence.py, line 54)]
signature: class KSP_IterationConvergence(IterationConvergence):

Used by the `KSPPREONLY` solver after the single iteration of the
preconditioner is applied.  Also used when the `KSPConvergedSkip()`
convergence test routine is set in `KSP`.

[docstring: fipy.solvers.petsc.petscConvergence.KSP_IteratingConvergence (fipy/solvers/petsc/petscConvergence.py, line 68)]
signature: class KSP_IteratingConvergence(IteratingConvergence):

This flag is returned if you call `KSPGetConvergedReason()` while the
`KSPSolve()` is still running.

[docstring: fipy.solvers.petsc.petscConvergence.KSP_IterationDivergence (fipy/solvers/petsc/petscConvergence.py, line 77)]
signature: class KSP_IterationDivergence(IterationDivergence):

Ran out of iterations before any convergence criteria was reached

[docstring: fipy.solvers.petsc.petscConvergence.KSP_ToleranceDivergence (fipy/solvers/petsc/petscConvergence.py, line 88)]
signature: class KSP_ToleranceDivergence(ToleranceDivergence):

Residual norm increased by a factor of `divtol`.
    

[docstring: fipy.solvers.petsc.petscConvergence.KSP_BreakdownDivergence (fipy/solvers/petsc/petscConvergence.py, line 95)]
signature: class KSP_BreakdownDivergence(BreakdownDivergence):

Generic breakdown in method.

[docstring: fipy.solvers.petsc.petscConvergence.KSP_BreakdownBICGDivergence (fipy/solvers/petsc/petscConvergence.py, line 101)]
signature: class KSP_BreakdownBICGDivergence(KSP_BreakdownDivergence):

Initial residual is orthogonal to preconditioned initial residual.
Try a different preconditioner, or a different initial Level.)

[docstring: fipy.solvers.petsc.petscConvergence.KSP_NonSymmetricDivergence (fipy/solvers/petsc/petscConvergence.py, line 113)]
signature: class KSP_NonSymmetricDivergence(IllConditionedDivergence):

It appears the operator or preconditioner is not symmetric and this
Krylov method (`KSPCG`, `KSPMINRES`, `KSPCR`) requires symmetry

[docstring: fipy.solvers.petsc.petscConvergence.KSP_PreconditioningDivergence (fipy/solvers/petsc/petscConvergence.py, line 121)]
signature: class KSP_PreconditioningDivergence(PreconditioningDivergence):

It was not possible to build or use the requested preconditioner.
This is usually due to a zero pivot in a factorization.  It can also
result from a failure in a subpreconditioner inside a nested
preconditioner such as `PCFIELDSPLIT`.

[docstring: fipy.solvers.petsc.petscConvergence.KSP_IndefinitePreconditionerDivergence (fipy/solvers/petsc/petscConvergence.py, line 131)]
signature: class KSP_IndefinitePreconditionerDivergence(IllConditionedPreconditionerDivergence):

It appears the preconditioner is indefinite (has both positive and
negative eigenvalues) and this Krylov method (`KSPCG`) requires it to be
positive definite.

[docstring: fipy.solvers.petsc.petscConvergence.KSP_NanOrInfDivergence (fipy/solvers/petsc/petscConvergence.py, line 140)]
signature: class KSP_NanOrInfDivergence(OutOfRangeDivergence):

Residual norm became Not-a-number or Inf likely due to 0/0.
