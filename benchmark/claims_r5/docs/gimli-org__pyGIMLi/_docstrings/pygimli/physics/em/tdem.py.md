# Docstrings from pygimli/physics/em/tdem.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.em.tdem (pygimli/physics/em/tdem.py, line 1)]
signature: module pygimli.physics.em.tdem

Time Domain Electromagnetics (TDEM) functions and class.

[docstring: pygimli.physics.em.tdem.rhoafromU (pygimli/physics/em/tdem.py, line 13)]
signature: def rhoafromU(U, t, Tx, current=1.0, Rx=None):

Apparent resistivity curve from classical TEM (U or dB/dt).

rhoafromU(U/I, t, TXarea[, RXarea])

.. math::

    \rho_a = ( A_{Rx} *A_{Tx} * \mu_0 / 20 / (U/I) )^2/3*t^{-5/3}*4e-7

[docstring: pygimli.physics.em.tdem.rhoafromB (pygimli/physics/em/tdem.py, line 32)]
signature: def rhoafromB(B, t, Tx, current=1):

Apparent resistivity from B-field TEM.

.. math::

    \rho_a = ( (A_{Tx}*I*\mu_0 ) / (30B) )^2/3 * 4e-7 / t

[docstring: pygimli.physics.em.tdem.TxArea (pygimli/physics/em/tdem.py, line 45)]
signature: def TxArea(snd):

Effective transmitter area.

[docstring: pygimli.physics.em.tdem.RxArea (pygimli/physics/em/tdem.py, line 55)]
signature: def RxArea(snd):

Return effective receiver area.

[docstring: pygimli.physics.em.tdem.get_rhoa (pygimli/physics/em/tdem.py, line 67)]
signature: def get_rhoa(snd, cal=2.6e-07, corrramp=False, verbose=False):

Compute apparent resistivity from sounding (usf) dict.

[docstring: pygimli.physics.em.tdem.readusffile (pygimli/physics/em/tdem.py, line 108)]
signature: def readusffile(filename, stripnoise=True):

Read data from single USF (universal sounding file) file.

Examples
--------
    DATA = readusffile(filename)
    DATA = readusffile(filename, DATA) will append to DATA

[docstring: pygimli.physics.em.tdem.readusffiles (pygimli/physics/em/tdem.py, line 175)]
signature: def readusffiles(filenames):

Read all soundings data from a list of usf files.

Example
-------
    DATA = readusffiles(filenames)

[docstring: pygimli.physics.em.tdem.readTEMfastFile (pygimli/physics/em/tdem.py, line 196)]
signature: def readTEMfastFile(temfile):

ReadTEMfastFile(filename) reads TEM-fast file into usf sounding.

[docstring: pygimli.physics.em.tdem.readUniKTEMData (pygimli/physics/em/tdem.py, line 221)]
signature: def readUniKTEMData(filename):

Read TEM data format of University of Cologne.

[docstring: pygimli.physics.em.tdem.readSiroTEMData (pygimli/physics/em/tdem.py, line 241)]
signature: def readSiroTEMData(fname):

Read TEM data from siroTEM instrument dump.

Example
-------
    DATA = readSiroTEMData(filename)
    .. list of soundings with USF and siro-specific keys

[docstring: pygimli.physics.em.tdem.getname (pygimli/physics/em/tdem.py, line 325)]
signature: def getname(snd):

Generate label name from filename entry.

[docstring: pygimli.physics.em.tdem.TDEM (pygimli/physics/em/tdem.py, line 335)]
signature: class TDEM:

TEM class mainly for holding data etc.

[docstring: pygimli.physics.em.tdem.TDEM.__init__ (pygimli/physics/em/tdem.py, line 340)]
signature: def __init__(self, filename=None):

Initialize class and (optionally) load data.

[docstring: pygimli.physics.em.tdem.TDEM.load (pygimli/physics/em/tdem.py, line 348)]
signature: def load(self, filename):

Road data from usf, txt (siroTEM), tem (TEMfast) or UniK file.

[docstring: pygimli.physics.em.tdem.TDEM.__repr__ (pygimli/physics/em/tdem.py, line 361)]
signature: def __repr__(self):

Return string representation.

[docstring: pygimli.physics.em.tdem.TDEM.showInfos (pygimli/physics/em/tdem.py, line 365)]
signature: def showInfos(self):

Show class infos.

[docstring: pygimli.physics.em.tdem.TDEM.gather (pygimli/physics/em/tdem.py, line 369)]
signature: def gather(self, token):

Collect item from all soundings.

[docstring: pygimli.physics.em.tdem.TDEM.filterSoundings (pygimli/physics/em/tdem.py, line 379)]
signature: def filterSoundings(self, token, value):

Filter all values matching a certain token.

[docstring: pygimli.physics.em.tdem.TDEM.filterData (pygimli/physics/em/tdem.py, line 389)]
signature: def filterData(self, token, vmin=0, vmax=9e+99):

Filter all sounding data according to criterion.

[docstring: pygimli.physics.em.tdem.TDEM.plotTransients (pygimli/physics/em/tdem.py, line 397)]
signature: def plotTransients(self, ax=None, **kwargs):

Plot all transients into one window.

[docstring: pygimli.physics.em.tdem.TDEM.plotRhoa (pygimli/physics/em/tdem.py, line 433)]
signature: def plotRhoa(self, ax=None, ploterror=False, corrramp=False, **kwargs):

Plot all apparent resistivity curves into one window.

[docstring: pygimli.physics.em.tdem.TDEM.__call__ (pygimli/physics/em/tdem.py, line 459)]
signature: def __call__(self, i=0):

Return a single sounding.

[docstring: pygimli.physics.em.tdem.TDEM.__getitem__ (pygimli/physics/em/tdem.py, line 463)]
signature: def __getitem__(self, i=0):

Return a single sounding.

[docstring: pygimli.physics.em.tdem.TDEM.invert (pygimli/physics/em/tdem.py, line 467)]
signature: def invert(self, nr=0, nlay=4, thickness=None, errorFloor=0.05):

Do inversion.

[docstring: pygimli.physics.em.tdem.TDEM.stackAll (pygimli/physics/em/tdem.py, line 481)]
signature: def stackAll(self, tmin=0, tmax=100):

Stack all measurements yielding a new TDEM class instance.

[docstring: pygimli.physics.em.tdem.TDEMSmoothModelling (pygimli/physics/em/tdem.py, line 513)]
signature: class TDEMSmoothModelling(MeshModelling):

Occam-style (smooth) inversion.

[docstring: pygimli.physics.em.tdem.TDEMSmoothModelling.__init__ (pygimli/physics/em/tdem.py, line 516)]
signature: def __init__(self, thk, **kwargs):

Initialise the smooth TDEM forward operator.

Parameters
----------
thk : array-like
    Fixed layer thicknesses [m].  The number of layers equals
    ``len(thk) + 1``.
**kwargs :
    Forwarded to :class:`VMDTimeDomainModelling`.

[docstring: pygimli.physics.em.tdem.TDEMSmoothModelling.response (pygimli/physics/em/tdem.py, line 534)]
signature: def response(self, par):

Model response (forward modelling).
