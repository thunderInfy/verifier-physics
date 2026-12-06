# Docstrings from adflow/pyPerformanceClass.py (Python; signature line and docstring only, code bodies not shown)

[docstring: adflow.pyPerformanceClass.PERFORMANCE (adflow/pyPerformanceClass.py, line 31)]
signature: class PERFORMANCE(object):

Basic Performance class to handle dynamic handling qualities constraints

[docstring: adflow.pyPerformanceClass.PERFORMANCE.__init__ (adflow/pyPerformanceClass.py, line 36)]
signature: def __init__(self, *args, **kwargs):

Performance class initialization

[docstring: adflow.pyPerformanceClass.PERFORMANCE.calculateThumbnailMethodConstraint (adflow/pyPerformanceClass.py, line 49)]
signature: def calculateThumbnailMethodConstraint(self, Wn, DampingRatio):

Calculates the value of the thumnail plot constraint base
on the natural frequncy and damping ratio.

Wn - Natural frequency of the aircraft.

This constraint is satisfied when z <= 0.

[docstring: adflow.pyPerformanceClass.PERFORMANCE.calculateFrequencyAndDamping (adflow/pyPerformanceClass.py, line 110)]
signature: def calculateFrequencyAndDamping(self, Cmq, Clalpha, Cd, Cmalpha, Cmalphadot, mass, Iy, rho, Area, U, c):

Calculates the natural frequncy and damping for the aircraft using the
second order 2 dof approximation from pg 309 of McRuer et al. 1973

[docstring: adflow.pyPerformanceClass.PERFORMANCE.calculateNAlpha (adflow/pyPerformanceClass.py, line 132)]
signature: def calculateNAlpha(self, Clalpha, rho, Area, U, mass, g):

Calculate the g normalized lift derivative

[docstring: adflow.pyPerformanceClass.PERFORMANCE.computeStaticMargin (adflow/pyPerformanceClass.py, line 141)]
signature: def computeStaticMargin(self, averagesol, geom, wbc, acg):

Compute the percent static margin and return

[docstring: adflow.pyPerformanceClass.PERFORMANCE.calculateCAP (adflow/pyPerformanceClass.py, line 153)]
signature: def calculateCAP(self, Wsp, nalpha):

Compute the CAP parameter. Currently based on controls fixed
interpretation.

[docstring: adflow.pyPerformanceClass.PERFORMANCE.thumbprintDriver (adflow/pyPerformanceClass.py, line 163)]
signature: def thumbprintDriver(self, acg, wbc, geom, averagesol, rho, V, A, thickness):

Driver to compute thumbprint constraint

acg : pyACDT geometry definition
wbc : weight and balance class instance

[docstring: adflow.pyPerformanceClass.PERFORMANCE.thumbprintDriverpyGeo (adflow/pyPerformanceClass.py, line 212)]
signature: def thumbprintDriverpyGeo(self, acg, wbc, geom, averagesol, rho, V, A, surface):

Run the routines to calculate the CAP values

[docstring: adflow.pyPerformanceClass.PERFORMANCE.CAPDriver (adflow/pyPerformanceClass.py, line 250)]
signature: def CAPDriver(self, acg, wbc, geom, averagesol, rho, V, A, thickness):

Run the routines to calculate the CAP values

[docstring: adflow.pyPerformanceClass.PERFORMANCE.CAPDriverpyGeo (adflow/pyPerformanceClass.py, line 300)]
signature: def CAPDriverpyGeo(self, acg, wbc, geom, averagesol, rho, V, A, surface):

Run the routines to calculate the CAP values

[docstring: adflow.pyPerformanceClass.PERFORMANCE.computeStaticMarginDerivative (adflow/pyPerformanceClass.py, line 343)]
signature: def computeStaticMarginDerivative(self, x, geo, dvFunc, geom, wbc, acg):

Compute the percent static margin derivative and return

[docstring: adflow.pyPerformanceClass.PERFORMANCE.CAPDerivativeDriver (adflow/pyPerformanceClass.py, line 373)]
signature: def CAPDerivativeDriver(self, x, geo, con, acg, wbc, geom, dvFunc, rho, V, A):

Compute the derivative of the CAP function...

[docstring: adflow.pyPerformanceClass.PERFORMANCE.CAPDerivativeDriverpyGeo (adflow/pyPerformanceClass.py, line 427)]
signature: def CAPDerivativeDriverpyGeo(self, x, geo, con, acg, wbc, geom, dvFunc, rho, V, A, surface, surfInst):

Compute the derivative of the CAP function...

[docstring: adflow.pyPerformanceClass.PERFORMANCE.CAPDerivativeDriverpyGeoFD (adflow/pyPerformanceClass.py, line 485)]
signature: def CAPDerivativeDriverpyGeoFD(self, x, geo, con, acg, wbc, geom, dvFunc, rho, V, A, surface, surfInst):

Compute the derivative of the CAP function...

[docstring: adflow.pyPerformanceClass.PERFORMANCE.thumbprintDerivativeDriver (adflow/pyPerformanceClass.py, line 548)]
signature: def thumbprintDerivativeDriver(self, x, geo, con, acg, wbc, geom, dvFunc, rho, V, A):

Compute the derivative of the thumbprint function...

[docstring: adflow.pyPerformanceClass.PERFORMANCE.thumbprintDerivativeDriverpyGeo (adflow/pyPerformanceClass.py, line 600)]
signature: def thumbprintDerivativeDriverpyGeo(self, x, geo, con, acg, wbc, geom, dvFunc, rho, V, A, surface, surfInst):

Compute the derivative of the thumbprint function...
