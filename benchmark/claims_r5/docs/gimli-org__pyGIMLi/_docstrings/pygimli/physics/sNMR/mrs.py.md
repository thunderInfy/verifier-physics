# Docstrings from pygimli/physics/sNMR/mrs.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.sNMR.mrs (pygimli/physics/sNMR/mrs.py, line 1)]
signature: module pygimli.physics.sNMR.mrs

Magnetic resonance sounding module.

[docstring: pygimli.physics.sNMR.mrs.MRS (pygimli/physics/sNMR/mrs.py, line 21)]
signature: class MRS:

Magnetic resonance sounding (MRS) manager class.

Attributes
----------
t, q : ndarray - time and pulse moment vectors

data, error : 2d ndarray - data and error cubes

K, z : ndarray - (complex) kernel and its vertical discretization

model, modelL, modelU : vectors - model vector and lower/upper bound to it

Methods
-------
loadMRSI - load MRSI (MRSmatlab format) data

showCube - show any data/error/misfit as data cube (over q and t)

showDataAndError - show data and error cubes

showKernel - show Kernel matrix

createFOP - create forward operator

createInv - create pygimli Inversion instance

run - run block-mono (alternatively smooth-mono) inversion (with bootstrap)

calcMCM - compute model covariance matrix and thus uncertainties

splitModel - return thickness, water content and T2* time from vector

showResult/showResultAndFit - show inversion result (with fit)

runEA - run evolutionary algorithm (GA, PSO etc.) using inspyred

plotPopulation - plot final population of an EA run

[docstring: pygimli.physics.sNMR.mrs.MRS.__init__ (pygimli/physics/sNMR/mrs.py, line 61)]
signature: def __init__(self, name=None, verbose=True, **kwargs):

MRS init with optional data load from mrsi file.

Arguments
---------
name: string
    Filename with load data and kernel (`*`.mrsi) or just
    data (`*`.mrsd)
verbose: bool
    be verbose

Keyword Args
------------
**kwargs
    see :func:`MRS.loadMRSI`.

[docstring: pygimli.physics.sNMR.mrs.MRS.__repr__ (pygimli/physics/sNMR/mrs.py, line 103)]
signature: def __repr__(self):

String representation.

[docstring: pygimli.physics.sNMR.mrs.MRS.loadDataNPZ (pygimli/physics/sNMR/mrs.py, line 113)]
signature: def loadDataNPZ(self, filename, **kwargs):

Load data and kernel from numpy gzip packed file.

The npz file contains the fields: q, t, D, (E), z, K

[docstring: pygimli.physics.sNMR.mrs.MRS.loadKernelNPZ (pygimli/physics/sNMR/mrs.py, line 139)]
signature: def loadKernelNPZ(self, filename, **kwargs):

Load data and kernel from numpy gzip packed file.

The npz file contains the fields: q, t, D, (E), z, K

[docstring: pygimli.physics.sNMR.mrs.MRS.loadMRSI (pygimli/physics/sNMR/mrs.py, line 150)]
signature: def loadMRSI(self, filename, **kwargs):

Load data, error and kernel from mrsi or mrsd file

Parameters
----------
usereal : bool [False]
    use real parts (after data rotation) instead of amplitudes
mint/maxt : float [0.0/2.0]
    minimum/maximum time to restrict time series

[docstring: pygimli.physics.sNMR.mrs.MRS.checkData (pygimli/physics/sNMR/mrs.py, line 204)]
signature: def checkData(self, **kwargs):

Check data and retrieve data and error vector.

[docstring: pygimli.physics.sNMR.mrs.MRS.loadMRSD (pygimli/physics/sNMR/mrs.py, line 246)]
signature: def loadMRSD(self, filename, usereal=False, mint=0.0, maxt=2.0):

Load mrsd (MRS data) file: not really used as in MRSD.

[docstring: pygimli.physics.sNMR.mrs.MRS.loadDataCube (pygimli/physics/sNMR/mrs.py, line 262)]
signature: def loadDataCube(self, filename='datacube.dat'):

Load data cube from single ascii file (old stuff)

[docstring: pygimli.physics.sNMR.mrs.MRS.loadErrorCube (pygimli/physics/sNMR/mrs.py, line 269)]
signature: def loadErrorCube(self, filename='errorcube.dat'):

Load error cube from a single ascii file (old stuff).

[docstring: pygimli.physics.sNMR.mrs.MRS.loadKernel (pygimli/physics/sNMR/mrs.py, line 279)]
signature: def loadKernel(self, name=''):

Load kernel matrix from mrsk or two bmat files.

[docstring: pygimli.physics.sNMR.mrs.MRS.loadZVector (pygimli/physics/sNMR/mrs.py, line 295)]
signature: def loadZVector(self, filename='zkernel.vec'):

Load the kernel vertical discretisation (z) vector.

[docstring: pygimli.physics.sNMR.mrs.MRS.loadDir (pygimli/physics/sNMR/mrs.py, line 299)]
signature: def loadDir(self, dirname):

Load several standard files from dir (old Borkum stage).

[docstring: pygimli.physics.sNMR.mrs.MRS.showCube (pygimli/physics/sNMR/mrs.py, line 309)]
signature: def showCube(self, ax=None, vec=None, islog=None, clim=None, clab=None):

Plot any data (or response, error, misfit) cube nicely.

[docstring: pygimli.physics.sNMR.mrs.MRS.showDataAndError (pygimli/physics/sNMR/mrs.py, line 356)]
signature: def showDataAndError(self, figsize=(10, 8), show=False):

Show data cube along with error cube.

[docstring: pygimli.physics.sNMR.mrs.MRS.showKernel (pygimli/physics/sNMR/mrs.py, line 366)]
signature: def showKernel(self, ax=None):

Show the kernel as matrix (Q over z).

[docstring: pygimli.physics.sNMR.mrs.MRS.createFOP (pygimli/physics/sNMR/mrs.py, line 393)]
signature: def createFOP(nlay, K, z, t):

Create forward operator instance.

[docstring: pygimli.physics.sNMR.mrs.MRS.setBoundaries (pygimli/physics/sNMR/mrs.py, line 398)]
signature: def setBoundaries(self):

Set parameter boundaries for inversion.

[docstring: pygimli.physics.sNMR.mrs.MRS.createInv (pygimli/physics/sNMR/mrs.py, line 405)]
signature: def createInv(self, nlay=3, lam=100.0, verbose=True, **kwargs):

Create inversion instance (and fop if necessary with nlay).

[docstring: pygimli.physics.sNMR.mrs.MRS.simulate (pygimli/physics/sNMR/mrs.py, line 419)]
signature: def simulate(model, K, z, t):

Do synthetic modelling.

[docstring: pygimli.physics.sNMR.mrs.MRS.invert (pygimli/physics/sNMR/mrs.py, line 425)]
signature: def invert(self, nlay=3, lam=100.0, startvec=None, verbose=True, uncertainty=False, **kwargs):

Easiest variant doing all (create fop and inv) in one call.

[docstring: pygimli.physics.sNMR.mrs.MRS.run (pygimli/physics/sNMR/mrs.py, line 438)]
signature: def run(self, verbose=True, uncertainty=False, **kwargs):

Easiest variant doing all (create fop and inv) in one call.

[docstring: pygimli.physics.sNMR.mrs.MRS.splitModel (pygimli/physics/sNMR/mrs.py, line 449)]
signature: def splitModel(self, model=None):

Split model vector into d, theta and T2*.

[docstring: pygimli.physics.sNMR.mrs.MRS.result (pygimli/physics/sNMR/mrs.py, line 459)]
signature: def result(self):

Return block model results (thk, wc and T2 vectors).

[docstring: pygimli.physics.sNMR.mrs.MRS.showResult (pygimli/physics/sNMR/mrs.py, line 463)]
signature: def showResult(self, figsize=(10, 8), save='', fig=None, ax=None):

Show theta(z) and T2*(z) (+uncertainties if there).

[docstring: pygimli.physics.sNMR.mrs.MRS.showResultAndFit (pygimli/physics/sNMR/mrs.py, line 483)]
signature: def showResultAndFit(self, figsize=(12, 10), save='', plotmisfit=False, maxdep=0, clim=None):

Show ec(z), T2*(z), data and model response.

[docstring: pygimli.physics.sNMR.mrs.MRS.saveResult (pygimli/physics/sNMR/mrs.py, line 524)]
signature: def saveResult(self, filename):

Save inversion result to column text file for later use.

[docstring: pygimli.physics.sNMR.mrs.MRS.loadResult (pygimli/physics/sNMR/mrs.py, line 540)]
signature: def loadResult(self, filename):

Load inversion result from column file.

[docstring: pygimli.physics.sNMR.mrs.MRS.calcMCM (pygimli/physics/sNMR/mrs.py, line 557)]
signature: def calcMCM(self):

Compute linear model covariance matrix.

[docstring: pygimli.physics.sNMR.mrs.MRS.calcMCMbounds (pygimli/physics/sNMR/mrs.py, line 570)]
signature: def calcMCMbounds(self):

Compute model bounds using covariance matrix diagonals.

[docstring: pygimli.physics.sNMR.mrs.MRS.genMod (pygimli/physics/sNMR/mrs.py, line 576)]
signature: def genMod(self, individual):

Generate (GA) model from random vector (0-1) using model bounds.

[docstring: pygimli.physics.sNMR.mrs.MRS.runEA (pygimli/physics/sNMR/mrs.py, line 584)]
signature: def runEA(self, nlay=None, eatype='GA', pop_size=100, num_gen=100, runs=1, mp_num_cpus=8, **kwargs):

Run evolutionary algorithm using the inspyred library

Parameters
----------
nlay : int [taken from classic fop if not given]
    number of layers
pop_size : int [100]
    population size
num_gen : int [100]
    number of generations
runs : int [pop_size*num_gen]
    number of independent runs (with random population)
eatype : string ['GA']
    algorithm, choose among:
        'GA' - Genetic Algorithm [default]
        'SA' - Simulated Annealing
        'DEA' - Discrete Evolutionary Algorithm
        'PSO' - Particle Swarm Optimization
        'ACS' - Ant Colony Strategy
        'ES' - Evolutionary Strategy

[docstring: pygimli.physics.sNMR.mrs.MRS.plotPopulation (pygimli/physics/sNMR/mrs.py, line 696)]
signature: def plotPopulation(self, maxfitness=None, fitratio=1.05, savefile=True):

Plot fittest individuals (fitness<maxfitness) as 1d models

Parameters
----------
maxfitness : float
    maximum fitness value (absolute) OR
fitratio : float [1.05]
    maximum ratio to minimum fitness

[docstring: pygimli.physics.sNMR.mrs.MRS.plotEAstatistics (pygimli/physics/sNMR/mrs.py, line 742)]
signature: def plotEAstatistics(self, fname=None):

Plot EA statistics (best, worst, ...) over time.

[docstring: pygimli.physics.sNMR.mrs.MRS.saveFigs (pygimli/physics/sNMR/mrs.py, line 770)]
signature: def saveFigs(self, basename=None, extension='pdf'):

Save all figures to (pdf) files.
