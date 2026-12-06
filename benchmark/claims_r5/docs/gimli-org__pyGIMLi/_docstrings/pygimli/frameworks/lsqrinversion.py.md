# Docstrings from pygimli/frameworks/lsqrinversion.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.frameworks.lsqrinversion.LSQRInversion (pygimli/frameworks/lsqrinversion.py, line 11)]
signature: class LSQRInversion(Inversion):

LSQR solver based inversion

[docstring: pygimli.frameworks.lsqrinversion.LSQRInversion.__init__ (pygimli/frameworks/lsqrinversion.py, line 14)]
signature: def __init__(self, *args, **kwargs):

Init.

[docstring: pygimli.frameworks.lsqrinversion.LSQRInversion.setParameterConstraints (pygimli/frameworks/lsqrinversion.py, line 22)]
signature: def setParameterConstraints(self, G, c, my=1.0):

Set parameter constraints G*p=c.

[docstring: pygimli.frameworks.lsqrinversion.LSQRInversion.oneStep (pygimli/frameworks/lsqrinversion.py, line 28)]
signature: def oneStep(self):

One inversion step.
