# Docstrings from adflow/pyWingCG.py (Python; signature line and docstring only, code bodies not shown)

[docstring: adflow.pyWingCG (adflow/pyWingCG.py, line 1)]
signature: module adflow.pyWingCG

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

[docstring: adflow.pyWingCG.calculateWingMAC (adflow/pyWingCG.py, line 73)]
signature: def calculateWingMAC(acg):

Calculates the Wing Mean Aerodynamic Chord(MAC).

acg - instance of pyACDT aircraft geometry class

[docstring: adflow.pyWingCG.calculateWingCenterOfGravity (adflow/pyWingCG.py, line 179)]
signature: def calculateWingCenterOfGravity(forwardSparPercent, rearSparPercent, CGPercentage, MAC, MACc4):

Empirical correlation used to estimate wing CG.

[docstring: adflow.pyWingCG.calculateWingInertias (adflow/pyWingCG.py, line 209)]
signature: def calculateWingInertias(acg):

Calculates the Wing mass moments of intertia.

acg - instance of pyACDT aircraft geometry class

note:
x is chord direction
y is span direction
z is vertical direction

[docstring: adflow.pyWingCG.getAverageThickness (adflow/pyWingCG.py, line 432)]
signature: def getAverageThickness(acg, thickness):

Take in the DVcontraints object and compute the updated
thicknesses form the wing.

[docstring: adflow.pyWingCG.calculateSegmentWeights (adflow/pyWingCG.py, line 479)]
signature: def calculateSegmentWeights(acg, Weight):

Calculates the segment weight for each LiftingSegment
