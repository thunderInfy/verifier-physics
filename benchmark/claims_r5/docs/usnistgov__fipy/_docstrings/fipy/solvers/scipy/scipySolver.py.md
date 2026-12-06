# Docstrings from fipy/solvers/scipy/scipySolver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.scipy.scipySolver.ScipySolver (fipy/solvers/scipy/scipySolver.py, line 11)]
signature: class ScipySolver(Solver):

The base `ScipySolver` class.

.. attention:: This class is abstract. Always create one of its subclasses.

[docstring: fipy.solvers.scipy.scipySolver.ScipySolver.__init__ (fipy/solvers/scipy/scipySolver.py, line 18)]
signature: def __init__(self, tolerance='default', absolute_tolerance=0.0, criterion='default', iterations='default', precon='default'):

Create a `Solver` object.

Parameters
----------
tolerance : float
    Required relative error tolerance.
absolute_tolerance : float
    Required absolute error tolerance.
criterion : {'default', 'unscaled', 'RHS', 'matrix', 'initial', 'legacy', }
    Interpretation of ``tolerance``.
    See :ref:`CONVERGENCE` for more information.
iterations : int
    Maximum number of iterative steps to perform.
precon
    Preconditioner to use.
