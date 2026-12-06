# Docstrings from simpeg/electromagnetics/frequency_domain/sources.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc (simpeg/electromagnetics/frequency_domain/sources.py, line 23)]
signature: class BaseFDEMSrc(BaseEMSrc):

Base FDEM source class

Parameters
----------
receiver_list : list of simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    A list of FDEM receivers
frequency : float
    Source frequency
location : (dim) numpy.ndarray, default: ``None``
    Source location.

[docstring: simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc.frequency (simpeg/electromagnetics/frequency_domain/sources.py, line 46)]
signature: def frequency(self):

Source frequency

Returns
-------
float
    Source frequency

[docstring: simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc.bPrimary (simpeg/electromagnetics/frequency_domain/sources.py, line 61)]
signature: def bPrimary(self, simulation):

Compute primary magnetic flux density

Parameters
----------
simulation : BaseFDEMSimulation
    A SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    Primary magnetic flux density

[docstring: simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc.bPrimaryDeriv (simpeg/electromagnetics/frequency_domain/sources.py, line 78)]
signature: def bPrimaryDeriv(self, simulation, v, adjoint=False):

Compute derivative of primary magnetic flux density times a vector

Parameters
----------
simulation : BaseFDEMSimulation
    A SimPEG FDEM simulation
v : numpy.ndarray
    A vector
adjoint : bool
    If ``True``, return the adjoint

Returns
-------
numpy.ndarray
    Derivative of primary magnetic flux density times a vector

[docstring: simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc.hPrimary (simpeg/electromagnetics/frequency_domain/sources.py, line 97)]
signature: def hPrimary(self, simulation):

Compute primary magnetic field

Parameters
----------
simulation : BaseFDEMSimulation
    A SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    Primary magnetic field

[docstring: simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc.hPrimaryDeriv (simpeg/electromagnetics/frequency_domain/sources.py, line 114)]
signature: def hPrimaryDeriv(self, simulation, v, adjoint=False):

Compute derivative of primary magnetic field times a vector

Parameters
----------
simulation : BaseFDEMSimulation
    A SimPEG FDEM simulation
v : numpy.ndarray
    A vector
adjoint : bool
    If ``True``, return the adjoint

Returns
-------
numpy.ndarray
    Derivative of primary magnetic field times a vector

[docstring: simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc.ePrimary (simpeg/electromagnetics/frequency_domain/sources.py, line 133)]
signature: def ePrimary(self, simulation):

Compute primary electric field

Parameters
----------
simulation : BaseFDEMSimulation
    A SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    Primary electric field

[docstring: simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc.ePrimaryDeriv (simpeg/electromagnetics/frequency_domain/sources.py, line 150)]
signature: def ePrimaryDeriv(self, simulation, v, adjoint=False):

Compute derivative of primary electric field times a vector

Parameters
----------
simulation : BaseFDEMSimulation
    A SimPEG FDEM simulation
v : numpy.ndarray
    A vector
adjoint : bool
    If ``True``, return the adjoint

Returns
-------
numpy.ndarray
    Derivative of primary eletric field times a vector

[docstring: simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc.jPrimary (simpeg/electromagnetics/frequency_domain/sources.py, line 169)]
signature: def jPrimary(self, simulation):

Compute primary current density

Parameters
----------
simulation : BaseFDEMSimulation
    A SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    Primary current density

[docstring: simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc.jPrimaryDeriv (simpeg/electromagnetics/frequency_domain/sources.py, line 186)]
signature: def jPrimaryDeriv(self, simulation, v, adjoint=False):

Compute derivative of primary current density times a vector

Parameters
----------
simulation : BaseFDEMSimulation
    A SimPEG FDEM simulation
v : numpy.ndarray
    A vector
adjoint : bool
    If ``True``, return the adjoint

Returns
-------
numpy.ndarray
    Derivative of primary current density times a vector

[docstring: simpeg.electromagnetics.frequency_domain.sources.RawVec_e (simpeg/electromagnetics/frequency_domain/sources.py, line 206)]
signature: class RawVec_e(BaseFDEMSrc):

User-provided electric source term (s_e) class.

Parameters
----------
receiver_list : list of simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    A list of FDEM receivers
frequency : float
    Source frequency
s_e: numpy.ndarray
    Electric source term
integrate : bool, default: ``False``
    If ``True``, integrate the source term; i.e. multiply by Me matrix

[docstring: simpeg.electromagnetics.frequency_domain.sources.RawVec_e.s_e (simpeg/electromagnetics/frequency_domain/sources.py, line 226)]
signature: def s_e(self, simulation):

Electric source term (s_e)

Parameters
----------
simulation : BaseFDEMSimulation
    SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    electric source term on mesh.

[docstring: simpeg.electromagnetics.frequency_domain.sources.RawVec_m (simpeg/electromagnetics/frequency_domain/sources.py, line 244)]
signature: class RawVec_m(BaseFDEMSrc):

User-provided magnetic source term (s_m) class.

Parameters
----------
receiver_list : list of simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    A list of FDEM receivers
frequency : float
    Source frequency
s_m: numpy.ndarray
    Magnetic source term
integrate : bool, default: ``False``
    If ``True``, integrate the source term; i.e. multiply by Me matrix

[docstring: simpeg.electromagnetics.frequency_domain.sources.RawVec_m.s_m (simpeg/electromagnetics/frequency_domain/sources.py, line 263)]
signature: def s_m(self, simulation):

Magnetic source term (s_m)

Parameters
----------
simulation : BaseFDEMSimulation
    SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    magnetic source term on mesh.

[docstring: simpeg.electromagnetics.frequency_domain.sources.RawVec (simpeg/electromagnetics/frequency_domain/sources.py, line 281)]
signature: class RawVec(RawVec_e, RawVec_m):

User-provided electric (s_e) and magnetic (s_m) source terms.

Parameters
----------
receiver_list : list of simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    A list of FDEM receivers
frequency : float
    Source frequency
s_m: numpy.ndarray
    Magnetic source term
s_e: numpy.ndarray
    Electric source term
integrate : bool, default: ``False``
    If ``True``, integrate the source terms; i.e. multiply by Me matrix

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole (simpeg/electromagnetics/frequency_domain/sources.py, line 308)]
signature: class MagDipole(BaseFDEMSrc):

Point magnetic dipole source calculated by taking the curl of a magnetic
vector potential. By taking the discrete curl, we ensure that the magnetic
flux density is divergence free (no magnetic monopoles!).

This approach uses a primary-secondary in frequency. Here we show the
derivation for E-B formulation noting that similar steps are followed for
the H-J formulation.

.. math::

    \mathbf{C} \mathbf{e} + i \omega \mathbf{b} = \mathbf{s_m} \\
    {\mathbf{C}^T \mathbf{M_{\mu^{-1}}^f} \mathbf{b} -
    \mathbf{M_{\sigma}^e} \mathbf{e} = \mathbf{s_e}}

We split up the fields and :math:`\mu^{-1}` into primary
(:math:`\mathbf{P}`) and secondary (:math:`\mathbf{S}`) components

- :math:`\mathbf{e} = \mathbf{e^P} + \mathbf{e^S}`
- :math:`\mathbf{b} = \mathbf{b^P} + \mathbf{b^S}`
- :math:`\boldsymbol{\mu}^{\mathbf{-1}} =
  \boldsymbol{\mu}^{\mathbf{-1}^\mathbf{P}} +
  \boldsymbol{\mu}^{\mathbf{-1}^\mathbf{S}}`

and define a zero-frequency primary simulation, noting that the source is
generated by a divergence free electric current

.. math::

    \mathbf{C} \mathbf{e^P} = \mathbf{s_m^P} = 0 \\
    {\mathbf{C}^T \mathbf{{M_{\mu^{-1}}^f}^P} \mathbf{b^P} -
    \mathbf{M_{\sigma}^e} \mathbf{e^P} = \mathbf{M^e} \mathbf{s_e^P}}

Since :math:`\mathbf{e^P}` is curl-free, divergence-free, we assume that
there is no constant field background, the :math:`\mathbf{e^P} = 0`, so our
primary problem is

.. math::

    \mathbf{e^P} =  0 \\
        {\mathbf{C}^T \mathbf{{M_{\mu^{-1}}^f}^P} \mathbf{b^P} =
        \mathbf{s_e^P}}

Our secondary problem is then

.. math::

    \mathbf{C} \mathbf{e^S} + i \omega \mathbf{b^S} =
    - i \omega \mathbf{b^P} \\
    {\mathbf{C}^T \mathbf{M_{\mu^{-1}}^f} \mathbf{b^S} -
    \mathbf{M_{\sigma}^e} \mathbf{e^S} =
    -\mathbf{C}^T \mathbf{{M_{\mu^{-1}}^f}^S} \mathbf{b^P}}

To obtain $\mathbf{b^P}$, we compute it by taking the curl of the vector potential
due to a point dipole. This is provided by
:py:meth:`geoana.em.static.MagneticDipoleWholeSpace.vector_potential`. Specifically,

.. math::

    \vec{B}^P = \nabla \times \vec{A}

Parameters
----------
receiver_list : list of simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    A list of FDEM receivers
frequency : float
    Source frequency
location : (dim) numpy.ndarray, default: numpy.r_[0., 0., 0.]
    Source location.
moment : float
    Magnetic dipole moment amplitude
orientation : {'z', x', 'y'} or (dim) numpy.ndarray
    Orientation of the dipole.
mu : float
    Background magnetic permeability

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole.location (simpeg/electromagnetics/frequency_domain/sources.py, line 411)]
signature: def location(self):

Location of the dipole

Returns
-------
(3) numpy.ndarray of float
    xyz dipole location

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole.moment (simpeg/electromagnetics/frequency_domain/sources.py, line 426)]
signature: def moment(self):

Amplitude of the dipole moment of the magnetic dipole (:math:`A/m^2`)

Returns
-------
float
    Amplitude of the dipole moment of the magnetic dipole (:math:`A/m^2`)

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole.orientation (simpeg/electromagnetics/frequency_domain/sources.py, line 441)]
signature: def orientation(self):

Orientation of the dipole as a normalized vector

Returns
-------
(3) numpy.ndarray of float
    dipole orientation, normalized to unit magnitude

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole.mu (simpeg/electromagnetics/frequency_domain/sources.py, line 456)]
signature: def mu(self):

Magnetic permeability in H/m

Returns
-------
float
    Magnetic permeability in H/m

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole.bPrimary (simpeg/electromagnetics/frequency_domain/sources.py, line 487)]
signature: def bPrimary(self, simulation):

Compute primary magnetic flux density.

Note that we compute analytic vector potential and take numerical
curl do it is divergence free on the mesh.

Parameters
----------
simulation : BaseFDEMSimulation
    A SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    Primary magnetic flux density

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole.hPrimary (simpeg/electromagnetics/frequency_domain/sources.py, line 529)]
signature: def hPrimary(self, simulation):

Compute primary magnetic field.

Note that we compute analytic vector potential and take numerical
curl so that B is divergence-free.

Parameters
----------
simulation : BaseFDEMSimulation
    A SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    Primary magnetic field

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole.s_m (simpeg/electromagnetics/frequency_domain/sources.py, line 590)]
signature: def s_m(self, simulation):

Magnetic source term (s_m)

Parameters
----------
simulation : BaseFDEMSimulation
    SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    Magnetic source term on mesh.

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole.s_e (simpeg/electromagnetics/frequency_domain/sources.py, line 612)]
signature: def s_e(self, simulation):

Electric source term (s_e)

Parameters
----------
simulation : BaseFDEMSimulation
    SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    Electric source term on mesh.

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole_Bfield (simpeg/electromagnetics/frequency_domain/sources.py, line 677)]
signature: class MagDipole_Bfield(MagDipole):

Point magnetic dipole source calculated with the analytic solution for the
fields from a magnetic dipole. No discrete curl is taken, so the magnetic
flux density may not be strictly divergence free.

This approach uses a primary-secondary in frequency in the same fashion as
the MagDipole.

Parameters
----------
receiver_list : list of simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    A list of FDEM receivers
frequency : float
    Source frequency
location : (dim) numpy.ndarray, default: np.r_[0., 0., 0.]
    Source location.
moment : float
    Magnetic dipole moment amplitude
orientation : {'z', x', 'y'} or (dim) numpy.ndarray
    Orientation of the dipole.
mu : float
    Background magnetic permeability

[docstring: simpeg.electromagnetics.frequency_domain.sources.MagDipole_Bfield.bPrimary (simpeg/electromagnetics/frequency_domain/sources.py, line 722)]
signature: def bPrimary(self, simulation):

The primary magnetic flux density from the analytic solution for
magnetic fields from a dipole

:param BaseFDEMSimulation simulation: FDEM simulation
:rtype: numpy.ndarray
:return: primary magnetic field

[docstring: simpeg.electromagnetics.frequency_domain.sources.CircularLoop (simpeg/electromagnetics/frequency_domain/sources.py, line 760)]
signature: class CircularLoop(MagDipole):

Circular loop magnetic source calculated by taking the curl of a magnetic
vector potential. By taking the discrete curl, we ensure that the magnetic
flux density is divergence free (no magnetic monopoles!).

This approach uses a primary-secondary in frequency in the same fashion as
the MagDipole.

Parameters
----------
receiver_list : list of simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    A list of FDEM receivers
frequency : float
    Source frequency
location : (dim) np.ndarray, default: np.r_[0., 0., 0.]
    Source location.
moment : float
    Magnetic dipole moment amplitude
orientation : {'z', x', 'y'} or (dim) numpy.ndarray
    Orientation of the dipole.
mu : float
    Background magnetic permeability
orientation : str, default: 'z'
    Loop orientation. One of ('x', 'y', 'z')
radius : float, default: 1.0
    Loop radius
current : float, default: 1.0
    Source current
mu : float
    Background magnetic permeability

[docstring: simpeg.electromagnetics.frequency_domain.sources.CircularLoop.radius (simpeg/electromagnetics/frequency_domain/sources.py, line 822)]
signature: def radius(self):

Loop radius

Returns
-------
float
    Loop radius

[docstring: simpeg.electromagnetics.frequency_domain.sources.CircularLoop.current (simpeg/electromagnetics/frequency_domain/sources.py, line 838)]
signature: def current(self):

Source current

Returns
-------
float
    Source current

[docstring: simpeg.electromagnetics.frequency_domain.sources.CircularLoop.moment (simpeg/electromagnetics/frequency_domain/sources.py, line 856)]
signature: def moment(self):

Dipole moment of the loop.

The dipole moment is given by :math:`I \pi r^2`

Returns
-------
float
    Dipole moment of the loop

[docstring: simpeg.electromagnetics.frequency_domain.sources.CircularLoop.n_turns (simpeg/electromagnetics/frequency_domain/sources.py, line 880)]
signature: def n_turns(self):

Number of turns in the loop.

Returns
-------
int

[docstring: simpeg.electromagnetics.frequency_domain.sources.PrimSecMappedSigma (simpeg/electromagnetics/frequency_domain/sources.py, line 932)]
signature: class PrimSecMappedSigma(BaseFDEMSrc):

Primary-Secondary Source in which a mapping is provided to put the current
model onto the primary mesh. This is solved on every model update.
There are a lot of layers to the derivatives here!

Parameters
----------
receiver_list : list of simpeg.electromagnetics.frequency_domain.receiver.BaseRx
    List of FDEM receivers
frequency : float
    Frequency
primarySimulation : BaseFDEMSimulation
    Base simulation
primarySurvey : BaseEMSimulation
    Primary FDEM survey
map2meshSecondary : maps.BaseMap
    Mapping current model to act as primary model on the secondary mesh

[docstring: simpeg.electromagnetics.frequency_domain.sources.PrimSecMappedSigma.s_e (simpeg/electromagnetics/frequency_domain/sources.py, line 1166)]
signature: def s_e(self, simulation, f=None):

Electric source term (s_m)

Parameters
----------
simulation : BaseFDEMSimulation
    SimPEG FDEM simulation
f : simpeg.electromagnetics.frequency_domain.field.FieldsFDEM
    A SimPEG FDEM fields object

Returns
-------
numpy.ndarray
    Electric source term on mesh.

[docstring: simpeg.electromagnetics.frequency_domain.sources.LineCurrent (simpeg/electromagnetics/frequency_domain/sources.py, line 1229)]
signature: class LineCurrent(BaseFDEMSrc):

Line current source.

Given the wire path provided by the (n_loc, 3) locations array,
the cells intersected by the wire path are identified and integrated
source terms are computed.

Parameters
----------
receiver_list : list of simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    List of FDEM receivers
frequency : float
    Source frequency
location : (n,3) numpy.ndarray
    Array defining the node locations for the wire path. For inductive sources,
    you must close the loop.
current : float, optional
    Strength of the current.
mu : float, optional
    Magnetic permeability to use.

[docstring: simpeg.electromagnetics.frequency_domain.sources.LineCurrent.location (simpeg/electromagnetics/frequency_domain/sources.py, line 1277)]
signature: def location(self):

Line current nodes locations

Returns
-------
(n, 3) np.ndarray
    Line current node locations.

[docstring: simpeg.electromagnetics.frequency_domain.sources.LineCurrent.current (simpeg/electromagnetics/frequency_domain/sources.py, line 1293)]
signature: def current(self):

Source current

Returns
-------
float
    Source current

[docstring: simpeg.electromagnetics.frequency_domain.sources.LineCurrent.n_segments (simpeg/electromagnetics/frequency_domain/sources.py, line 1311)]
signature: def n_segments(self):

The number of line current segments.

Returns
-------
int

[docstring: simpeg.electromagnetics.frequency_domain.sources.LineCurrent.Mejs (simpeg/electromagnetics/frequency_domain/sources.py, line 1321)]
signature: def Mejs(self, simulation):

Integrated electrical source term on edges

Parameters
----------
simulation : simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation
    Base FDEM simulation

Returns
-------
numpy.ndarray of length (mesh.nE)
    Contains the source term for all x, y, and z edges of the mesh.

[docstring: simpeg.electromagnetics.frequency_domain.sources.LineCurrent.Mfjs (simpeg/electromagnetics/frequency_domain/sources.py, line 1340)]
signature: def Mfjs(self, simulation):

Integrated electrical source term on faces

Parameters
----------
simulation : simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation
    Base FDEM simulation

Returns
-------
numpy.ndarray of length (mesh.nF)
    Contains the source term for all x, y, and z faces of the mesh.

[docstring: simpeg.electromagnetics.frequency_domain.sources.LineCurrent.getRHSdc (simpeg/electromagnetics/frequency_domain/sources.py, line 1359)]
signature: def getRHSdc(self, simulation):

Right-hand side for galvanic source term

Parameters
----------
simulation : simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation
    Base FDEM simulation

Returns
-------
numpy.ndarray
    Right-hand side of galvanic source term. On edges for 'EB' formulation,
    and on faces for 'HJ' formulation.

[docstring: simpeg.electromagnetics.frequency_domain.sources.LineCurrent.s_m (simpeg/electromagnetics/frequency_domain/sources.py, line 1380)]
signature: def s_m(self, simulation):

Magnetic source term (s_m)

Parameters
----------
simulation : BaseFDEMSimulation
    SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    Magnetic source term on mesh.

[docstring: simpeg.electromagnetics.frequency_domain.sources.LineCurrent.s_e (simpeg/electromagnetics/frequency_domain/sources.py, line 1395)]
signature: def s_e(self, simulation):

Electric source term (s_m)

Parameters
----------
simulation : BaseFDEMSimulation
    SimPEG FDEM simulation

Returns
-------
numpy.ndarray
    Electric source term on mesh.
