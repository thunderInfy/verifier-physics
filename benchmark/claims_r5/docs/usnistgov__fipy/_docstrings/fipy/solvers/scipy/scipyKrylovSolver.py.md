# Docstrings from fipy/solvers/scipy/scipyKrylovSolver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.scipy.scipyKrylovSolver.ScipyKrylovSolver (fipy/solvers/scipy/scipyKrylovSolver.py, line 16)]
signature: class ScipyKrylovSolver(ScipySolver):

The base `ScipyKrylovSolver` class.

.. attention:: This class is abstract. Always create one of its subclasses.

[docstring: fipy.solvers.scipy.scipyKrylovSolver.ScipyKrylovSolver._solve_ (fipy/solvers/scipy/scipyKrylovSolver.py, line 47)]
signature: def _solve_(self, L, x, b):

Solve system of equations posed for SciPy

Parameters
----------
L : ~scipy.sparse.csr_matrix
    Sparse matrix
x : ndarray
    Solution vector
b : ndarray
    Right hand side vector

Returns
-------
x : ndarray
    Solution vector
