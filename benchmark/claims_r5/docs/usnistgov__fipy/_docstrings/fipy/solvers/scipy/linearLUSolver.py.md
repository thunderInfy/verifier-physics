# Docstrings from fipy/solvers/scipy/linearLUSolver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.scipy.linearLUSolver.LinearLUSolver (fipy/solvers/scipy/linearLUSolver.py, line 11)]
signature: class LinearLUSolver(ScipySolver):

Interface to :term:`LU`-factorization in :ref:`SciPy`.
    

[docstring: fipy.solvers.scipy.linearLUSolver.LinearLUSolver._solve_ (fipy/solvers/scipy/linearLUSolver.py, line 30)]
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
