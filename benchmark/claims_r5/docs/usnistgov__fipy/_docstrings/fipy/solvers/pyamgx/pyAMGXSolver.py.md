# Docstrings from fipy/solvers/pyamgx/pyAMGXSolver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver.__init__ (fipy/solvers/pyamgx/pyAMGXSolver.py, line 23)]
signature: def __init__(self, tolerance='default', criterion='default', iterations='default', precon='default', smoother='default', **kwargs):

Parameters
----------
tolerance : float
    Required error tolerance.
criterion : {'default', 'unscaled', 'RHS', 'matrix', 'initial', 'legacy'}
    Interpretation of ``tolerance``.
    See :ref:`CONVERGENCE` for more information.
iterations : int
    Maximum number of iterative steps to perform.
precon : ~fipy.solvers.pyamgx.preconditioners.PyAMGXPreconditioner, optional
smoother : ~fipy.solvers.pyamgx.smoothers.Smoother, optional
**kwargs
    Other AMGX solver options

[docstring: fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver.close (fipy/solvers/pyamgx/pyAMGXSolver.py, line 74)]
signature: def close(self):

destroy AMGX objects
        

[docstring: fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver.__exit__ (fipy/solvers/pyamgx/pyAMGXSolver.py, line 91)]
signature: def __exit__(self, *args):

Clean up AMGX artifacts after context manager
        

[docstring: fipy.solvers.pyamgx.pyAMGXSolver.PyAMGXSolver.__del__ (fipy/solvers/pyamgx/pyAMGXSolver.py, line 96)]
signature: def __del__(self):

Clean up AMGX artifacts after deletion
        
