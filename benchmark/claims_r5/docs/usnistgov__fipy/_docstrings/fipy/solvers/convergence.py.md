# Docstrings from fipy/solvers/convergence.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.convergence.DivergenceWarning (fipy/solvers/convergence.py, line 55)]
signature: class DivergenceWarning(UserWarning):

Warning raised when solver diverges.
    

[docstring: fipy.solvers.convergence.ConvergenceBase (fipy/solvers/convergence.py, line 63)]
signature: class ConvergenceBase(object, metaclass=_ConvergenceMeta):

Information about whether and why a solver converged.

Attributes
----------
solver : ~fipy.solvers.solver.Solver
    The linear solver that was invoked.
iterations : int
    The number of linear iterations the solver performed.
criterion : str
    The :ref:`CONVERGENCE` test used by the solver.
tolerance_scale : float
    The multiplier applied to the tolerance in order for this solver to
    satisfy `criterion`.
residual : float
    The unscaled norm of the residual achieved by the solver.
status_code : int or str
    The canonical return value for this type of convergence.
status_name : str
    The text representation of `status_code`.
actual_code : int or str
    The status value actually returned by the solver.

[docstring: fipy.solvers.convergence.Convergence (fipy/solvers/convergence.py, line 120)]
signature: class Convergence(ConvergenceBase):

Information about why a solver converged.
    

[docstring: fipy.solvers.convergence.AbsoluteToleranceConvergence (fipy/solvers/convergence.py, line 126)]
signature: class AbsoluteToleranceConvergence(Convergence):

Absolute tolerance satisfied

::
    residual < atol * scale

[docstring: fipy.solvers.convergence.HappyBreakdownConvergence (fipy/solvers/convergence.py, line 134)]
signature: class HappyBreakdownConvergence(Convergence):

"Exact" solution found and more iterations will just make things worse.
    

[docstring: fipy.solvers.convergence.IteratingConvergence (fipy/solvers/convergence.py, line 139)]
signature: class IteratingConvergence(Convergence):

Solve still in progress.
    

[docstring: fipy.solvers.convergence.IterationConvergence (fipy/solvers/convergence.py, line 144)]
signature: class IterationConvergence(Convergence):

Requested iterations complete (and no residual calculated).
    

[docstring: fipy.solvers.convergence.LossOfAccuracyConvergence (fipy/solvers/convergence.py, line 149)]
signature: class LossOfAccuracyConvergence(Convergence):

Numerical loss of precision occurred.
    

[docstring: fipy.solvers.convergence.RHSZeroConvergence (fipy/solvers/convergence.py, line 154)]
signature: class RHSZeroConvergence(Convergence):

:math:`\vec{b} = 0`, so exact solution is :math:`\vec{x} = 0`.
    

[docstring: fipy.solvers.convergence.RelativeToleranceConvergence (fipy/solvers/convergence.py, line 159)]
signature: class RelativeToleranceConvergence(Convergence):

Relative tolerance satisfied

::
    residual < rtol * scale

[docstring: fipy.solvers.convergence.Divergence (fipy/solvers/convergence.py, line 167)]
signature: class Divergence(ConvergenceBase):

Information about why a solver diverged.
    

[docstring: fipy.solvers.convergence.BreakdownDivergence (fipy/solvers/convergence.py, line 174)]
signature: class BreakdownDivergence(Divergence):

Method broke down.
    

[docstring: fipy.solvers.convergence.IllConditionedDivergence (fipy/solvers/convergence.py, line 179)]
signature: class IllConditionedDivergence(Divergence):

Matrix was ill-conditioned.
    

[docstring: fipy.solvers.convergence.IterationDivergence (fipy/solvers/convergence.py, line 184)]
signature: class IterationDivergence(Divergence):

Exceeded maximum iterations.
    

[docstring: fipy.solvers.convergence.NullDivergence (fipy/solvers/convergence.py, line 189)]
signature: class NullDivergence(Divergence):

Breakdown when solving the Hessenberg system within GMRES.
    

[docstring: fipy.solvers.convergence.OutOfRangeDivergence (fipy/solvers/convergence.py, line 194)]
signature: class OutOfRangeDivergence(Divergence):

A value became too small, too large, or invalid.
    

[docstring: fipy.solvers.convergence.PreconditioningDivergence (fipy/solvers/convergence.py, line 199)]
signature: class PreconditioningDivergence(Divergence):

A problem with the preconditioner.
    

[docstring: fipy.solvers.convergence.IllConditionedPreconditionerDivergence (fipy/solvers/convergence.py, line 204)]
signature: class IllConditionedPreconditionerDivergence(PreconditioningDivergence):

Preconditioner is ill-conditioned.
    

[docstring: fipy.solvers.convergence.StagnatedDivergence (fipy/solvers/convergence.py, line 209)]
signature: class StagnatedDivergence(Divergence):

The method stagnated.
    

[docstring: fipy.solvers.convergence.ToleranceDivergence (fipy/solvers/convergence.py, line 214)]
signature: class ToleranceDivergence(Divergence):

Residual norm increased too much.
    
