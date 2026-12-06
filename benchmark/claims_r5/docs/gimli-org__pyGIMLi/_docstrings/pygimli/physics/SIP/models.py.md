# Docstrings from pygimli/physics/SIP/models.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.SIP.models (pygimli/physics/SIP/models.py, line 1)]
signature: module pygimli.physics.SIP.models

Spectral induced polarization (SIP) relaxations models.

[docstring: pygimli.physics.SIP.models.ColeColeRho (pygimli/physics/SIP/models.py, line 9)]
signature: def ColeColeRho(f, rho, m, tau, c, a=1):

Backward compatibility.

[docstring: pygimli.physics.SIP.models.modelColeColeRho (pygimli/physics/SIP/models.py, line 15)]
signature: def modelColeColeRho(f, rho, m, tau, c, a=1):

Frequency-domain Cole-Cole impedance model after Pelton et al. (1978).

Frequency-domain Cole-Cole impedance model after Pelton et al. (1978)
:cite:`PeltonWarHal1978`

.. math::

    Z(\omega) & = \rho_0\left[1 - m \left(1 -
    \frac{1}{1+(\text{i}\omega\tau)^c}\right)\right] \\
    \quad \text{with}\quad m & = \frac{1}{1+\frac{\rho_0}{\rho_1}} \quad
    \text{and}\quad \omega =2\pi f

* :math:`Z(\omega)` - Complex impedance per 1A current injection
* :math:`f` - Frequency
* :math:`\rho_0` -- Background resistivity states the unblocked pore path
* :math:`\rho_1` -- Resistance of the solution in the blocked pore passages
* :math:`m` -- Chargeability after Seigel (1959) :cite:`Seigel1959` as
  being the ratio of voltage immediately after, to the voltage immediately
  before cessation of an infinitely long charging current.
* :math:`\tau` --
  'Time constant' relaxation time [s] for 1/e decay
* :math:`c` - Rate of charge accumulation.
  Cole-Cole exponent typically [0.1 .. 0.6]

Examples
--------
>>> import numpy as np
>>> import pygimli as pg
>>> from pygimli.physics.SIP import modelColeColeRho
>>> f = np.logspace(-2, 5, 100)
>>> m = np.linspace(0.1, 0.9, 5)
>>> tau = 0.01
>>> fImMin = 1/(tau*2*np.pi)
>>> fig, axs = pg.plt.subplots(1, 2)
>>> ax1 = axs[0]
>>> ax2 = axs[0].twinx()
>>> ax3 = axs[1]
>>> ax4 = axs[1].twinx()
>>> for i in range(len(m)):
...     Z = modelColeColeRho(f, rho=1, m=m[i], tau=tau, c=0.5)
...     _= ax1.loglog(f, np.abs(Z), color='black')
...     _= ax2.loglog(f, -np.angle(Z)*1000, color='b')
...     _= ax3.loglog(f, Z.real, color='g')
...     _= ax4.semilogx(f, Z.imag, color='r')
...     _= ax4.plot([fImMin, fImMin], [-0.2, 0.], color='r')
>>> _ = ax4.text(fImMin, -0.1, r"$f($min($Z''$))=$\frac{1}{2*\pi\tau}$", color='r')
>>> _ = ax4.text(0.1, -0.17, r"$f($min[$Z''$])=$\frac{1}{2\pi\tau}$", color='r')
>>> _ = ax1.set_ylabel('Amplitude $|Z(f)|$', color='black')
>>> _ = ax1.set_xlabel('Frequency $f$ [Hz]')
>>> _ = ax1.set_ylim(1e-2, 1)
>>> _ = ax2.set_ylabel(r'- Phase $\varphi$ [mrad]', color='b')
>>> _ = ax2.set_ylim(1, 1e3)
>>> _ = ax3.set_ylabel('re $Z(f)$', color='g')
>>> _ = ax4.set_ylabel('im $Z(f)$', color='r')
>>> _ = ax3.set_xlabel('Frequency $f$ [Hz]')
>>> _ = ax3.set_ylim(1e-2, 1)
>>> _ = ax4.set_ylim(-0.2, 0)
>>> pg.plt.show()

[docstring: pygimli.physics.SIP.models.ColeColeRhoDouble (pygimli/physics/SIP/models.py, line 82)]
signature: def ColeColeRhoDouble(f, rho, m1, t1, c1, m2, t2, c2):

Backward compatibility.

[docstring: pygimli.physics.SIP.models.modelColeColeRhoDouble (pygimli/physics/SIP/models.py, line 88)]
signature: def modelColeColeRhoDouble(f, rho, m1, t1, c1, m2, t2, c2, a=1, mult=False):

Frequency-domain double Cole-Cole resistivity (impedance) model.

Frequency-domain Double Cole-Cole impedance model returns the sum of
two Cole-Cole Models with a common amplitude.
Z = rho * (Z1(Cole-Cole) + Z2(Cole-Cole))

[docstring: pygimli.physics.SIP.models.ColeColeSigma (pygimli/physics/SIP/models.py, line 103)]
signature: def ColeColeSigma(f, sigma, m, tau, c, a=1):

Backward compatibility.

[docstring: pygimli.physics.SIP.models.modelColeColeSigma (pygimli/physics/SIP/models.py, line 109)]
signature: def modelColeColeSigma(f, sigma, m, tau, c, a=1):

Complex-valued conductivity (admittance) Cole-Cole model.

[docstring: pygimli.physics.SIP.models.modelColeColeSigmaTauRho (pygimli/physics/SIP/models.py, line 114)]
signature: def modelColeColeSigmaTauRho(f, sigma, m, tau, c, a=1):

Complex-valued conductivity (admittance) Cole-Cole model.

[docstring: pygimli.physics.SIP.models.modelColeColeSigmaDouble (pygimli/physics/SIP/models.py, line 119)]
signature: def modelColeColeSigmaDouble(f, sigma, m1, t1, c1, m2, t2, c2, a=1, tauRho=True):

Complex-valued double added conductivity (admittance) model.

[docstring: pygimli.physics.SIP.models.tauRhoToTauSigma (pygimli/physics/SIP/models.py, line 132)]
signature: def tauRhoToTauSigma(tRho, m, c):

Convert :math:`\tau_{\rho}` to :math:`\tau_{\sigma}` Cole-Cole model.

.. math::

    \tau_{\sigma} = \tau_{\rho}/(1-m)^{\frac{1}{c}}

Examples
--------
>>> import numpy as np
>>> import pygimli as pg
>>> from pygimli.physics.SIP import modelColeColeRho, modelColeColeSigma
>>> from pygimli.physics.SIP import tauRhoToTauSigma
>>> tr = 1.
>>> Z = modelColeColeRho(1e5, rho=10.0, m=0.5, tau=tr, c=0.5)
>>> ts = tauRhoToTauSigma(tr, m=0.5, c=0.5)
>>> S = modelColeColeSigma(1e5, sigma=0.1, m=0.5, tau=ts, c=0.5)
>>> abs(1.0/S - Z) < 1e-12
True
>>> float(np.angle(1.0/S / Z)) < 1e-12
True

[docstring: pygimli.physics.SIP.models.relaxationTerm (pygimli/physics/SIP/models.py, line 157)]
signature: def relaxationTerm(f, tau, c=1.0, a=1.0, p=1.0):

Auxiliary function for Debye type relaxation term of the basic type.

.. math::

    A(f,\tau,c)  = \frac{1}{1+(\jmath 2\pi f \tau)^c}

or the more generalized term

.. math::

    A(f,\tau,c,a,p)  = \frac{1}{(1+(\jmath 2\pi f \tau)^c p)^a}

With c=1 and a one yields the Cole-Davidson model.
With p=(1-m) one can account for the difference of sigma and rho tau.

[docstring: pygimli.physics.SIP.models.DebyeRelaxation (pygimli/physics/SIP/models.py, line 176)]
signature: def DebyeRelaxation(f, tau, m):

Backward compatibility.

[docstring: pygimli.physics.SIP.models.relaxationDebye (pygimli/physics/SIP/models.py, line 182)]
signature: def relaxationDebye(f, tau, m):

Complex-valued single Debye relaxation term with chargeability.

[docstring: pygimli.physics.SIP.models.WarbugRelaxation (pygimli/physics/SIP/models.py, line 187)]
signature: def WarbugRelaxation(f, tau, m):

Backward compatibility.

[docstring: pygimli.physics.SIP.models.relaxationWarbug (pygimli/physics/SIP/models.py, line 193)]
signature: def relaxationWarbug(f, tau, m):

Complex-valued single Debye relaxation term with chargeability.

[docstring: pygimli.physics.SIP.models.ColeColeEpsilon (pygimli/physics/SIP/models.py, line 198)]
signature: def ColeColeEpsilon(f, e0, eInf, tau, alpha):

Backward compatibility.

[docstring: pygimli.physics.SIP.models.modelColeColeEpsilon (pygimli/physics/SIP/models.py, line 204)]
signature: def modelColeColeEpsilon(f, e0, eInf, tau, alpha):

Original complex-valued permittivity formulation (Cole&Cole, 1941).

[docstring: pygimli.physics.SIP.models.ColeCole (pygimli/physics/SIP/models.py, line 209)]
signature: def ColeCole(f, R, m, tau, c, a=1):

Backward compatibility.

[docstring: pygimli.physics.SIP.models.ColeDavidson (pygimli/physics/SIP/models.py, line 215)]
signature: def ColeDavidson(f, R, m, tau, a=1):

Backward compatibility.

[docstring: pygimli.physics.SIP.models.modelColeDavidson (pygimli/physics/SIP/models.py, line 221)]
signature: def modelColeDavidson(f, R, m, tau, a=1):

For backward compatibility.

[docstring: pygimli.physics.SIP.models.ColeColePhi (pygimli/physics/SIP/models.py, line 226)]
signature: class ColeColePhi(pg.core.ModellingBase):

Cole-Cole model with EM term after Pelton et al. (1978).

Modelling operator for the Frequency Domain
:py:mod:`Cole-Cole <pygimli.physics.SIP.modelColeColeRho>` impedance model
using :py:mod:`pygimli.physics.SIP.modelColeColeRho` after
Pelton et al. (1978) :cite:`PeltonWarHal1978`

* :math:`\textbf{m} =\{ m, \tau, c\}`

    Modelling parameter for the Cole-Cole model with :math:`\rho_0 = 1`

* :math:`\textbf{d} =\{\varphi_i(f_i)\}`

    Modelling response for all given frequencies as negative phase angles
    :math:`\varphi(f) = -tan^{-1}\frac{\text{Im}\,Z(f)}{\text{Re}\,Z(f)}`
    and :math:`Z(f, \rho_0=1, m, \tau, c) =` Cole-Cole impedance.

[docstring: pygimli.physics.SIP.models.ColeColePhi.__init__ (pygimli/physics/SIP/models.py, line 245)]
signature: def __init__(self, f, verbose=False):

Set up class by specifying the frequency.

[docstring: pygimli.physics.SIP.models.ColeColePhi.response (pygimli/physics/SIP/models.py, line 251)]
signature: def response(self, par):

Phase angle of the model.

[docstring: pygimli.physics.SIP.models.DoubleColeCole (pygimli/physics/SIP/models.py, line 257)]
signature: class DoubleColeCole(pg.Modelling):

Complex double Cole-Cole model with EM term after Pelton et al. (1978).

Modelling operator for the Frequency Domain
:py:mod:`Cole-Cole <pygimli.physics.SIP.modelColeColeRho>` impedance model
using :py:mod:`pygimli.physics.SIP.modelColeColeRho` after
Pelton et al. (1978) :cite:`PeltonWarHal1978`

* :math:`\textbf{m} =\{ m_1, \tau_1, c_1, m_2, \tau_2, c_2\}`

    Modelling parameter for the Cole-Cole model with :math:`\rho_0 = 1`

* :math:`\textbf{d} =\{\varphi_i(f_i)\}`

    Modelling Response for all given frequencies as negative phase angles
    :math:`\varphi(f) = \varphi_1(Z_1(f))+\varphi_2(Z_2(f)) =
    -tan^{-1}\frac{\text{Im}\,(Z_1Z_2)}{\text{Re}\,(Z_1Z_2)}`
    and :math:`Z_1(f, \rho_0=1, m_1, \tau_1, c_1)` and
    :math:`Z_2(f, \rho_0=1, m_2, \tau_2, c_2)` ColeCole impedances.

[docstring: pygimli.physics.SIP.models.DoubleColeCole.__init__ (pygimli/physics/SIP/models.py, line 279)]
signature: def __init__(self, f, rho=True, tauRho=True, mult=False, aphi=True, verbose=False):

Set up class by specifying the frequency.

[docstring: pygimli.physics.SIP.models.DoubleColeCole.response (pygimli/physics/SIP/models.py, line 290)]
signature: def response(self, par):

Amplitude/phase or real/imag angle of the model.

[docstring: pygimli.physics.SIP.models.DoubleColeColePhi (pygimli/physics/SIP/models.py, line 304)]
signature: class DoubleColeColePhi(pg.core.ModellingBase):

Double Cole-Cole model after Pelton et al. (1978).

Modelling operator for the Frequency Domain - phase only
:py:mod:`Cole-Cole <pygimli.physics.SIP.modelColeColeRho>` impedance model
using :py:mod:`pygimli.physics.SIP.modelColeColeRho` after
Pelton et al. (1978) :cite:`PeltonWarHal1978`

* :math:`\textbf{m} =\{ m_1, \tau_1, c_1, m_2, \tau_2, c_2\}`

    Modelling parameter for the Cole-Cole model with :math:`\rho_0 = 1`

* :math:`\textbf{d} =\{\varphi_i(f_i)\}`

    Modelling Response for all given frequencies as negative phase angles
    :math:`\varphi(f) = \varphi_1(Z_1(f))+\varphi_2(Z_2(f)) =
    -tan^{-1}\frac{\text{Im}\,(Z_1Z_2)}{\text{Re}\,(Z_1Z_2)}`
    and :math:`Z_1(f, \rho_0=1, m_1, \tau_1, c_1)` and
    :math:`Z_2(f, \rho_0=1, m_2, \tau_2, c_2)` ColeCole impedances.

[docstring: pygimli.physics.SIP.models.DoubleColeColePhi.__init__ (pygimli/physics/SIP/models.py, line 326)]
signature: def __init__(self, f, verbose=False):

Set up class by specifying the frequency.

[docstring: pygimli.physics.SIP.models.DoubleColeColePhi.response (pygimli/physics/SIP/models.py, line 332)]
signature: def response(self, par):

Phase angle of the model.

[docstring: pygimli.physics.SIP.models.ColeColeAbs (pygimli/physics/SIP/models.py, line 340)]
signature: class ColeColeAbs(pg.core.ModellingBase):

Cole-Cole model with EM term after Pelton et al. (1978).

[docstring: pygimli.physics.SIP.models.ColeColeAbs.__init__ (pygimli/physics/SIP/models.py, line 343)]
signature: def __init__(self, f, verbose=False):

Initialise the Cole-Cole amplitude forward operator.

Parameters
----------
f : array-like
    Measurement frequencies [Hz].
verbose : bool
    Enable verbose output.

[docstring: pygimli.physics.SIP.models.ColeColeAbs.response (pygimli/physics/SIP/models.py, line 357)]
signature: def response(self, par):

Amplitude of the model.

[docstring: pygimli.physics.SIP.models.ColeColeComplex (pygimli/physics/SIP/models.py, line 363)]
signature: class ColeColeComplex(pg.core.ModellingBase):

Cole-Cole model with EM term after Pelton et al. (1978).

[docstring: pygimli.physics.SIP.models.ColeColeComplex.__init__ (pygimli/physics/SIP/models.py, line 366)]
signature: def __init__(self, f, verbose=False):

Set up instance with frequency.

[docstring: pygimli.physics.SIP.models.ColeColeComplex.response (pygimli/physics/SIP/models.py, line 372)]
signature: def response(self, par):

Phase angle of the model.

[docstring: pygimli.physics.SIP.models.ColeColeComplexSigma (pygimli/physics/SIP/models.py, line 378)]
signature: class ColeColeComplexSigma(pg.core.ModellingBase):

Cole-Cole model with EM term after Pelton et al. (1978).

[docstring: pygimli.physics.SIP.models.ColeColeComplexSigma.__init__ (pygimli/physics/SIP/models.py, line 381)]
signature: def __init__(self, f, verbose=False):

Set up instance with frequency.

[docstring: pygimli.physics.SIP.models.ColeColeComplexSigma.response (pygimli/physics/SIP/models.py, line 387)]
signature: def response(self, par):

Phase angle of the model.

[docstring: pygimli.physics.SIP.models.PeltonPhiEM (pygimli/physics/SIP/models.py, line 393)]
signature: class PeltonPhiEM(pg.core.ModellingBase):

Cole-Cole model with EM term after Pelton et al. (1978).

[docstring: pygimli.physics.SIP.models.PeltonPhiEM.__init__ (pygimli/physics/SIP/models.py, line 396)]
signature: def __init__(self, f, verbose=False):

Set up instance with frequency.

[docstring: pygimli.physics.SIP.models.PeltonPhiEM.response (pygimli/physics/SIP/models.py, line 402)]
signature: def response(self, par):

Phase angle of the model.

[docstring: pygimli.physics.SIP.models.DebyePhi (pygimli/physics/SIP/models.py, line 409)]
signature: class DebyePhi(pg.Modelling):

Debye decomposition (smooth Debye relaxations) phase only.

[docstring: pygimli.physics.SIP.models.DebyePhi.__init__ (pygimli/physics/SIP/models.py, line 412)]
signature: def __init__(self, fvec, tvec, verbose=False):

Init with frequency and tau vector.

[docstring: pygimli.physics.SIP.models.DebyePhi.response (pygimli/physics/SIP/models.py, line 421)]
signature: def response(self, par):

amplitude/phase spectra as function of spectral chargeabilities.

[docstring: pygimli.physics.SIP.models.DebyeComplex (pygimli/physics/SIP/models.py, line 430)]
signature: class DebyeComplex(pg.Modelling):

Debye decomposition (smooth Debye relaxations) of complex data.

[docstring: pygimli.physics.SIP.models.DebyeComplex.__init__ (pygimli/physics/SIP/models.py, line 433)]
signature: def __init__(self, fvec, tvec, verbose=False):

Init with frequency and tau vector.

[docstring: pygimli.physics.SIP.models.DebyeComplex.response (pygimli/physics/SIP/models.py, line 455)]
signature: def response(self, par):

amplitude/phase spectra as function of spectral chargeabilities.

[docstring: pygimli.physics.SIP.models.DebyeComplex.createJacobian (pygimli/physics/SIP/models.py, line 459)]
signature: def createJacobian(self, par):

Linear jacobian after Nordsiek&Weller (2008).
