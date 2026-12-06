# Docstrings from pygimli/physics/em/__init__.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.em (pygimli/physics/em/__init__.py, line 1)]
signature: module pygimli.physics.em

Electromagnetics (EM) in 1D (for 3D we refer to custEM(x))

Frequency-domain (FD) or time-domain (TD) semi-analytical 1D solutions.

Manager classes:

* FDEM - Frequency-domain (two-loop) EM
* TDEM - Time-domain (in-loop) EM

Modelling operators:

* HEMmodelling - airborne EM modelling (with elevation)
* MT1dBlockModelling - magnetotelluric (MT) block model
* MT1dSmoothModelling - magnetotelluric (MT) smooth model
* TDEMBlockModelling - time-domain block model
* TDEMSmoothModelling - time-domain block model

Utility functions:

* readusffile, importMaxminData - import files
* rhoafromB, rhoafromU - conversion to apparent resictivity
