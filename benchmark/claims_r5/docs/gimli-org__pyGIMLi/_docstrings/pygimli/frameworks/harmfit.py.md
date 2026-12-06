# Docstrings from pygimli/frameworks/harmfit.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.frameworks.harmfit (pygimli/frameworks/harmfit.py, line 1)]
signature: module pygimli.frameworks.harmfit

Curve-fitting with harmonic functions plus offset and drift.

[docstring: pygimli.frameworks.harmfit.HarmFunctor (pygimli/frameworks/harmfit.py, line 11)]
signature: class HarmFunctor(object):

Functor for harmonic functions plus offset and drift.

[docstring: pygimli.frameworks.harmfit.HarmFunctor.__init__ (pygimli/frameworks/harmfit.py, line 14)]
signature: def __init__(self, A, coeff, xmin, xSpan):

Initialize.

[docstring: pygimli.frameworks.harmfit.HarmFunctor.__call__ (pygimli/frameworks/harmfit.py, line 21)]
signature: def __call__(self, x):

Yield function call.

[docstring: pygimli.frameworks.harmfit.HarmonicModelling (pygimli/frameworks/harmfit.py, line 33)]
signature: class HarmonicModelling(Modelling):

Harmonic modelling.

[docstring: pygimli.frameworks.harmfit.HarmonicModelling.__init__ (pygimli/frameworks/harmfit.py, line 36)]
signature: def __init__(self, x=None, nc=10, verbose=False):

Init.

[docstring: pygimli.frameworks.harmfit.HarmonicModelling.response (pygimli/frameworks/harmfit.py, line 49)]
signature: def response(self, par):

Forward response.

[docstring: pygimli.frameworks.harmfit.HarmonicModelling.resample (pygimli/frameworks/harmfit.py, line 53)]
signature: def resample(self, par, xr):

Resampled data.

[docstring: pygimli.frameworks.harmfit.HarmonicModelling.createStartModel (pygimli/frameworks/harmfit.py, line 63)]
signature: def createStartModel(self, dataVals):

Starting model.

[docstring: pygimli.frameworks.harmfit.harmfitNative (pygimli/frameworks/harmfit.py, line 71)]
signature: def harmfitNative(y, x=None, nc=None, xc=None, error=None, err=None):

Python-based curve-fit by harmonic functions.

Parameters
----------
y : iterable
    values of a curve to be fitted
x : iterable
    abscissa, if none [0..len(y))
nc : int
    number of coefficients
err : iterable
    absolute data error
xc : iterable
    abscissa to predict y on (otherwise equal to x)

[docstring: pygimli.frameworks.harmfit.harmfitCore (pygimli/frameworks/harmfit.py, line 139)]
signature: def harmfitCore(y, x=None, error=None, nc=42, resample=None, lam=0.1, window=None, verbose=False, dosave=False, lineSearch=True, robust=False, maxiter=20):

GIMLi-based curve-fit by harmonic functions.

Parameters
----------
y : 1d-array - values to be fitted
x : 1d-array(len(y)) - data abscissa data. default: [0 .. len(y))
error : 1d-array(len(y)) error of y. default (absolute error = 0.01)
nc : int - Number of harmonic coefficients
resample : 1d-array - resample y to x using fitting coefficients
window : int - just fit data inside window bounds
Returns
-------
response : 1d-array(len(resample) or len(x)) - smoothed values
coefficients : 1d-array - fitting coefficients

[docstring: pygimli.frameworks.harmfit.harmfit (pygimli/frameworks/harmfit.py, line 207)]
signature: def harmfit(y, x=None, error=None, nc=42, resample=None, window=None, verbose=False, **kwargs):

GIMLi-based curve-fit by harmonic functions.

Parameters
----------
y : 1d-array
    values to be fitted
x : 1d-array(len(y))
    data abscissa data. default: [0 .. len(y))
error : 1d-array(len(y))
    error of y. default (absolute error = 0.01)
nc : int
    Number of harmonic coefficients
resample : 1d-array
    resample y to x using fitting coefficients
window : int
    just fit data inside window bounds

Returns
-------
response : 1d-array of len(resample) or len(x)
    smoothed values
inv : pg.Inversion
    inversion instance, coefficients are in inv.model
