# Docstrings from fipy/solvers/pyamgx/preconditioners.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.pyamgx.preconditioners.PyAMGXPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 16)]
signature: class PyAMGXPreconditioner(SolverModifyingPreconditioner):

Interface to pyamgx_ `preconditioner configuration`_ for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.

.. _pyamgx: https://pyamgx.readthedocs.io
.. _preconditioner configuration: https://pyamgx.readthedocs.io/en/latest/basic.html#config-objects

[docstring: fipy.solvers.pyamgx.preconditioners.PyAMGXPreconditioner.__init__ (fipy/solvers/pyamgx/preconditioners.py, line 23)]
signature: def __init__(self, **kwargs):

Parameters
----------
**kwargs : dict, optional
    Extra arguments to preconditioner: refer to `preconditioner
    configuration`_ for information about possible arguments.

[docstring: fipy.solvers.pyamgx.preconditioners.AMGPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 40)]
signature: class AMGPreconditioner(PyAMGXPreconditioner):

Adaptive Multigrid preconditioner for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.
    

[docstring: fipy.solvers.pyamgx.preconditioners.AggregationAMGPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 46)]
signature: class AggregationAMGPreconditioner(AMGPreconditioner):

Aggregation Adaptive Multigrid preconditioner for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.
    

[docstring: fipy.solvers.pyamgx.preconditioners.BiCGStabPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 53)]
signature: class BiCGStabPreconditioner(PyAMGXPreconditioner):

Biconjugate Gradient Stabilized preconditioner for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.
    

[docstring: fipy.solvers.pyamgx.preconditioners.CGPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 59)]
signature: class CGPreconditioner(PyAMGXPreconditioner):

Conjugate Gradient preconditioner for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.
    

[docstring: fipy.solvers.pyamgx.preconditioners.DILUPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 65)]
signature: class DILUPreconditioner(PyAMGXPreconditioner):

Diagonal Incomplete LU preconditioner for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.
    

[docstring: fipy.solvers.pyamgx.preconditioners.FGMRESPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 71)]
signature: class FGMRESPreconditioner(PyAMGXPreconditioner):

Flexible Generalized Minimum Residual preconditioner for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.
    

[docstring: fipy.solvers.pyamgx.preconditioners.GaussSeidelPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 77)]
signature: class GaussSeidelPreconditioner(PyAMGXPreconditioner):

Gauss-Seidel preconditioner for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.
    

[docstring: fipy.solvers.pyamgx.preconditioners.ILUPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 83)]
signature: class ILUPreconditioner(PyAMGXPreconditioner):

Incomplete LU preconditioner for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.
    

[docstring: fipy.solvers.pyamgx.preconditioners.JacobiPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 89)]
signature: class JacobiPreconditioner(PyAMGXPreconditioner):

Block Jacobi preconditioner for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.
    

[docstring: fipy.solvers.pyamgx.preconditioners.PolynomialPreconditioner (fipy/solvers/pyamgx/preconditioners.py, line 95)]
signature: class PolynomialPreconditioner(PyAMGXPreconditioner):

Polynomial preconditioner  for :class:`~fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver`.
    
