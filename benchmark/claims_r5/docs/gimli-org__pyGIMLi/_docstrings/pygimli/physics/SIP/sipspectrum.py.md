# Docstrings from pygimli/physics/SIP/sipspectrum.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.SIP.sipspectrum (pygimli/physics/SIP/sipspectrum.py, line 1)]
signature: module pygimli.physics.SIP.sipspectrum

Spectral induced polarization (SIP) spectrum class and modules.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumModelling (pygimli/physics/SIP/sipspectrum.py, line 24)]
signature: class SpectrumModelling(ParameterModelling):

Modelling framework with an array of frequencies as data space.

Attributes
----------
params: dict
function: callable
complex: bool

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumModelling.__init__ (pygimli/physics/SIP/sipspectrum.py, line 35)]
signature: def __init__(self, funct=None, **kwargs):

Initialize.

Parameters
----------
func : function
    modelling function
complex : bool
    complex function
frequencies : iterable
    frequency vector

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumModelling.complex (pygimli/physics/SIP/sipspectrum.py, line 53)]
signature: def complex(self):

Return if spectrum is complex.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumModelling.freqs (pygimli/physics/SIP/sipspectrum.py, line 62)]
signature: def freqs(self):

Return frequency vector.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumModelling.response (pygimli/physics/SIP/sipspectrum.py, line 73)]
signature: def response(self, params):

Model response.

Parameters
----------
params : iterable
    model

Returns
-------
array_like
    model response vector

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumModelling.drawData (pygimli/physics/SIP/sipspectrum.py, line 92)]
signature: def drawData(self, ax, data, err=None, **kwargs):

Draw data.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager (pygimli/physics/SIP/sipspectrum.py, line 103)]
signature: class SpectrumManager(MethodManager):

Manager to work with spectra data.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager.__init__ (pygimli/physics/SIP/sipspectrum.py, line 106)]
signature: def __init__(self, fop=None, **kwargs):

Set up spectrum manager.

Parameters
----------
fop : pg.Modelling operator, optional
    Forward operator. The default is None.
**kwargs : TYPE
    passed to SpectrumManager.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager.setFunct (pygimli/physics/SIP/sipspectrum.py, line 120)]
signature: def setFunct(self, fop, **kwargs):

Set forward modelling function.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager.createForwardOperator (pygimli/physics/SIP/sipspectrum.py, line 125)]
signature: def createForwardOperator(self, **kwargs):

Create a Forward operator.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager.createInversionFramework (pygimli/physics/SIP/sipspectrum.py, line 133)]
signature: def createInversionFramework(self, **kwargs):

Create inversion framework.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager.simulate (pygimli/physics/SIP/sipspectrum.py, line 137)]
signature: def simulate(self):

Make a simulation.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager.setData (pygimli/physics/SIP/sipspectrum.py, line 141)]
signature: def setData(self, freqs=None, amp=None, phi=None, eAmp=0.03, ePhi=0.001):

Set data for chosen sip model.

Parameters
----------
freqs: iterable
    Array-like frequencies.
amp: iterable
    Array-like amplitudes to work with.
phi: iterable
    Array-like phase angles to work with.
eAmp: float|iterable
    Relative error for amplitudes.
ePhi: float|iterable
    Absolute error for phase angles.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager._ensureData (pygimli/physics/SIP/sipspectrum.py, line 172)]
signature: def _ensureData(self, data):

Check data validity.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager._ensureError (pygimli/physics/SIP/sipspectrum.py, line 191)]
signature: def _ensureError(self, err, dataVals=None):

Check data validity.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager.invert (pygimli/physics/SIP/sipspectrum.py, line 209)]
signature: def invert(self, data=None, f=None, **kwargs):

Invert the spectrum.

[docstring: pygimli.physics.SIP.sipspectrum.SpectrumManager.showResult (pygimli/physics/SIP/sipspectrum.py, line 229)]
signature: def showResult(self):

Show resulting data.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum (pygimli/physics/SIP/sipspectrum.py, line 244)]
signature: class SIPSpectrum:

SIP spectrum data analysis.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.__init__ (pygimli/physics/SIP/sipspectrum.py, line 247)]
signature: def __init__(self, filename=None, unify=False, onlydown=True, f=None, amp=None, phi=None, k=1, sort=True, basename='new', **kwargs):

Init SIP class with either filename to read or data vectors.

Examples
--------
>>> #sip = SIPSpectrum('sipexample.txt', unify=True) # unique f values
>>> #sip = SIPSpectrum(f=f, amp=R, phi=phase, basename='new')

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.__repr__ (pygimli/physics/SIP/sipspectrum.py, line 292)]
signature: def __repr__(self):

Human readable string representation of the class.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.loadData (pygimli/physics/SIP/sipspectrum.py, line 300)]
signature: def loadData(self, filename, **kwargs):

Import spectral data.

Import Data and try to assume the file format.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.unifyData (pygimli/physics/SIP/sipspectrum.py, line 347)]
signature: def unifyData(self, onlydown=False):

Unify data (only one value per frequency) by mean or selection.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.sortData (pygimli/physics/SIP/sipspectrum.py, line 373)]
signature: def sortData(self):

Sort data along increasing frequency (e.g. useful for KK).

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.cutF (pygimli/physics/SIP/sipspectrum.py, line 383)]
signature: def cutF(self, fcut=1e+99, down=False):

Cut (delete) frequencies above a certain value fcut.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.omega (pygimli/physics/SIP/sipspectrum.py, line 402)]
signature: def omega(self):

Angular frequency.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.realimag (pygimli/physics/SIP/sipspectrum.py, line 406)]
signature: def realimag(self, cond=False):

Real and imaginary part of resistivity/conductivity (cond=True).

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.zNorm (pygimli/physics/SIP/sipspectrum.py, line 411)]
signature: def zNorm(self):

Normalize real (difference) and imag. z :cite:`NordsiekWel2008`.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.showPhase (pygimli/physics/SIP/sipspectrum.py, line 419)]
signature: def showPhase(self, ax=None, **kwargs):

Plot phase spectrum (-phi over frequency).

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.showData (pygimli/physics/SIP/sipspectrum.py, line 428)]
signature: def showData(self, reim=False, znorm=False, cond=False, nrows=2, ax=None, **kwargs):

Show amplitude and phase spectrum in two subplots.

Parameters
----------
reim : bool
    show real/imaginary part instead of amplitude/phase

znorm : bool (true forces reim)
    use normalized real/imag parts after Nordsiek&Weller (2008)

nrows - use nrows subplots (default=2)

Returns
-------
fig, ax : mpl.figure, mpl.axes array

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.getKK (pygimli/physics/SIP/sipspectrum.py, line 467)]
signature: def getKK(self, use0=False):

Compute Kramers-Kronig impedance values (re->im and im->re).

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.getPhiKK (pygimli/physics/SIP/sipspectrum.py, line 482)]
signature: def getPhiKK(self, use0=False):

Compute phase from Kramers-Kronig quantities.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.showDataKK (pygimli/physics/SIP/sipspectrum.py, line 488)]
signature: def showDataKK(self, use0=False):

Show data as real/imag subplots along with Kramers-Kronig curves.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.checkCRKK (pygimli/physics/SIP/sipspectrum.py, line 501)]
signature: def checkCRKK(self, useEps=False, use0=False, ax=None):

Check coupling removal (CR) by Kramers-Kronig (KK) relation.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.showPolarPlot (pygimli/physics/SIP/sipspectrum.py, line 519)]
signature: def showPolarPlot(self, cond=False):

Show data in a polar plot (imaginary vs. real parts).

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.epsilonR (pygimli/physics/SIP/sipspectrum.py, line 534)]
signature: def epsilonR(self):

Calculate relative permittivity from imaginary conductivity.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.determineEpsilon (pygimli/physics/SIP/sipspectrum.py, line 540)]
signature: def determineEpsilon(self, mode=0, sigmaR=None, sigmaI=None):

Retrieve frequency-independent epsilon for f->Inf.

Parameters
----------
mode : int
    Operation mode:
        =0 - extrapolate using two highest frequencies (default)
        <0 - take last -n frequencies
        >0 - take n-th frequency
sigmaR/sigmaI : float
    real and imaginary conductivity (if not given take data)

Returns
-------
er : float
    relative permittivity (epsilon) value (dimensionless)

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.removeEpsilonEffect (pygimli/physics/SIP/sipspectrum.py, line 577)]
signature: def removeEpsilonEffect(self, er=None, mode=0):

Remove effect of (constant high-frequency) epsilon from sigma.

Parameters
----------
er : float
    relative epsilon to correct for (else automatically determined)
mode : int
    automatic epsilon determination mode (see determineEpsilon)

Returns
-------
er : float
    determined permittivity (see determineEpsilon)

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.fitCCPhi (pygimli/physics/SIP/sipspectrum.py, line 604)]
signature: def fitCCPhi(self, ePhi=0.001, lam=1000.0, mpar=(0, 0, 1), taupar=(0, 1e-05, 100), cpar=(0.3, 0, 1), verbose=False):

Fit a Cole-Cole term (to phase only).

Parameters
----------
ePhi : float
    absolute error of phase angle
lam : float
    regularization parameter
mpar, taupar, cpar : list[3]
    inversion parameters (starting value, lower bound, upper bound)
    for Cole-Cole parameters (m, tau, c) and EM relaxation time (em)

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.fit2CCPhi (pygimli/physics/SIP/sipspectrum.py, line 631)]
signature: def fit2CCPhi(self, ePhi=0.001, lam=1000.0, mpar=(0, 0, 1), taupar1=(0, 1e-05, 1), taupar2=(0, 0.1, 1000), cpar=(0.5, 0, 1), verbose=False):

Fit two Cole-Cole terms (to phase only).

Parameters
----------
ePhi : float
    absolute error of phase angle
lam : float
    regularization parameter
mpar : list[3]
    starting value, lower bound, upper bound for chargeability
taupar1 / taupar2 : list[3]
    starting value, lower bound, upper bound for 2 time constants
cpar1 / cpar2 : list[3]
    starting value, lower bound, upper bound for 2 relaxation exponents

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.fitCCEM (pygimli/physics/SIP/sipspectrum.py, line 664)]
signature: def fitCCEM(self, ePhi=0.001, lam=1000.0, remove=True, mpar=(0.2, 0, 1), taupar=(0.01, 1e-05, 100), cpar=(0.25, 0, 1), empar=(1e-07, 1e-09, 1e-05), verbose=False):

Fit a Cole-Cole term with additional EM term to phase.

Parameters
----------
ePhi : float
    absolute error of phase angle
lam : float
    regularization parameter
remove: bool
    remove EM term from data
mpar, taupar, cpar, empar : list[3]
    inversion parameters (starting value, lower bound, upper bound)
    for Cole-Cole parameters (m, tau, c) and EM relaxation time (em)

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.fitColeCole (pygimli/physics/SIP/sipspectrum.py, line 689)]
signature: def fitColeCole(self, useCond=False, **kwargs):

Fit a Cole-Cole model to the phase data.

Parameters
----------
useCond : bool
    use conductivity form of Cole-Cole model instead of resistivity
error : float [0.01]
    absolute phase error
lam : float [1000]
    initial regularization parameter
mpar : tuple/list (0, 0, 1)
    inversion parameters for chargeability: start, lower, upper bound
taupar : tuple/list (1e-2, 1e-5, 100)
    inversion parameters for time constant: start, lower, upper bound
cpar : tuple/list (0.25, 0, 1)
    inversion parameters for Cole exponent: start, lower, upper bound

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.fitDoubleColeCole (pygimli/physics/SIP/sipspectrum.py, line 715)]
signature: def fitDoubleColeCole(self, ePhi=0.001, eAmp=0.01, lam=1000.0, robust=False, verbose=True, useRho=True, useMult=False, aphi=True, mpar1=(0.2, 0, 1), mpar2=(0.2, 0, 1), tauRho=True, taupar1=(0.01, 1e-05, 100), taupar2=(0.0001, 1e-05, 100), cpar1=(0.5, 0, 1), cpar2=(0.5, 0, 1)):

Fit double Cole-Cole term to complex resistivity or phase.

Parameters
----------
ePhi : float [0.001]
    absolute error of phase angle in rad
eAmp : float [0.01 = 1%]
    absolute error of phase angle
lam : float
    regularization parameter
robust : bool [False]
    use robustData (L1 norm on data side)
useRho : bool [True]
    Cole-Cole defined for impedance/resistivity, otherwise conductivity
useMult : bool [False]
    the two terms are combined as product (otherwise sum)
tauRho : bool [False]
    in case of useRho=False the time constant is defined like for rho
mpar1/2, taupar1/2, cpar1/2 : list[3]
    inversion parameters (starting value, lower bound, upper bound)
    for Cole-Cole parameters (m, tau, c)

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.fitDebyeModel (pygimli/physics/SIP/sipspectrum.py, line 785)]
signature: def fitDebyeModel(self, ePhi=0.001, lam=1000.0, lamFactor=0.8, tau=None, mint=None, maxt=None, nt=None, useComplex=True, showFit=False, verbose=False, **kwargs):

Fit a (smooth) continuous Debye model (Debye decomposition).

Parameters
----------
ePhi : float
    absolute error of phase angle
lam : float
    regularization parameter
lamFactor : float
    regularization factor for subsequent iterations
mint/maxt : float
    minimum/maximum tau values to use (else automatically from f)
nt : int
    number of tau values (default number of frequencies * 2)
new : bool
    new implementation (experimental)
showFit : bool
    show fit
cType : int
    constraint type (1/2=smoothness 1st/2nd order, 0=minimum norm)
phi : iterable
    use phi instead of self.phi

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.totalChargeability (pygimli/physics/SIP/sipspectrum.py, line 873)]
signature: def totalChargeability(self):

Total chargeability (sum) from Debye curve.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.logMeanTau (pygimli/physics/SIP/sipspectrum.py, line 877)]
signature: def logMeanTau(self):

Mean logarithmic relaxation time (50% cumulative log curve).

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.createDecay (pygimli/physics/SIP/sipspectrum.py, line 881)]
signature: def createDecay(self, t=None):

Create decay from Debye decomposition.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.showAll (pygimli/physics/SIP/sipspectrum.py, line 889)]
signature: def showAll(self, save=False, ax=None):

Plot spectrum, Cole-Cole fit and Debye distribution.

[docstring: pygimli.physics.SIP.sipspectrum.SIPSpectrum.saveFigures (pygimli/physics/SIP/sipspectrum.py, line 960)]
signature: def saveFigures(self, name=None, ext='pdf'):

Save all existing figures to files using file basename.

[docstring: pygimli.physics.SIP.sipspectrum.run_SIPSPectrum (pygimli/physics/SIP/sipspectrum.py, line 970)]
signature: def run_SIPSPectrum(myfile):

Run typical SIP spectrum workflow for a given file.
