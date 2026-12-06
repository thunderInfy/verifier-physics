# Docstrings from pygimli/core/math.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.core.math (pygimli/core/math.py, line 1)]
signature: module pygimli.core.math

Collection of mathematical functions.

[docstring: pygimli.core.math.symlog (pygimli/core/math.py, line 11)]
signature: def symlog(x, tol=1e-12, linearSpread=0):

Symmetric bi-logarithmic transformation (as used in matplotlib).

Transforms a signed values in a logarithmic way preserving the sign.
All absolute values below a certain threshold are treated zero or linearly
distributed (if linearSpread>0).

.. math::

    f(x) = sign(x) * (log10(1 + abs(x)/tol) + s/2)

Parameters
----------
x : iterable
    array to be transformed
tol : float [None]
    tolerance for minimum values to be treated zero (or linear)
linearSpread : float
    define how wide linear transformation is done (0-not, 1-one decade)

Returns
-------
y : np.array
    transformed array of same size

See Also
--------
pygimli.math.symlogInv

[docstring: pygimli.core.math.symlogInv (pygimli/core/math.py, line 51)]
signature: def symlogInv(y, tol=1e-12, linearSpread=0):

Inverse symlog transformation.

.. math::

    f(y) = sign(y) * (10^(abs(y)-s/2) - 1) * tol

Parameters
----------
y : iterable
    array to be transformed
tol : float [None]
    tolerance for minimum values to be treated zero (or linear)
linearSpread : float
    define how wide linear transformation is done (0-not, 1-one decade)

Returns
-------
x : np.array
    transformed array of same size

See Also
--------
pygimli.math.symlog

[docstring: pygimli.core.math.logMean (pygimli/core/math.py, line 79)]
signature: def logMean(spec, model, axis=0):

Compute log-mean (log-weighted mean) value of distribution.

spec : array
    abscissa values (spectral axis)
model : array|array-2d
    matrix of density values
axis : int [0]
    axis to sum over
