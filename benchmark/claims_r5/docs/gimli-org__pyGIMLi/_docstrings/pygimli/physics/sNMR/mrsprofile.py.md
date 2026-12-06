# Docstrings from pygimli/physics/sNMR/mrsprofile.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.sNMR.mrsprofile (pygimli/physics/sNMR/mrsprofile.py, line 1)]
signature: module pygimli.physics.sNMR.mrsprofile

Classes for inverting profile data with magnetic resonance soundings (MRS).

The preferred LCI type of MRS inversion was published in:
Costabel, S., Günther, T., Dlugosch, R. & Müller-Petke, M. (2016):
Torus-nuclear magnetic resonance: Quasi-continuous airborne magnetic resonance
profiling by using a helium-filled balloon. Geophysics 81(4), W119-W129,
doi:10.1190/geo2015-0467.1.

[docstring: pygimli.physics.sNMR.mrsprofile.MultiFOP.__init__ (pygimli/physics/sNMR/mrsprofile.py, line 23)]
signature: def __init__(self, mrsAll, nlay=3):

Initialise a multi-sounding joint forward operator.

Parameters
----------
mrsAll : list of MRS
    MRS objects, one per sounding location.
nlay : int
    Number of layers for the 1-D block model.

[docstring: pygimli.physics.sNMR.mrsprofile.MultiFOP.response (pygimli/physics/sNMR/mrsprofile.py, line 40)]
signature: def response(self, model):

compute response by concatenating individual responses.

[docstring: pygimli.physics.sNMR.mrsprofile.JointMRSModelling (pygimli/physics/sNMR/mrsprofile.py, line 48)]
signature: class JointMRSModelling(MRS1dBlockQTModelling):

MRS Laterally constrained modelling based on BlockMatrices.

[docstring: pygimli.physics.sNMR.mrsprofile.JointMRSModelling.__init__ (pygimli/physics/sNMR/mrsprofile.py, line 51)]
signature: def __init__(self, mrs, nlay=2, verbose=False):

Parameters: FDEM data class and number of layers

[docstring: pygimli.physics.sNMR.mrsprofile.JointMRSModelling.response (pygimli/physics/sNMR/mrsprofile.py, line 59)]
signature: def response(self, model):

response function (all responses together)

[docstring: pygimli.physics.sNMR.mrsprofile.MRSLCI (pygimli/physics/sNMR/mrsprofile.py, line 66)]
signature: class MRSLCI(pg.core.ModellingBase):

MRS Laterally constrained modelling based on BlockMatrices.

[docstring: pygimli.physics.sNMR.mrsprofile.MRSLCI.__init__ (pygimli/physics/sNMR/mrsprofile.py, line 69)]
signature: def __init__(self, profile, nlay=2, verbose=False):

Parameters: FDEM data class and number of layers

[docstring: pygimli.physics.sNMR.mrsprofile.MRSLCI.response (pygimli/physics/sNMR/mrsprofile.py, line 94)]
signature: def response(self, model):

cut-together forward responses of all soundings

[docstring: pygimli.physics.sNMR.mrsprofile.MRSLCI.createJacobian (pygimli/physics/sNMR/mrsprofile.py, line 104)]
signature: def createJacobian(self, model):

fill individual blocks of Block-Jacobian matrix 

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile (pygimli/physics/sNMR/mrsprofile.py, line 112)]
signature: class MRSprofile:

Manager class for several MRS data along a profile for joint inversion.

Attributes
----------
mrs: list of MRS objects (single soundings)
x: list of positions for the soundings


Methods
-------
load - load mrs files from a directory

set X - set x vector

showData - show MRS data

independentBlock1dInversion - perform independent 1D block inversion

block1dInversion - 1D block inversion of all data sets together

blockLCInversion - 1D block laterally constrained inversion of all data

printFits - print total misfit (chi^2, rms) and individual values

showModel - show LCI model

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.__init__ (pygimli/physics/sNMR/mrsprofile.py, line 140)]
signature: def __init__(self, filename=None, x=None, dx=1, x0=0, **kwargs):

Initialize profile object by mrs objects and optional positions.

Arguments
---------
filename : list of str | str
    list of files OR filenames(with wildcard '*') OR directory to load
x : iterable
    position vector of individual soundings
x0 : float [0]
    starting position
dx : position [1]
    position increment

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.setX (pygimli/physics/sNMR/mrsprofile.py, line 184)]
signature: def setX(self, x=None, x0=0, dx=1):

define positions for soundings and sort accordingly

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.load (pygimli/physics/sNMR/mrsprofile.py, line 193)]
signature: def load(self, filenames, **kwargs):

load mrs files in a list of (single) MRS handlers
filename can be a list of mrsi files or a directory to search
Additional parameters: usereal, mint, maxt (see MRS.load)

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.loadKernel (pygimli/physics/sNMR/mrsprofile.py, line 200)]
signature: def loadKernel(self, kernelfile):

load one kernel file for all soundings 

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.showData (pygimli/physics/sNMR/mrsprofile.py, line 207)]
signature: def showData(self, figsize=(15, 10), nc=0, nr=0, clim=None):

show all data cubes in subplots

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.showInitialValues (pygimli/physics/sNMR/mrsprofile.py, line 223)]
signature: def showInitialValues(self):

show initial values of whole profile 

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.independentBlock1dInversion (pygimli/physics/sNMR/mrsprofile.py, line 235)]
signature: def independentBlock1dInversion(self, nlay=2, lam=100, startModel=None):

Independent inversion of all soundings.

Parameters
----------
nlay : int [2]
    number of layers
lam : float
    regularization parameter
startModel : array/vector
    starting model (see MRS.run parameters)

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.block1dInversionOld (pygimli/physics/sNMR/mrsprofile.py, line 270)]
signature: def block1dInversionOld(self, nlay=2, startModel=None, verbose=True, uncertainty=False, **kwargs):

Invert all data together by one 1D model (variant 1 - all equal).

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.block1dInversion (pygimli/physics/sNMR/mrsprofile.py, line 290)]
signature: def block1dInversion(self, nlay=2, lam=100.0, show=False, verbose=True, uncertainty=False):

Invert all data together by a 1D model (more general solution).

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.show1dModel (pygimli/physics/sNMR/mrsprofile.py, line 331)]
signature: def show1dModel(self):

Show 1D model (e.g. of joint block inversion).

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.blockLCInversion (pygimli/physics/sNMR/mrsprofile.py, line 335)]
signature: def blockLCInversion(self, nlay=2, startModel=None, **kwargs):

Laterally constrained (piece-wise 1D) block inversion.

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.printFits (pygimli/physics/sNMR/mrsprofile.py, line 378)]
signature: def printFits(self):

Show single fits and total fit.

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.showWC (pygimli/physics/sNMR/mrsprofile.py, line 388)]
signature: def showWC(self, wlim=(0, 0.5), ax=None, cmap='Spectral', title='$\\theta$ (-)'):

Show water content distribution as stitched model section.

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.showT2 (pygimli/physics/sNMR/mrsprofile.py, line 400)]
signature: def showT2(self, tlim=(0.05, 0.5), ax=None, cmap='Spectral', title='$T_2^*$ (s)'):

Show relaxation time distribution as stitched model section.

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.showFits (pygimli/physics/sNMR/mrsprofile.py, line 412)]
signature: def showFits(self, ax=None):

Show chi-square and rms fits of individual soundings.

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.showModel (pygimli/physics/sNMR/mrsprofile.py, line 424)]
signature: def showModel(self, showFit=0, cmap='Spectral', figsize=(13, 12), wlim=(0, 0.5), tlim=(0.05, 0.5)):

Show 2d model as stitched 1d models along with fit.

[docstring: pygimli.physics.sNMR.mrsprofile.MRSprofile.saveFigs (pygimli/physics/sNMR/mrsprofile.py, line 443)]
signature: def saveFigs(self, basename='out', extension='pdf'):

Save all figures to (pdf) files.
