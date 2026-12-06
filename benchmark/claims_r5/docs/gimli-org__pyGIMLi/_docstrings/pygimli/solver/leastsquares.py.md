# Docstrings from pygimli/solver/leastsquares.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.solver.leastsquares (pygimli/solver/leastsquares.py, line 1)]
signature: module pygimli.solver.leastsquares

Least-Squares solvers for linear equation systems A^T A x = A^T b.

[docstring: pygimli.solver.leastsquares.lsqr (pygimli/solver/leastsquares.py, line 9)]
signature: def lsqr(A, b, x=None, maxiter=200, tol=1e-08, verbose=False, damp=0.0):

Solve A x = b in a Least-Squares sense using LSQR algorithm.

After Page and Saunders (1982)

Parameters
----------
A : pg.MatrixBase or derived class
    matrix (typically Jacobian and constraint matrix)
b : pg.Vector
    right-hand-side vector (typically data misfit and model roughness)
x : pg.Vector [zero vector]
    starting vector
damp : float [0.0]
    damping value for very ill-conditioned systems
maxiter : int [200]
    maximum iteration number
tol : float [1e-8]
    solution tolerance
verbose : bool [False]
    print out convergence every 10th iteration

Returns
-------
x : pg.Vector
    solution x for A^T A x = A^T b

[docstring: pygimli.solver.leastsquares.rrlsqr (pygimli/solver/leastsquares.py, line 94)]
signature: def rrlsqr(A, b, x=None, maxiter=200, tol=1e-08, verbose=False, damp=0.0):

Solve A x = b in a Least-Squares sense using LSQR algorithm.

After Page and Saunders (1982)

Parameters
----------
A : pg.MatrixBase or derived class
    matrix (typically Jacobian and constraint matrix)
b : pg.Vector
    right-hand-side vector (typically data misfit and model roughness)
x : pg.Vector [zero vector]
    starting vector
damp : float [0.0]
    damping value for very ill-conditioned systems
maxiter : int [200]
    maximum iteration number
tol : float [1e-8]
    solution tolerance
verbose : bool [False]
    print out convergence every 10th iteration

Returns
-------
x : pg.Vector
    solution x for A^T A x = A^T b

[docstring: pygimli.solver.leastsquares.cgls (pygimli/solver/leastsquares.py, line 182)]
signature: def cgls(A, b, x=None, maxiter=200, tol=1e-08, verbose=False, damp=0.0):

Solve A x = b in a Least-Squares sense using conjugate gradients (CGLS).

After Page and Saunders (1982)

Parameters
----------
A : pg.MatrixBase or derived class
    matrix (typically Jacobian and constraint matrix)
b : pg.Vector
    right-hand-side vector (typically data misfit and model roughness)
x : pg.Vector [zero vector]
    starting vector
damp : float [0.0]
    damping value for very ill-conditioned systems
maxiter : int [200]
    maximum iteration number
tol : float [1e-8]
    solution tolerance
verbose : bool [False]
    print out convergence every 10th iteration

Returns
-------
x : pg.Vector
    solution x for A^T A x = A^T b

[docstring: pygimli.solver.leastsquares.rrls (pygimli/solver/leastsquares.py, line 245)]
signature: def rrls(A, b, x=None, maxiter=200, tol=1e-08, verbose=False, damp=0.0):

Solve A x = b in a Least-Squares sense using conjugate gradients (CGLS).

After Page and Saunders (1982)

Parameters
----------
A : pg.MatrixBase or derived class
    matrix (typically Jacobian and constraint matrix)
b : pg.Vector
    right-hand-side vector (typically data misfit and model roughness)
x : pg.Vector [zero vector]
    starting vector
damp : float [0.0]
    damping value for very ill-conditioned systems
maxiter : int [200]
    maximum iteration number
tol : float [1e-8]
    solution tolerance
verbose : bool [False]
    print out convergence every 10th iteration

Returns
-------
x : pg.Vector
    solution x for A^T A x = A^T b
