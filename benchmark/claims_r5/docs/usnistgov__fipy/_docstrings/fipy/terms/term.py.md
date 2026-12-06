# Docstrings from fipy/terms/term.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.terms.term.Term (fipy/terms/term.py, line 13)]
signature: class Term(object):

Base class for elements of a partial differential equation.

.. attention:: This class is abstract. Always create one of its subclasses.

[docstring: fipy.terms.term.Term.__init__ (fipy/terms/term.py, line 19)]
signature: def __init__(self, coeff=1.0, var=None):

Create a `Term`.

Parameters
----------
coeff : float or ~fipy.variables.cellVariable.CellVariable or ~fipy.variables.faceVariable.FaceVariable
    Coefficient for the term.  `FaceVariable` objects are only
    acceptable for diffusion or convection terms.

[docstring: fipy.terms.term.Term._getMatrix (fipy/terms/term.py, line 108)]
signature: def _getMatrix(self, SparseMatrix, mesh, nonZerosPerRow=0):

Test of issue #1235

>>> import fipy as fp

>>> mesh = fp.Grid1D(nx=1)
>>> n = fp.CellVariable(mesh=mesh, value=0., hasOld=True, name="n")
>>> p = fp.CellVariable(mesh=mesh, value=0., hasOld=True, name="p")

[code block removed]

>>> r = source()
>>> eqn = fp.TransientTerm(var=n) + r
>>> eqp = fp.TransientTerm(var=p) + source()
>>> coupled = eqn & eqp

>>> coupled.cacheMatrix()
>>> _ = coupled.justResidualVector(dt=1.)
>>> numpyMatrix = coupled.matrix.numpyArray
>>> print(numpyMatrix) # doctest: +PROCESSOR_0
[[ 3.  3.]
 [ 2.  4.]]

Ensure the same matrix is generated when the source term is reused

>>> eqp_shared = fp.TransientTerm(var=p) + r
>>> coupled_shared = eqn & eqp_shared

>>> coupled_shared.cacheMatrix()
>>> _ = coupled_shared.justResidualVector(dt=1.)
>>> numpyMatrix = coupled_shared.matrix.numpyArray
>>> print(numpyMatrix) # doctest: +PROCESSOR_0
[[ 3.  3.]
 [ 2.  4.]]

[docstring: fipy.terms.term.Term.reset (fipy/terms/term.py, line 164)]
signature: def reset(self):

Restore :class:`~fipy.terms.term.Term` to unused state
        

[docstring: fipy.terms.term.Term.solve (fipy/terms/term.py, line 227)]
signature: def solve(self, var=None, solver=None, boundaryConditions=(), dt=None):

Builds and solves the `Term`'s linear system once. This method
does not return the residual. It should be used when the
residual is not required.

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    `Variable` to be solved for.  Provides the initial condition,
    the old value and holds the solution on completion.
solver : ~fipy.solvers.solver.Solver
    Iterative solver to be used to solve the linear system of
    equations.  The default sovler depends on the solver package
    selected.
boundaryConditions : :obj:`tuple` of :obj:`~fipy.boundaryConditions.boundaryCondition.BoundaryCondition`
dt : float
    Timestep size.

[docstring: fipy.terms.term.Term.sweep (fipy/terms/term.py, line 256)]
signature: def sweep(self, var=None, solver=None, boundaryConditions=(), dt=None, underRelaxation=None, residualFn=None, cacheResidual=False, cacheError=False):

Builds and solves the `Term`'s linear system once. This method
also recalculates and returns the residual as well as applying
under-relaxation.

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    `Variable` to be solved for.  Provides the initial condition,
    the old value and holds the solution on completion.
solver : ~fipy.solvers.solver.Solver
    Iterative solver to be used to solve the linear system of
    equations.  The default sovler depends on the solver package
    selected.
boundaryConditions : :obj:`tuple` of :obj:`~fipy.boundaryConditions.boundaryCondition.BoundaryCondition`
dt : float
    Timestep size.
underRelaxation : float
    Usually a value between `0` and `1` or `None` in the case of no
    under-relaxation
residualFn : function
    Takes `var`, `matrix`, and `RHSvector` arguments, used to
    customize the residual calculation.
cacheResidual : bool
    If `True`, calculate and store the residual vector
    :math:`\vec{r}=\mathsf{L}\vec{x} - \vec{b}` in the
    `residualVector` member of `Term`
cacheError : bool
    If `True`, use the residual vector :math:`\vec{r}` to solve
    :math:`\mathsf{L}\vec{e}=\vec{r}` for the error vector
    :math:`\vec{e}` and store it in the `errorVector` member of
    `Term`

Returns
-------
residual : ~fipy.variables.cellVariable.CellVariable
    The residual vector :math:`\vec{r}=\mathsf{L}\vec{x} - \vec{b}`

[docstring: fipy.terms.term.Term.justResidualVector (fipy/terms/term.py, line 322)]
signature: def justResidualVector(self, var=None, solver=None, boundaryConditions=(), dt=None, underRelaxation=None, residualFn=None):

Builds the `Term`'s linear system once.

This method also recalculates and returns the residual as well as
applying under-relaxation.

`justResidualVector` returns the overlapping local value in parallel (not the non-overlapping value).

>>> from fipy import *
>>> m = Grid1D(nx=10)
>>> v = CellVariable(mesh=m)
>>> len(numerix.asarray(DiffusionTerm().justResidualVector(v))) == m.numberOfCells
True

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    `Variable` to be solved for.  Provides the initial condition,
    the old value and holds the solution on completion.
solver : ~fipy.solvers.solver.Solver
    Iterative solver to be used to solve the linear system of
    equations.  The default sovler depends on the solver package
    selected.
boundaryConditions : :obj:`tuple` of :obj:`~fipy.boundaryConditions.boundaryCondition.BoundaryCondition`
dt : float
    Timestep size.
underRelaxation : float
    Usually a value between `0` and `1` or `None` in the case of no
    under-relaxation
residualFn : function
    Takes `var`, `matrix`, and `RHSvector` arguments, used to
    customize the residual calculation.

Returns
-------
residual : ~fipy.variables.cellVariable.CellVariable
    The residual vector :math:`\vec{r}=\mathsf{L}\vec{x} - \vec{b}`

[docstring: fipy.terms.term.Term.residualVectorAndNorm (fipy/terms/term.py, line 365)]
signature: def residualVectorAndNorm(self, var=None, solver=None, boundaryConditions=(), dt=None, underRelaxation=None, residualFn=None):

Builds the `Term`'s linear system once.

This method also recalculates and returns the residual as well as
applying under-relaxation.

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    `Variable` to be solved for.  Provides the initial condition,
    the old value and holds the solution on completion.
solver : ~fipy.solvers.solver.Solver
    Iterative solver to be used to solve the linear system of
    equations.  The default sovler depends on the solver package
    selected.
boundaryConditions : :obj:`tuple` of :obj:`~fipy.boundaryConditions.boundaryCondition.BoundaryCondition`
dt : float
    Timestep size.
underRelaxation : float
    Usually a value between `0` and `1` or `None` in the case of no
    under-relaxation
residualFn : function
    Takes `var`, `matrix`, and `RHSvector` arguments, used to
    customize the residual calculation.
    
Returns
-------
residual : ~fipy.variables.cellVariable.CellVariable
    The residual vector :math:`\vec{r}=\mathsf{L}\vec{x} - \vec{b}`
norm : float
    The L2 norm of `residual`, :math:`\|\vec{r}\|_2`

[docstring: fipy.terms.term.Term.justErrorVector (fipy/terms/term.py, line 404)]
signature: def justErrorVector(self, var=None, solver=None, boundaryConditions=(), dt=1.0, underRelaxation=None, residualFn=None):

Builds the `Term`'s linear system once.

This method also recalculates and returns the error as well as
applying under-relaxation.

`justErrorVector` returns the overlapping local value in parallel (not the non-overlapping value).

>>> from fipy.solvers import DummySolver
>>> from fipy import *
>>> m = Grid1D(nx=10)
>>> v = CellVariable(mesh=m)
>>> len(DiffusionTerm().justErrorVector(v, solver=DummySolver())) == m.numberOfCells
True

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    `Variable` to be solved for.  Provides the initial condition,
    the old value and holds the solution on completion.
solver : ~fipy.solvers.solver.Solver
    Iterative solver to be used to solve the linear system of
    equations.  The default sovler depends on the solver package
    selected.
boundaryConditions : :obj:`tuple` of :obj:`~fipy.boundaryConditions.boundaryCondition.BoundaryCondition`
dt : float
    Timestep size.
underRelaxation : float
    Usually a value between `0` and `1` or `None` in the case of no
    under-relaxation
residualFn : function
    Takes `var`, `matrix`, and `RHSvector` arguments, used to
    customize the residual calculation.

Returns
-------
error : ~fipy.variables.cellVariable.CellVariable
    The residual vector :math:`\vec{e}=\mathsf{L}\vec{x}_\text{old} - \vec{b}`

[docstring: fipy.terms.term.Term.cacheMatrix (fipy/terms/term.py, line 453)]
signature: def cacheMatrix(self):

Informs `solve()` and `sweep()` to cache their matrix so
that `matrix` can return the matrix.

[docstring: fipy.terms.term.Term.matrix (fipy/terms/term.py, line 461)]
signature: def matrix(self):

Return the matrix calculated in `solve()` or `sweep()`. The
`cacheMatrix()` method should be called before `solve()` or
`sweep()` to cache the matrix.

[docstring: fipy.terms.term.Term.cacheRHSvector (fipy/terms/term.py, line 476)]
signature: def cacheRHSvector(self):

Informs `solve()` and `sweep()` to cache their right hand side
vector so that `getRHSvector()` can return it.

[docstring: fipy.terms.term.Term.RHSvector (fipy/terms/term.py, line 484)]
signature: def RHSvector(self):

Return the RHS vector calculated in `solve()` or `sweep()`. The
`cacheRHSvector()` method should be called before `solve()` or
`sweep()` to cache the vector.

[docstring: fipy.terms.term.Term._test (fipy/terms/term.py, line 594)]
signature: def _test(self):

Test stuff.

>>> from fipy import *
>>> L = 1.
>>> nx = 100
>>> m = Grid1D(nx=nx, dx=L / nx)
>>> v = CellVariable(mesh=m, value=1.)
>>> eqn = DiffusionTerm() - v

>>> v.constrain(0.,  m.facesLeft)
>>> v.constrain(1.,  m.facesRight)

>>> res = 1.
>>> sweep = 0
>>> while res > 1e-8 and sweep < 100:
...     res = eqn.sweep(v)
...     sweep += 1
>>> x = m.cellCenters[0]
>>> answer = (numerix.exp(x) - numerix.exp(-x)) / (numerix.exp(L) - numerix.exp(-L))

The default solver tolerance of :math:`10^{-5}` results in only
modest agreement with the analytical solution.

>>> print(numerix.allclose(v, answer, rtol=3e-3))
True

Reducing the solver tolerance to :math:`10^{-8}` improves the solution.

>>> res = 1.
>>> sweep = 0
>>> solver = eqn.getDefaultSolver(tolerance=1e-8)
>>> while res > 1e-8 and sweep < 100:
...     res = eqn.sweep(v, solver=solver)
...     sweep += 1
>>> print(numerix.allclose(v, answer, rtol=2e-5))
True

>>> v.setValue(0.)
>>> eqn = DiffusionTerm(0.2) * 5. - 5. * ImplicitSourceTerm(0.2)
>>> eqn.solve(v)
>>> print(numerix.allclose(v, answer, rtol=3e-4))
True

>>> v.setValue(0.)
>>> eqn = 2. * (DiffusionTerm(1.) - ImplicitSourceTerm(.5)) - DiffusionTerm(1.)
>>> eqn.solve(v)
>>> print(numerix.allclose(v, answer, rtol=3e-4))
True

>>> from fipy import Grid1D, CellVariable, DiffusionTerm, TransientTerm
>>> mesh = Grid1D(nx=3)
>>> A = CellVariable(mesh=mesh, name="A", value=[1., 2., 3.])
>>> B = CellVariable(mesh=mesh, name="B", value=[3., 4., 5.])
>>> C = CellVariable(mesh=mesh, name="C")

>>> eq = DiffusionTerm(coeff=1.)
>>> solver = eq._prepareLinearSystem(var=None, solver=None, boundaryConditions=(), dt=1.) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
...
SolutionVariableRequiredError: The solution variable needs to be specified.
>>> solver = eq._prepareLinearSystem(var=A, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[-1, 1, 0],
...                                      [ 1, -2, 1],
...                                      [ 0, 1, -1]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [0, 0, 0])) # doctest: +PROCESSOR_0
True

>>> eq = DiffusionTerm(coeff=1., var=A)
>>> solver = eq._prepareLinearSystem(var=None, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[-1, 1, 0],
...                                      [ 1, -2, 1],
...                                      [ 0, 1, -1]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [0, 0, 0])) # doctest: +PROCESSOR_0
True
>>> solver = eq._prepareLinearSystem(var=B, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[ 0, 0, 0],
...                                      [ 0, 0, 0],
...                                      [ 0, 0, 0]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [0, 0, 0])) # doctest: +PROCESSOR_0
True

>>> eq = TransientTerm(coeff=1.) == DiffusionTerm(coeff=1.)
>>> solver = eq._prepareLinearSystem(var=None, solver=None, boundaryConditions=(), dt=1.) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
...
SolutionVariableRequiredError: The solution variable needs to be specified.
>>> solver = eq._prepareLinearSystem(var=A, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[ 2, -1, 0],
...                                      [-1, 3, -1],
...                                      [ 0, -1, 2]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [1, 2, 3])) # doctest: +PROCESSOR_0
True

>>> eq = TransientTerm(coeff=1., var=A) == DiffusionTerm(coeff=1., var=A)
>>> solver = eq._prepareLinearSystem(var=None, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[ 2, -1, 0],
...                                      [-1, 3, -1],
...                                      [ 0, -1, 2]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [1, 2, 3])) # doctest: +PROCESSOR_0
True
>>> solver = eq._prepareLinearSystem(var=A, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[ 2, -1, 0],
...                                      [-1, 3, -1],
...                                      [ 0, -1, 2]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [1, 2, 3])) # doctest: +PROCESSOR_0
True
>>> solver = eq._prepareLinearSystem(var=B, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[ 0, 0, 0],
...                                      [ 0, 0, 0],
...                                      [ 0, 0, 0]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [1, 0, -1])) # doctest: +PROCESSOR_0
True

>>> eq = TransientTerm(coeff=1., var=A) == DiffusionTerm(coeff=1., var=B)
>>> print(eq)
(TransientTerm(coeff=1.0, var=A) + DiffusionTerm(coeff=[-1.0], var=B))
>>> A in set(eq._vars) and B in set(eq._vars) ## _getVars() is unordered for _BinaryTerm's.
True
>>> print((eq.term, eq.other))
(TransientTerm(coeff=1.0, var=A), DiffusionTerm(coeff=[-1.0], var=B))
>>> res = eq.justResidualVector(boundaryConditions=(), dt=1.)
>>> print(numerix.allequal(res, [-1, 0, 1]))  # doctest: +PROCESSOR_0
True
>>> solver = eq._prepareLinearSystem(var=A, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[1, 0, 0],
...                                      [0, 1, 0],
...                                      [0, 0, 1]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [2, 2, 2])) # doctest: +PROCESSOR_0
True
>>> solver = eq._prepareLinearSystem(var=B, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[ 1, -1, 0],
...                                      [-1, 2, -1],
...                                      [ 0, -1, 1]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [0, 0, 0])) # doctest: +PROCESSOR_0
True
>>> solver = eq._prepareLinearSystem(var=C, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[ 0, 0, 0],
...                                      [ 0, 0, 0],
...                                      [ 0, 0, 0]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [1, 0, -1])) # doctest: +PROCESSOR_0
True

>>> eq = TransientTerm(coeff=1.) == DiffusionTerm(coeff=1., var=B) + 10.  # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
ExplicitVariableError: Terms with explicit Variables cannot mix with Terms with implicit Variables.
>>> eq = DiffusionTerm(coeff=1., var=B) + 10. == 0
>>> print(eq)
(DiffusionTerm(coeff=[1.0], var=B) + 10.0)
>>> print(eq._vars)
[B]
>>> print((eq.term, eq.other))
(DiffusionTerm(coeff=[1.0], var=B), 10.0)
>>> solver = eq._prepareLinearSystem(var=B, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = solver.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[-1, 1, 0],
...                                      [1, -2, 1],
...                                      [0, 1, -1]]))
... # doctest: +PROCESSOR_0
True
>>> print(numerix.allequal(solver.RHSvector, [-10, -10, -10]))  # doctest: +PROCESSOR_0
True

>>> from fipy.solvers import DummySolver
>>> eq.solve(var=B, solver=DummySolver())

>>> m = Grid1D(nx=2)
>>> A = CellVariable(mesh=m, name='A')
>>> B = CellVariable(mesh=m, name='B')
>>> C = CellVariable(mesh=m, name='C')
>>> DiffusionTerm().solve() # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
SolutionVariableRequiredError: The solution variable needs to be specified.
>>> DiffusionTerm().solve(A, solver=DummySolver())
>>> DiffusionTerm(var=A).solve(A, solver=DummySolver())
>>> (DiffusionTerm(var=A) + DiffusionTerm()) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
ExplicitVariableError: Terms with explicit Variables cannot mix with Terms with implicit Variables.
>>> (DiffusionTerm(var=A) + DiffusionTerm(var=B)).solve(solver=DummySolver())
>>> (DiffusionTerm(var=A) + DiffusionTerm(var=B)).solve(A, solver=DummySolver())
>>> DiffusionTerm() & DiffusionTerm() # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
SolutionVariableNumberError: Different number of solution variables and equations.
>>> DiffusionTerm(var=A) & DiffusionTerm() # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
ExplicitVariableError: Terms with explicit Variables cannot mix with Terms with implicit Variables.

>>> A = CellVariable(mesh=m, name='A', value=1)
>>> B = CellVariable(mesh=m, name='B')
>>> C = CellVariable(mesh=m, name='C')

>>> eq = (DiffusionTerm(coeff=1., var=A)) & (DiffusionTerm(coeff=2., var=B))
>>> eq.cacheMatrix()
>>> eq.cacheRHSvector()
>>> eq.solve(solver=DummySolver())
>>> numpyMatrix = eq.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[-1, 1, 0, 0],
...                                      [1, -1, 0, 0],
...                                      [0, 0, -2, 2],
...                                      [0, 0, 2, -2]]))
... # doctest: +PROCESSOR_0
True
>>> print(eq.RHSvector.globalValue)
[ 0.  0.  0.  0.]
>>> print(eq._vars)
[A, B]
>>> solver = eq._prepareLinearSystem(var=None, solver=None, boundaryConditions=(), dt=1.)
>>> numpyMatrix = eq.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[-1, 1, 0, 0],
...                                      [1, -1, 0, 0],
...                                      [0, 0, -2, 2],
...                                      [0, 0, 2, -2]]))
... # doctest: +PROCESSOR_0
True
>>> print(eq.RHSvector.globalValue)
[ 0.  0.  0.  0.]
>>> solver = eq._prepareLinearSystem(var=A, solver=None, boundaryConditions=(), dt=1.) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
SolutionVariableNumberError: The solution variable should not be specified.
>>> solver = eq._prepareLinearSystem(var=C, solver=None, boundaryConditions=(), dt=1.) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
SolutionVariableNumberError: The solution variable should not be specified.

>>> DiffusionTerm(var=A) & DiffusionTerm(var=A) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
SolutionVariableNumberError: Different number of solution variables and equations.
>>> DiffusionTerm() & DiffusionTerm() # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
SolutionVariableNumberError: Different number of solution variables and equations.
>>> (DiffusionTerm(var=A) & DiffusionTerm(var=B)).solve(A) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
SolutionVariableNumberError: The solution variable should not be specified.
>>> DiffusionTerm(var=A) & DiffusionTerm(var=B) & DiffusionTerm(var=B) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
SolutionVariableNumberError: Different number of solution variables and equations.
>>> (DiffusionTerm(var=A) & DiffusionTerm(var=B) & DiffusionTerm(var=C)).solve(solver=DummySolver())
>>> (DiffusionTerm(var=A) & DiffusionTerm(var=B) & DiffusionTerm(var=C)).solve(A) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
SolutionVariableNumberError: The solution variable should not be specified.
>>> (DiffusionTerm(var=A) & (DiffusionTerm(var=B) + DiffusionTerm(var=C))).solve(A) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
SolutionVariableNumberError: The solution variable should not be specified.
>>> eq = (DiffusionTerm(coeff=1., var=A) + DiffusionTerm(coeff=2., var=B)) & (DiffusionTerm(coeff=2., var=B) + DiffusionTerm(coeff=3., var=C)) & (DiffusionTerm(coeff=3., var=C) + DiffusionTerm(coeff=1., var=A))
>>> eq.cacheMatrix()
>>> eq.cacheRHSvector()
>>> eq.solve(solver=DummySolver())
>>> numpyMatrix = eq.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[-1, 1, -2, 2, 0, 0],
...                                      [1, -1, 2, -2, 0, 0],
...                                      [0, 0, -2, 2, -3, 3],
...                                      [0, 0, 2, -2, 3, -3],
...                                      [-1, 1, 0, 0, -3, 3],
...                                      [1, -1, 0, 0, 3, -3]]))
... # doctest: +PROCESSOR_0
True
>>> print(eq.RHSvector.globalValue)
[ 0.  0.  0.  0.  0.  0.]
>>> print(eq._vars)
[A, B, C]
>>> eq = DiffusionTerm(var=A)
>>> print((0 & eq) is eq)
True
>>> eq = 0
>>> eq &= DiffusionTerm(coeff=1., var=A)
>>> eq &= DiffusionTerm(coeff=2., var=B)
>>> eq.cacheMatrix()
>>> eq.cacheRHSvector()
>>> eq.solve(solver=DummySolver())
>>> numpyMatrix = eq.matrix.numpyArray
>>> print(numerix.allequal(numpyMatrix, [[-1, 1, 0, 0],
...                                      [1, -1, 0, 0],
...                                      [0, 0, -2, 2],
...                                      [0, 0, 2, -2]]))
... # doctest: +PROCESSOR_0
True

Test for ticket:658, the test should run without an error.

>>> m = Grid1D(nx=3)
>>> v = CellVariable(mesh=m, elementshape=(2,))
>>> v.constrain([[0], [1]], m.facesLeft)
>>> v.constrain([[1], [0]], m.facesRight)
>>> eqn = TransientTerm() == DiffusionTerm([[[0.01, -1], [1, 0.01]]])
>>> res = eqn.sweep(var=v, dt=1.)

[docstring: fipy.terms.term.__Term (fipy/terms/term.py, line 925)]
signature: class __Term(Term):

Dummy subclass for tests
