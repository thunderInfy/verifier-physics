# Docstrings from doc/tutorials/3_inversion/plot_0-expfit.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.3_inversion.plot_0-expfit (doc/tutorials/3_inversion/plot_0-expfit.py, line 1)]
signature: module doc.tutorials.3_inversion.plot_0-expfit

Simple fit
==========

This tutorial shows how to do the simplest inversion case, a curve fit, by
setting up a custom forward operator. The function to be fitted is`

.. math::

    f(x) = A \cdot e^{-x/X}

with the two unknown coefficients A (a signal  amplitude) and X (a decay rate).
Both A and X are assumed to be positive which is often the case for physical
properties. The easiest way to do this is via a logarithmic transformation of
the model vector (containing A and X) which is very easily done in pyGIMLi.

First we import the pygimli library under a short name pg and the numerics
library numpy. Additionally we load the python plotting module of the library
matplotlib. Both are contained in most python distributions and systems.

[docstring: doc.tutorials.3_inversion.plot_0-expfit.ExpModelling (doc/tutorials/3_inversion/plot_0-expfit.py, line 40)]
signature: class ExpModelling(pg.Modelling):

Exponential decay function modelling operator.

[docstring: doc.tutorials.3_inversion.plot_0-expfit.ExpModelling.__init__ (doc/tutorials/3_inversion/plot_0-expfit.py, line 42)]
signature: def __init__(self, xvec, verbose=False):

Initialize with storing x values.

[docstring: doc.tutorials.3_inversion.plot_0-expfit.ExpModelling.response (doc/tutorials/3_inversion/plot_0-expfit.py, line 47)]
signature: def response(self, model):

Model response, i.e. A*exp(-x/x0).
