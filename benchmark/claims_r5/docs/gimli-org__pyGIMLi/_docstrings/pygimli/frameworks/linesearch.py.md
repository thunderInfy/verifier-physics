# Docstrings from pygimli/frameworks/linesearch.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.frameworks.linesearch (pygimli/frameworks/linesearch.py, line 1)]
signature: module pygimli.frameworks.linesearch

pyGIMLi - Linesearch.

Linesearch procedures used by various inversion frameworks.

[docstring: pygimli.frameworks.linesearch.tauVector (pygimli/frameworks/linesearch.py, line 9)]
signature: def tauVector(taumin=0.01, taumax=1, logScale=False, n=21):

Generate a vector of tau values.

[docstring: pygimli.frameworks.linesearch.lineSearchArmijo (pygimli/frameworks/linesearch.py, line 16)]
signature: def lineSearchArmijo(inv, dM, tau=100, c=0.0001, tauFactor=0.8):

Line search using Armijos rule, typical for Steepest Descent.

Start with a "largish" value alpha and decrease it by a factor until the
Armijo rul is fulfilled (c is a small constant between 0 and 1):

Phi(m+tau*m) <= Phi(m) + c alpha v^T dM

where n is the negative normed gradient, i.e. -dM/norm(dM)

[docstring: pygimli.frameworks.linesearch.lineSearchExact (pygimli/frameworks/linesearch.py, line 36)]
signature: def lineSearchExact(inv, dM, taus=None, show=False, **kwargs):

Line search by exact forward response.

Parameters
----------
inv : pg.Inversion
    pygimli Inversion (or any derived class) instance
taus : array
    array containing the tau values to test, alternatively:
taumin : float
    minimum value
taumax : float
    maximum value
logScale : bool
    use logarithmic scaling, otherwise linear
show : bool
    show curve

[docstring: pygimli.frameworks.linesearch.lineSearchInter (pygimli/frameworks/linesearch.py, line 72)]
signature: def lineSearchInter(inv, dM, taus=None, show=False, **kwargs):

Optimizes line search parameter by linear response interpolation.

Parameters
----------
inv : pg.Inversion
    pygimli Inversion (or any derived class) instance
taus : array
    array containing the tau values to test, alternatively:
taumin : float
    minimum value
taumax : float
    maximum value
logScale : bool
    use logarithmic scaling, otherwise linear
show : bool
    show curve

[docstring: pygimli.frameworks.linesearch.lineSearchInterOld (pygimli/frameworks/linesearch.py, line 113)]
signature: def lineSearchInterOld(inv, dM, nTau=100, maxTau=1.0):

Optimizes line search parameter by linear response interpolation.

[docstring: pygimli.frameworks.linesearch.lineSearchQuad (pygimli/frameworks/linesearch.py, line 133)]
signature: def lineSearchQuad(inv, dm, tautest=0.3, tau1=1, show=False, **kwargs):

Optimize line search by fitting parabola by Phi(tau) curve.

[docstring: pygimli.frameworks.linesearch.lineSearch (pygimli/frameworks/linesearch.py, line 164)]
signature: def lineSearch(inv, dm, method='auto', **kwargs):

Carry out line search.

Optimize step length s such that
m + s*dm
is minimized.

Parameter
---------
inv : pg.Inversion
    Inversion instance
dm : iterable
    model update direction
method : str ['auto']
    Method to be used:
    'exact' : function evaluation for every step
    'interp' : linear interpolation of response
    'quad' : fitting a parabola through 3 points
    'auto': first try 'inter', then 'quad', else 0.1
taus : array [None]
    array containing the tau values to test, alternatively:
taumin : float [0.01]
    minimum value
taumax : float [1]
    maximum value
logScale : bool [False]
    use logarithmic scaling, otherwise linear
show : bool [False]
    show line search curve
