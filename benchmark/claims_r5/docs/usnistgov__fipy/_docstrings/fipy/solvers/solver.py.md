# Docstrings from fipy/solvers/solver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.solver (fipy/solvers/solver.py, line 1)]
signature: module fipy.solvers.solver

The iterative solvers may output warnings if the solution is considered
unsatisfactory. If you are not interested in these warnings, you can invoke
python with a warning filter such as::

    $ python -Wignore::fipy.SolverConvergenceWarning myscript.py

If you are extremely concerned about your preconditioner for some reason, you
can abort whenever it has problems with::

    $ python -Werror::fipy.PreconditionerWarning myscript.py

[docstring: fipy.solvers.solver.Solver (fipy/solvers/solver.py, line 90)]
signature: class Solver(object):

The base `LinearXSolver` class.

.. attention:: This class is abstract. Always create one of its subclasses.

[docstring: fipy.solvers.solver.Solver.__init__ (fipy/solvers/solver.py, line 109)]
signature: def __init__(self, tolerance='default', criterion='default', iterations='default', precon='default'):

Create a `Solver` object.

Parameters
----------
tolerance : float
    Required residual tolerance.
criterion : {'default', 'initial', 'unscaled', 'RHS', 'matrix', 'solution', 'preconditioned', 'natural', 'legacy'}, optional
    Interpretation of ``tolerance``.
    See :ref:`CONVERGENCE` for more information.
iterations : int
    Maximum number of iterative steps to perform.
precon : ~fipy.solvers.preconditioner.Preconditioner
    Preconditioner to use.  Not all solver suites support
    preconditioners.

[docstring: fipy.solvers.solver.Solver.default_tolerance (fipy/solvers/solver.py, line 152)]
signature: def default_tolerance(self):

Default tolerance for linear solve
        

[docstring: fipy.solvers.solver.Solver._scatterGhosts (fipy/solvers/solver.py, line 173)]
signature: def _scatterGhosts(self, x):

Distribute ghost values (if any) across processes
        

[docstring: fipy.solvers.solver.Solver._solve (fipy/solvers/solver.py, line 181)]
signature: def _solve(self):

Solve system of equations posed for FiPy

Common method invoked by :class:`~fipy.terms.term.Term`, which then
calls solver-suite-specific :math:`~fipy.solvers.solver._solve_`
methods.

[docstring: fipy.solvers.solver.Solver._solve_ (fipy/solvers/solver.py, line 208)]
signature: def _solve_(self, L, x, b):

Solve system of equations posed for solver suite

Parameters
----------
L : ~fipy.matrices.sparseMatrix._SparseMatrix
    Sparse matrix object
x : array_like
    Solution variable in form suitable for solver
b : array_like
    Right-hand side vector in form suitable for solver

Returns
-------
ndarray
    Solution vector

[docstring: fipy.solvers.solver.Solver._Lxb (fipy/solvers/solver.py, line 266)]
signature: def _Lxb(self):

Matrix, solution vector, and right-hand side vector

Returns
-------
L : matrix
    Sparse matrix in form suitable for solver
x : ndarray
    Solution variable in form suitable for solver
b : ndarray
    Right-hand side vector in form suitable for solver

[docstring: fipy.solvers.solver.Solver._test (fipy/solvers/solver.py, line 393)]
signature: def _test(self):

>>> import fipy as fp

For sufficiently constrained circumstances, all solver suites
should do the same thing.  The following problem setup is designed
to ensure that all interpret solver criteria correctly and achieve
the "same" tolerance in the same number of iterations.

Consider a steady-state 1D diffusion problem with a
position-dependent diffusivity and Dirichlet boundary conditions:

.. math::

   \begin{aligned}
   \frac{\partial}{\partial x}\left[
       \left(1 + x\right)
       \frac{\partial \phi}{\partial x}
   \right] &= 0
   \\
   \left.\phi\right\rvert_{x=0} &= \phi_L
   \\
   \left.\phi\right\rvert_{x=1} &= \phi_R
   \end{aligned}

with the analytical solution

.. math::

   \phi = \frac{\phi_R - \phi_L}{\ln 2} \ln\left(1 + x\right) + \phi_L

>>> N = 100
>>> mesh = fp.Grid1D(nx=N, Lx=1)
>>> phi = fp.CellVariable(mesh=mesh, name=r"$\phi")
>>> phiL = 1000.
>>> phiR = 2000.
>>> phi_analytical = ((((phiR - phiL)/fp.numerix.log(2.))
...                    * fp.numerix.log(1 + mesh.x))
...                   + phiL)
>>> phi_analytical.name = r"$\phi_\mathrm{analytical}$"

>>> fp.numerix.random.seed(12345)
>>> variance = 1e-3
>>> phi_initial = phi_analytical + fp.GaussianNoiseVariable(mesh=mesh, variance=variance)
>>> phi.value = phi_initial
>>> phi.constrain(phiL, where=mesh.facesLeft)
>>> phi.constrain(phiR, where=mesh.facesRight)
>>> D = fp.FaceVariable(mesh=mesh, value=1 + mesh.faceCenters[0])
>>> eq = fp.DiffusionTerm(coeff=D) == 0

For reproducibility between suites, we select a solver with
predictable characteristics (that counts out GMRES) and no
preconditioning (AMGX does not have a CGS solver).

>>> Solver = fp.LinearCGSSolver # doctest: +NOT_PYAMGX_SOLVER
>>> Solver = fp.LinearCGSolver # doctest: +PYAMGX_SOLVER
>>> solver = Solver(precon=None)

>>> solver = eq._prepareLinearSystem(var=phi,
...                                  solver=solver,
...                                  boundaryConditions=(),
...                                  dt=1.)
>>> L, x, b = solver._Lxb

The problem parameters were chosen to give good separation between the
different convergence norms.

The norm of the matrix is the infinity norm

.. math::

   \left\| L_{ij}\right\|_\infty &= \max_i \sum_j \left| A_ij \right|
   \\
   &= \max_i \left[
       \left| -N(1 + x_i) \right|
       + \left| 2N(1 + x_i) \right|
       + \left| -N(1 + x_i) \right|
   \right]
   \\
   &= \max_i 4N(1 + x_i)
   &= \mathcal{O}(8 N)

>>> Lnorm = solver._matrixNorm(L, x, b)
>>> print(numerix.allclose(Lnorm, 8 * N, rtol=0.1))
True

The right-hand-side vector is zero except at the boundaries,
where the contribution is

.. math::

   \frac{(1 + x) \phi_{BC} A_f}{d_{AP}} &= (1 + x) \phi_{BC} 2 N
   \\
   &= 2 N \phi_L = 2000 N\qquad\text{at $x = 0$}
   \\
   &= 4 N \phi_R = 8000 N\qquad\text{at $x = 1$}

Thus the :math:`L_2` norm of the right-hand-side vector is
:math:`\left\| b \right\|_2 = \mathcal{O}(8000 N)`.

>>> bnorm = solver._rhsNorm(L, x, b)
>>> print(numerix.allclose(bnorm, 8000 * N, rtol=0.1))
True

We choose the initial condition such that the initial residual will
be small.

.. math::

   \phi_0 &= \phi_\text{analytical} + \mathcal{O}(\sigma)
   \\
   r = L \phi_0 - b
   &= L \phi_\text{analytical} - b + L \mathcal{O}(\sigma)
   \\
   &= L \mathcal{O}(\sigma)
   \\
   \left\| r \right\|_2 &= \left\| L \mathcal{O}(\sigma) \right\|_2
   \\
   &= \sqrt{\sum_{0 \le i < N} \left[
       N(1 + x_i) \mathcal{O}(\sigma)
       + 2N(1 + x_i) \mathcal{O}(\sigma)
       + N(1 + x_i) \mathcal{O}(\sigma)
   \right]^2}
   \\
   &= 4 N \mathcal{O}(\sigma) \sqrt{\sum_{0 \le i < N} (1 + x_i)^2}
   \\
   &= \text{probably $\sqrt{\pi}$ or something}
   \\
   &= \mathcal{O}(4 N \sqrt{N} \sigma)

>>> rnorm = solver._residualNorm(L, x, b)
>>> print(numerix.allclose(rnorm, 4 * N * numerix.sqrt(N * variance),
...                        rtol=0.1))
True

Calculate the error of the initial condition (probably could be
estimated via truncation error blah blah blah).

>>> enorm = fp.numerix.L2norm(phi - phi_analytical) / fp.numerix.L2norm(phi_analytical)

>>> from fipy.solvers.convergence import Convergence

Check that:
- the solution is converged,
- the solver reaches the desired residual for the
  criterion, without overshooting too much.  Most get close, but
  "unscaled" overshoots a lot for most suites.
- the iteration count is as expected
- the error has been reduced from the initial guess

PETSc and Trilinos, in parallel, can both take an extra iteration for unscaled

>>> criteria = {
...     "unscaled": (1., 0.003, 120, 114),
...     "RHS": (bnorm, 0.6, 2, 2),
...     "matrix": (Lnorm, 0.6, 63, 58),
...     "initial": (rnorm, 0.6, 114, 105)
... }

>>> # criteria["solution"] = ???  doctest: +TRILINOS_SOLVER
>>> criteria["preconditioned"] = (bnorm, 0.6, 2, 2) # doctest: +PETSC_SOLVER
>>> criteria["natural"] = (bnorm, 0.6, 6, 6) # doctest: +PETSC_SOLVER

>>> satisfied = {}
>>> for criterion, (target, lower_bound, iter_upper, iter_lower) in criteria.items():
...     phi.setValue(phi_initial)
...     with Solver(criterion=criterion, precon=None) as s:
...         res = eq.sweep(var=phi, solver=s)
...         error = (fp.numerix.L2norm(phi - phi_analytical)
...                  / fp.numerix.L2norm(phi_analytical))
...         checks = [isinstance(s.convergence, Convergence),
...                   (lower_bound
...                    < (s.convergence.residual
...                       / (s.tolerance * target))
...                    < 1.0),
...                   (iter_lower
...                    <= s.convergence.iterations
...                    <= iter_upper),
...                   error < enorm]
...         satisfied[criterion] = all(checks)
>>> print(all(satisfied.values())) # doctest: +NOT_PYAMGX_SOLVER
True
