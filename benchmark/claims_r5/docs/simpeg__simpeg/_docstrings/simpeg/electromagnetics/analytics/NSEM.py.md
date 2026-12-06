# Docstrings from simpeg/electromagnetics/analytics/NSEM.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.analytics.NSEM.MT_LayeredEarth (simpeg/electromagnetics/analytics/NSEM.py, line 91)]
signature: def MT_LayeredEarth(freq, thickness, sig, return_type='Res-Phase', chg=0.0, tau=0.0, c=0.0, mu_r=1.0, eps_r=1.0):

This code compute the analytic response of a n-layered Earth to a plane wave (Magnetotellurics).
All physical properties arrays convention describes the layers parameters from the top layer to the bottom layer.
The solution is first developed in Ward and Hohmann 1988.
See also https://em.geosci.xyz/content/maxwell3_fdem/natural_sources/MT_N_layered_Earth.html

:param freq: the frequency at which we take the measurements
:type freq: float or numpy.ndarray
:param thickness: thickness of the Earth layers in meters, size is len(sig)-1. The last one is already considered infinite. For 1-layer Earth, thickness = None or 0.
:type thickness: float or numpy.ndarray
:param sig: electric conductivity of the Earth layers in S/m
:type sig: float or numpy.ndarray
:param str return_type: Output return_type. 'Res-Phase' returns apparent resisitivity and Phase. 'Impedance' returns the complex Impedance
:param numpy.ndarray chg: Cole-Cole Parameters for chargeable layers: chargeability
:param numpy.ndarray tau: Cole-Cole Parameters for chargeable layers: time decay constant
:param numpy.ndarray c: Cole-Cole Parameters for chargeable layers: geometric factor
:param mu_r: relative magnetic permeability
:type mu_r: float or numpy.ndarray
:param eps_r: relative dielectric permittivity
:type eps_r: float or numpy.ndarray
