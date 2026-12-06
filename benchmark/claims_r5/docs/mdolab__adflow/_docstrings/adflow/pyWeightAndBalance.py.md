# Docstrings from adflow/pyWeightAndBalance.py (Python; signature line and docstring only, code bodies not shown)

[docstring: adflow.pyWeightAndBalance (adflow/pyWeightAndBalance.py, line 1)]
signature: module adflow.pyWeightAndBalance

pyCG - A simple center of Gravity calculation class for use in stability optimizations.

Copyright (c) 2010 by Mr.C.A (Sandy) Mader
All rights reserved. Not to be used for commercial purposes.
Revision: 1.0   $Date: 09/08/2010 11:00$


Developers:
-----------
- Mr. C.A.(Sandy) Mader (SM)

History
-------
    v. 1.0      - Original pyHF Framework Implementation (SM 2010)

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE (adflow/pyWeightAndBalance.py, line 49)]
signature: class WEIGHTANDBALANCE(Base):

Implementation of basic preliminary level CG and inertia
estimation methods.

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.__init__ (adflow/pyWeightAndBalance.py, line 55)]
signature: def __init__(self, *args, **kwargs):

Weight and Balance Class Initialization

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.estimateWeight (adflow/pyWeightAndBalance.py, line 86)]
signature: def estimateWeight(self, acg):

Fill in a weight estimation function.
For now just return the internal value
acg - aircraft geometry defn.

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.calculateWingMAC (adflow/pyWeightAndBalance.py, line 95)]
signature: def calculateWingMAC(self, acg):

Calculates the Wing Mean Aerodynamic Chord(MAC).

acg - instance of pyACDT aircraft geometry class

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.calculateWingCenterOfGravity (adflow/pyWeightAndBalance.py, line 191)]
signature: def calculateWingCenterOfGravity(self, forwardSparPercent, rearSparPercent, CGPercentage, MAC, MACc4):

Empirical correlation used to estimate wing CG.

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.wingCGDriver (adflow/pyWeightAndBalance.py, line 220)]
signature: def wingCGDriver(self, acg, geom):

call routines to calculate wing CG

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.calculateWingInertias (adflow/pyWeightAndBalance.py, line 232)]
signature: def calculateWingInertias(self, acg, xcg):

Calculates the Wing mass moments of intertia.

acg - instance of pyACDT aircraft geometry class

note:
x is chord direction
y is span direction
z is vertical direction

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.calculateWingInertiaspyGeo (adflow/pyWeightAndBalance.py, line 423)]
signature: def calculateWingInertiaspyGeo(self, surface, xcg):

Calculates the Wing mass moments of inertia from the pyGeo Surface

wing - instance of pyGeo Surface

note:
x is chord direction
y is vertical direction
z is span direction
t is thickness in meters
rho is density of material in kg/m^3

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.getAverageThickness (adflow/pyWeightAndBalance.py, line 603)]
signature: def getAverageThickness(self, acg, thickness):

Take in the DVcontraints object and compute the updated
thicknesses form the wing.

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.calculateSegmentWeights (adflow/pyWeightAndBalance.py, line 659)]
signature: def calculateSegmentWeights(self, acg, Weight):

Calculates the segment weight for each LiftingSegment

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.calculateWingCenterOfGravityDerivatives (adflow/pyWeightAndBalance.py, line 716)]
signature: def calculateWingCenterOfGravityDerivatives(self, x, geo, acg, geom):

Run the complex step derivatives required for the CG derivatives.

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.computeWingMACDerivatives (adflow/pyWeightAndBalance.py, line 756)]
signature: def computeWingMACDerivatives(self, x, geo, acg, geom):

Run the complex step derivatives required for the CG derivatives.

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE.calculateBendingMomentDerivatives (adflow/pyWeightAndBalance.py, line 796)]
signature: def calculateBendingMomentDerivatives(self, x, geo, dvFunc, ref, geom, flow):

Run the complex step derivatives required for the CG derivatives.

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE._on_setOption (adflow/pyWeightAndBalance.py, line 835)]
signature: def _on_setOption(self, name, value):

Get Optimizer Option Value (Optimizer Specific Routine)

Documentation last updated:  May. 21, 2008 - Ruben E. Perez

[docstring: adflow.pyWeightAndBalance.WEIGHTANDBALANCE._on_getOption (adflow/pyWeightAndBalance.py, line 844)]
signature: def _on_getOption(self, name):

Get Optimizer Option Value (Optimizer Specific Routine)

Documentation last updated:  May. 21, 2008 - Ruben E. Perez
