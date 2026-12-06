# Docstrings from adflow/pyDynamicPerformance.py (Python; signature line and docstring only, code bodies not shown)

[docstring: adflow.pyDynamicPerformance.calculateThumbnailMethodConstraint (adflow/pyDynamicPerformance.py, line 30)]
signature: def calculateThumbnailMethodConstraint(Wn, DampingRatio):

Calculates the value of the thumnail plot constraint base on the natural
frequncy and damping ratio.

Wn - Natural frequency of the aircraft.

This constraint is satisfied when z <= 0.

[docstring: adflow.pyDynamicPerformance.calculateFrequencyAndDamping (adflow/pyDynamicPerformance.py, line 68)]
signature: def calculateFrequencyAndDamping(Cmq, Clalpha, Cd, Cmalpha, Cmalphadot, mass, Iy, rho, Area, U, c):

Calculates the natural frequncy and damping for the aircraft using the
second order 2 dof approximation from pg 309 of McRuer et al. 1973

[docstring: adflow.pyDynamicPerformance.calculateNAlpha (adflow/pyDynamicPerformance.py, line 92)]
signature: def calculateNAlpha(Clalpha, rho, Area, U, mass, g):

Calculate the g normalized lift derivative

[docstring: adflow.pyDynamicPerformance.calculateCAP (adflow/pyDynamicPerformance.py, line 102)]
signature: def calculateCAP(Wsp, nalpha):

Compute the CAP parameter. Currently based on controls fixed
interpretation.
