# Docstrings from pygimli/physics/SIP/siptools.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.SIP.siptools (pygimli/physics/SIP/siptools.py, line 1)]
signature: module pygimli.physics.SIP.siptools

pygimli functions for dc resistivity / SIP data.

[docstring: pygimli.physics.SIP.siptools.astausgleich (pygimli/physics/SIP/siptools.py, line 12)]
signature: def astausgleich(ab2org, mn2org, rhoaorg):

Shift the branches of a dc sounding to generate a matching curve.

[docstring: pygimli.physics.SIP.siptools.loadSIPallData (pygimli/physics/SIP/siptools.py, line 34)]
signature: def loadSIPallData(filename, outnumpy=False):

Load SIP data with the columns ab/2,mn/2,rhoa and PHI.

with the corresponding frequencies in the first row.

[docstring: pygimli.physics.SIP.siptools.makeSlmData (pygimli/physics/SIP/siptools.py, line 61)]
signature: def makeSlmData(ab2, mn2, rhoa=None, filename=None):

Generate a pygimli data container from ab/2 and mn/2 array.

[docstring: pygimli.physics.SIP.siptools.showsounding (pygimli/physics/SIP/siptools.py, line 101)]
signature: def showsounding(ab2, rhoa, resp=None, mn2=None, islog=True, xlab=None):

Display a sounding curve (rhoa over ab/2) and an additional response.

[docstring: pygimli.physics.SIP.siptools.showsip1ddata (pygimli/physics/SIP/siptools.py, line 163)]
signature: def showsip1ddata(PHI, fr, ab2, mn2=None, cmax=None, ylab=True, cbar=True):

Display SIP phase data as image plot.

[docstring: pygimli.physics.SIP.siptools.showsip1dmodel (pygimli/physics/SIP/siptools.py, line 215)]
signature: def showsip1dmodel(M, tau, thk, res=None, z=None, cmin=None, cmax=None, islog=True):

Display an SIP Debye block model as image.

[docstring: pygimli.physics.SIP.siptools.DebyeModelling (pygimli/physics/SIP/siptools.py, line 281)]
signature: class DebyeModelling(pg.core.ModellingBase):

Forward operator for Debye decomposition.

[docstring: pygimli.physics.SIP.siptools.DebyeModelling.__init__ (pygimli/physics/SIP/siptools.py, line 284)]
signature: def __init__(self, fvec, tvec=None, zero=False, verbose=False):

Initialise the Debye decomposition forward operator.

Parameters
----------
fvec : array-like
    Measurement frequencies [Hz].
tvec : array-like, optional
    Relaxation times [s].  Defaults to five logarithmically-spaced
    values from 1e-4 to 1.
zero : bool
    If True, constrain the first and last relaxation times to zero.
verbose : bool
    Enable verbose output.

[docstring: pygimli.physics.SIP.siptools.DebyeModelling.response (pygimli/physics/SIP/siptools.py, line 313)]
signature: def response(self, par):

Phase spectrum as function of spectral chargeabilities.

[docstring: pygimli.physics.SIP.siptools.DebyeDecomposition (pygimli/physics/SIP/siptools.py, line 323)]
signature: def DebyeDecomposition(fr, phi, maxfr=None, tv=None, verbose=False, zero=False, err=0.00025, lam=10.0, blocky=False):

Debye decomposition of a phase spectrum.

[docstring: pygimli.physics.SIP.siptools.DoubleColeColeModelling (pygimli/physics/SIP/siptools.py, line 376)]
signature: class DoubleColeColeModelling(pg.core.ModellingBase):

Modelling using two Cole-Cole terms.

[docstring: pygimli.physics.SIP.siptools.DoubleColeColeModelling.__init__ (pygimli/physics/SIP/siptools.py, line 379)]
signature: def __init__(self, mesh, fvec, si=1.0, verbose=False):

Initialise the double Cole-Cole forward operator.

Parameters
----------
mesh : pg.Mesh
    1-D parameter mesh.
fvec : array-like
    Measurement frequencies [Hz].
si : float
    Surface impedance scaling factor (default 1.0).
verbose : bool
    Enable verbose output.

[docstring: pygimli.physics.SIP.siptools.DoubleColeColeModelling.response (pygimli/physics/SIP/siptools.py, line 397)]
signature: def response(self, par):

Phase response response of double Cole Cole model.

[docstring: pygimli.physics.SIP.siptools.ReadAndRemoveEM (pygimli/physics/SIP/siptools.py, line 411)]
signature: def ReadAndRemoveEM(filename, readsecond: bool=False, doplot: bool=False, dellast: bool=True, ePhi: float=0.5, ePerc: float=1, lam: float=2000):

Read res1file and remove EM effects using a double-Cole-Cole model.
