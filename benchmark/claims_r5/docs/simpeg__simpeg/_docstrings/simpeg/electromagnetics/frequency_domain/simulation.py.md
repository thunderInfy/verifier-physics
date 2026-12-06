# Docstrings from simpeg/electromagnetics/frequency_domain/simulation.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.frequency_domain.simulation (simpeg/electromagnetics/frequency_domain/simulation.py, line 1)]
signature: module simpeg.electromagnetics.frequency_domain.simulation

3D FDEM simulation classes.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation (simpeg/electromagnetics/frequency_domain/simulation.py, line 24)]
signature: class BaseFDEMSimulation(BaseEMSimulation):

Base finite volume FDEM simulation class.

This class is used to define properties and methods necessary for solving
3D frequency-domain EM problems. For a :math:`+i\omega t` Fourier convention,
Maxwell's equations are expressed as:

.. math::
    \begin{aligned}
    \nabla \times \vec{E} + i\omega \vec{B} &= - i \omega \vec{S}_m \\
    \nabla \times \vec{H} - \vec{J} &= \vec{S}_e
    \end{aligned}

where the constitutive relations between fields and fluxes are given by:

* :math:`\vec{J} = \sigma \vec{E}`
* :math:`\vec{B} = \mu \vec{H}`

and:

* :math:`\vec{S}_m` represents a magnetic source term
* :math:`\vec{S}_e` represents a current source term

Child classes of ``BaseFDEMSimulation`` solve the above expression numerically
for various cases using mimetic finite volume.

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh.
survey : .frequency_domain.survey.Survey
    The frequency-domain EM survey.
forward_only : bool, optional
    If ``True``, the factorization for the inverse of the system matrix at each
    frequency is discarded after the fields are computed at that frequency.
    If ``False``, the factorizations of the system matrices for all frequencies are stored.
permittivity : (n_cells,) numpy.ndarray, optional
    Dielectric permittivity (F/m) defined on the entire mesh. If ``None``,
    electric displacement is ignored. Please note that `permittivity` is not an
    invertible property, and that future
    development will result in the deprecation of this propery.
storeJ : bool, optional
    Whether to compute and store the sensitivity matrix.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation.survey (simpeg/electromagnetics/frequency_domain/simulation.py, line 92)]
signature: def survey(self):

The FDEM survey object.

Returns
-------
.frequency_domain.survey.Survey
    The FDEM survey object.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation.storeJ (simpeg/electromagnetics/frequency_domain/simulation.py, line 112)]
signature: def storeJ(self):

Whether to compute and store the sensitivity matrix.

Returns
-------
bool
    Whether to compute and store the sensitivity matrix.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation.forward_only (simpeg/electromagnetics/frequency_domain/simulation.py, line 127)]
signature: def forward_only(self):

Whether to store the factorizations of the inverses of the system matrices.

If ``True``, the factorization for the inverse of the system matrix at each
frequency is discarded after the fields are computed at that frequency.
If ``False``, the factorizations of the system matrices for all frequencies are stored.

Returns
-------
bool
    Whether to store the factorizations of the inverses of the system matrices.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation._get_face_admittivity_property_matrix (simpeg/electromagnetics/frequency_domain/simulation.py, line 151)]
signature: def _get_face_admittivity_property_matrix(self, freq, invert_model=False, invert_matrix=False):

Face inner product matrix with permittivity and resistivity.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation._get_edge_admittivity_property_matrix (simpeg/electromagnetics/frequency_domain/simulation.py, line 160)]
signature: def _get_edge_admittivity_property_matrix(self, freq, invert_model=False, invert_matrix=False):

Face inner product matrix with permittivity and resistivity.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation.fields (simpeg/electromagnetics/frequency_domain/simulation.py, line 170)]
signature: def fields(self, m=None):

Compute and return the fields for the model provided.

Parameters
----------
m : (n_param,) numpy.ndarray
    The model.

Returns
-------
.frequency_domain.fields.FieldsFDEM
    The FDEM fields object.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation.Jvec (simpeg/electromagnetics/frequency_domain/simulation.py, line 206)]
signature: def Jvec(self, m, v, f=None):

Compute the sensitivity matrix times a vector.

Where :math:`\mathbf{d}` are the data, :math:`\mathbf{m}` are the model parameters,
and the sensitivity matrix is defined as:

.. math::
    \mathbf{J} = \dfrac{\partial \mathbf{d}}{\partial \mathbf{m}}

this method computes and returns the matrix-vector product:

.. math::
    \mathbf{J v}

for a given vector :math:`v`.

Parameters
----------
m : (n_param,) numpy.ndarray
    The model parameters.
v : (n_param,) numpy.ndarray
    The vector.
f : .frequency_domain.fields.FieldsFDEM, optional
    Fields solved for all sources.

Returns
-------
(n_data,) numpy.ndarray
    The sensitivity matrix times a vector.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation.Jtvec (simpeg/electromagnetics/frequency_domain/simulation.py, line 258)]
signature: def Jtvec(self, m, v, f=None):

Compute the adjoint sensitivity matrix times a vector.

Where :math:`\mathbf{d}` are the data, :math:`\mathbf{m}` are the model parameters,
and the sensitivity matrix is defined as:

.. math::
    \mathbf{J} = \dfrac{\partial \mathbf{d}}{\partial \mathbf{m}}

this method computes and returns the matrix-vector product:

.. math::
    \mathbf{J^T v}

for a given vector :math:`v`.

Parameters
----------
m : (n_param,) numpy.ndarray
    The model parameters.
v : (n_data,) numpy.ndarray
    The vector.
f : .frequency_domain.fields.FieldsFDEM, optional
    Fields solved for all sources.

Returns
-------
(n_param,) numpy.ndarray
    The adjoint sensitivity matrix times a vector.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation.getJ (simpeg/electromagnetics/frequency_domain/simulation.py, line 324)]
signature: def getJ(self, m, f=None):

Generate the full sensitivity matrix.

This method generates and stores the full sensitivity matrix for the
model provided. I.e.:

.. math::
    \mathbf{J} = \dfrac{\partial \mathbf{d}}{\partial \mathbf{m}}

where :math:`\mathbf{d}` are the data and :math:`\mathbf{m}` are the model parameters.

Parameters
----------
m : (n_param,) numpy.ndarray
    The model parameters.
f : .static.resistivity.fields.FieldsDC, optional
    Fields solved for all sources.

Returns
-------
(n_data, n_param) numpy.ndarray
    The full sensitivity matrix.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation.getJtJdiag (simpeg/electromagnetics/frequency_domain/simulation.py, line 394)]
signature: def getJtJdiag(self, m, W=None, f=None):

Return the diagonal of :math:`\mathbf{J^T J}`.

Where :math:`\mathbf{d}` are the data and :math:`\mathbf{m}` are the model parameters,
the sensitivity matrix :math:`\mathbf{J}` is defined as:

.. math::
    \mathbf{J} = \dfrac{\partial \mathbf{d}}{\partial \mathbf{m}}

This method returns the diagonals of :math:`\mathbf{J^T J}`. When the
*W* input argument is used to include a diagonal weighting matrix
:math:`\mathbf{W}`, this method returns the diagonal of
:math:`\mathbf{W^T J^T J W}`.

Parameters
----------
m : (n_param,) numpy.ndarray
    The model parameters.
W : (n_param, n_param) scipy.sparse.csr_matrix
    A diagonal weighting matrix.
f : .frequency_domain.fields.FieldsFDEM, optional
    Fields solved for all sources.

Returns
-------
(n_param,) numpy.ndarray
    The diagonals.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation.getSourceTerm (simpeg/electromagnetics/frequency_domain/simulation.py, line 439)]
signature: def getSourceTerm(self, freq):

Return the discrete source terms for the frequency provided.

This method computes and returns the discrete magnetic and electric source
terms for all soundings at the frequency provided. The exact shape and
implementation of the source terms when solving for the fields at each frequency
is formulation dependent.

For definitions of the discrete magnetic (:math:`\mathbf{s_m}`) and electric
(:math:`\mathbf{s_e}`) source terms for each simulation, see the *Notes* sections
of the docstrings for:

* :class:`.frequency_domain.Simulation3DElectricField`
* :class:`.frequency_domain.Simulation3DMagneticField`
* :class:`.frequency_domain.Simulation3DCurrentDensity`
* :class:`.frequency_domain.Simulation3DMagneticFluxDensity`

Parameters
----------
freq : float
    The frequency in Hz.

Returns
-------
s_m : numpy.ndarray
    The magnetic sources terms. (n_faces, n_sources) for EB-formulations.
    (n_edges, n_sources) for HJ-formulations.
s_e : numpy.ndarray
    The electric sources terms. (n_edges, n_sources) for EB-formulations.
    (n_faces, n_sources) for HJ-formulations.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.BaseFDEMSimulation._delete_on_model_update (simpeg/electromagnetics/frequency_domain/simulation.py, line 493)]
signature: def _delete_on_model_update(self):

List of model-dependent attributes to clean upon model update.

Some of the FDEM simulation's attributes are model-dependent. This property specifies
the model-dependent attributes that much be cleared when the model is updated.

Returns
-------
list of str
    List of the model-dependent attributes to clean upon model update.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DElectricField (simpeg/electromagnetics/frequency_domain/simulation.py, line 513)]
signature: class Simulation3DElectricField(BaseFDEMSimulation):

3D FDEM simulation in terms of the electric field.

This simulation solves for the electric field at each frequency.
In this formulation, the electric fields are defined on mesh edges and the
magnetic flux density is defined on mesh faces; i.e. it is an EB formulation.
See the *Notes* section for a comprehensive description of the formulation.

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh.
survey : .frequency_domain.survey.Survey
    The frequency-domain EM survey.
forward_only : bool, optional
    If ``True``, the factorization for the inverse of the system matrix at each
    frequency is discarded after the fields are computed at that frequency.
    If ``False``, the factorizations of the system matrices for all frequencies are stored.
permittivity : (n_cells,) numpy.ndarray, optional
    Dielectric permittivity (F/m) defined on the entire mesh. If ``None``,
    electric displacement
    is ignored. Please note that `permittivity` is not an invertible property, and that
    future development will result in the deprecation of this propery.
storeJ : bool, optional
    Whether to compute and store the sensitivity matrix.

Notes
-----
Here, we start with the Maxwell's equations in the frequency-domain where a
:math:`+i\omega t` Fourier convention is used:

.. math::
    \begin{aligned}
    &\nabla \times \vec{E} + i\omega \vec{B} = \vec{S}_m \\
    &\nabla \times \vec{H} - \vec{J} = \vec{S}_e
    \end{aligned}

where :math:`\vec{S}_e` is an electric source term that defines a source current density,
and :math:`\vec{S}_m` magnetic source term that defines a source magnetic flux density.
We define the constitutive relations for the electrical conductivity :math:`\sigma`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{J} &= \sigma \vec{E} \\
    \vec{H} &= \mu^{-1} \vec{B}

We then take the inner products of all previous expressions with a vector test
function :math:`\vec{u}`. Through vector calculus identities and the divergence theorem,
we obtain:

.. math::
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{E}) \, dv
    + i \omega \int_\Omega \vec{u} \cdot \vec{B} \, dv
    = \int_\Omega \vec{u} \cdot \vec{S}_m \, dv \\
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{H} \, dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{H} \times \hat{n}) \, da
    - \int_\Omega \vec{u} \cdot \vec{J} \, dv
    = \int_\Omega \vec{u} \cdot \vec{S}_j \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{J} \, dv =
    \int_\Omega \vec{u} \cdot \sigma \vec{E} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{H} \, dv =
    \int_\Omega \vec{u} \cdot \mu^{-1} \vec{B} \, dv

Assuming natural boundary conditions, the surface integral is zero.

The above expressions are discretized in space according to the finite volume method.
The discrete electric fields :math:`\mathbf{e}` are defined on mesh edges,
and the discrete magnetic flux densities :math:`\mathbf{b}` are defined on mesh faces.
This implies :math:`\mathbf{j}` must be defined on mesh edges and :math:`\mathbf{h}` must
be defined on mesh faces. Where :math:`\mathbf{u_e}` and :math:`\mathbf{u_f}` represent
test functions discretized to edges and faces, respectively, we obtain the following
set of discrete inner-products:

.. math::
    &\mathbf{u_f^T M_f C e} + i \omega \mathbf{u_f^T M_f b} =
    \mathbf{u_f^T M_f s_m} \\
    &\mathbf{u_e^T C^T M_f h} - \mathbf{u_e^T M_e j} = \mathbf{u_e^T s_e} \\
    &\mathbf{u_e^T M_e j} = \mathbf{u_e^T M_{e \sigma} e} \\
    &\mathbf{u_f^T M_f h} = \mathbf{u_f^T M_{f \mu} b}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
* :math:`\mathbf{M_e}` is the edge inner-product matrix
* :math:`\mathbf{M_f}` is the face inner-product matrix
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

By cancelling like-terms and combining the discrete expressions to solve for the electric
field, we obtain:

.. math::
    \mathbf{A \, e} = \mathbf{q}

where

* :math:`\mathbf{A} = \mathbf{C^T M_{f\frac{1}{\mu}} C} + i\omega \mathbf{M_{e\sigma}}`
* :math:`\mathbf{q} = -i\omega \mathbf{s_e} + \mathbf{C^T M_{f\frac{1}{\mu}} s_m }`

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DElectricField.getA (simpeg/electromagnetics/frequency_domain/simulation.py, line 622)]
signature: def getA(self, freq):

Get system matrix for the frequency provided.

This method returns the system matrix for the frequency provided:

.. math::
    \mathbf{A} = \mathbf{C^T M_{f\frac{1}{\mu}} C} + i\omega \mathbf{M_{e\sigma}}

where

* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Parameters
----------
freq : float
    The frequency in Hz.

Returns
-------
(n_edges, n_edges) sp.sparse.csr_matrix
    The system matrix.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DElectricField.getADeriv_sigma (simpeg/electromagnetics/frequency_domain/simulation.py, line 662)]
signature: def getADeriv_sigma(self, freq, u, v, adjoint=False):

Get conductivity derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C^T M_{f\frac{1}{\mu}} C} + i\omega \mathbf{M_{e\sigma}}

where

* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Where :math:`\mathbf{m}_\boldsymbol{\sigma}` are the set of model parameters defining
the conductivity, :math:`\mathbf{v}` is a vector and :math:`\mathbf{e}` is the
discrete electric field solution, this method assumes the discrete solution is fixed
and returns

.. math::
    \frac{\partial (\mathbf{A \, e})}{\partial \mathbf{m}_\boldsymbol{\sigma}}
    \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, e})}{\partial \mathbf{m}_\boldsymbol{\sigma}}^T
    \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_edges,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_edges,) for the adjoint
    operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_edges,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DElectricField.getADeriv_mui (simpeg/electromagnetics/frequency_domain/simulation.py, line 716)]
signature: def getADeriv_mui(self, freq, u, v, adjoint=False):

Get inverse permeability derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C^T M_{f\frac{1}{\mu}} C} + i\omega \mathbf{M_{e\sigma}}

where

* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Where :math:`\mathbf{m}_\boldsymbol{\mu}` are the set of model parameters defining the
permeability, :math:`\mathbf{v}` is a vector and :math:`\mathbf{e}` is the discrete
electric field solution, this method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, e})}{\partial \mathbf{m}_\boldsymbol{\mu}}
    \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, e})}{\partial \mathbf{m}_\boldsymbol{\mu}}^T
    \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_edges,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_edges,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_edges,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DElectricField.getADeriv (simpeg/electromagnetics/frequency_domain/simulation.py, line 773)]
signature: def getADeriv(self, freq, u, v, adjoint=False):

Get derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C^T M_{f\frac{1}{\mu}} C} + i\omega \mathbf{M_{e\sigma}}

where

* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters defining the electromagnetic
properties :math:`\mathbf{v}` is a vector and :math:`\mathbf{e}` is the discrete
electric field solution, this method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, e})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, e})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_edges,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_edges,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_edges,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DElectricField.getRHS (simpeg/electromagnetics/frequency_domain/simulation.py, line 827)]
signature: def getRHS(self, freq):

Get right-hand sides for the given frequency.

This method returns the right-hand sides for the frequency provided.
The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q} = - i \omega \mathbf{s_e} + \mathbf{C^T M_{f\frac{1}{\mu}} s_m }

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrices for inverse
  permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Parameters
----------
freq : float
    The frequency in Hz.

Returns
-------
(n_edges, n_sources) numpy.ndarray
    The right-hand sides.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DElectricField.getRHSDeriv (simpeg/electromagnetics/frequency_domain/simulation.py, line 863)]
signature: def getRHSDeriv(self, freq, src, v, adjoint=False):

Get right-hand side derivative times a vector for a given source and frequency.

The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q} = -i \omega \mathbf{s_e} + \mathbf{C^T M_{f\frac{1}{\mu}} s_m }

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrices for inverse
  permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters and :math:`\mathbf{v}`
is a vector, this method returns

.. math::
    \frac{\partial \mathbf{q_k}}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial \mathbf{q_k}}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
freq : int
    The frequency in Hz.
src : .frequency_domain.sources.BaseFDEMSrc
    The FDEM source object.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_edges,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of the right-hand sides times a vector. (n_edges,) for the standard
    operation. (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticFluxDensity (simpeg/electromagnetics/frequency_domain/simulation.py, line 928)]
signature: class Simulation3DMagneticFluxDensity(BaseFDEMSimulation):

3D FDEM simulation in terms of the magnetic flux field.

This simulation solves for the magnetic flux density at each frequency.
In this formulation, the electric fields are defined on mesh edges and the
magnetic flux density is defined on mesh faces; i.e. it is an EB formulation.
See the *Notes* section for a comprehensive description of the formulation.

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh.
survey : .frequency_domain.survey.Survey
    The frequency-domain EM survey.
forward_only : bool, optional
    If ``True``, the factorization for the inverse of the system matrix at each
    frequency is discarded after the fields are computed at that frequency.
    If ``False``, the factorizations of the system matrices for all frequencies are stored.
permittivity : (n_cells,) numpy.ndarray, optional
    Dielectric permittivity (F/m) defined on the entire mesh. If ``None``,
    electric displacement
    is ignored. Please note that `permittivity` is not an invertible property,
    and that future development will result in the deprecation of this propery.
storeJ : bool, optional
    Whether to compute and store the sensitivity matrix.

Notes
-----
Here, we start with the Maxwell's equations in the frequency-domain where a
:math:`+i\omega t` Fourier convention is used:

.. math::
    \begin{aligned}
    &\nabla \times \vec{E} + i\omega \vec{B} = \vec{S}_m \\
    &\nabla \times \vec{H} - \vec{J} = \vec{S}_e
    \end{aligned}

where :math:`\vec{S}_e` is an electric source term that defines a source current density,
and :math:`\vec{S}_m` magnetic source term that defines a source magnetic flux density.
We define the constitutive relations for the electrical conductivity :math:`\sigma`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{J} &= \sigma \vec{E} \\
    \vec{H} &= \mu^{-1} \vec{B}

We then take the inner products of all previous expressions with a vector test
function :math:`\vec{u}`. Through vector calculus identities and the divergence theorem,
we obtain:

.. math::
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{E}) \, dv
    + i \omega \int_\Omega \vec{u} \cdot \vec{B} \, dv
    = \int_\Omega \vec{u} \cdot \vec{S}_m \, dv \\
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{H} \, dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{H} \times \hat{n}) \, da
    - \int_\Omega \vec{u} \cdot \vec{J} \, dv
    = \int_\Omega \vec{u} \cdot \vec{S}_j \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{J} \, dv =
    \int_\Omega \vec{u} \cdot \sigma \vec{E} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{H} \, dv =
    \int_\Omega \vec{u} \cdot \mu^{-1} \vec{B} \, dv

Assuming natural boundary conditions, the surface integral is zero.

The above expressions are discretized in space according to the finite volume method.
The discrete electric fields :math:`\mathbf{e}` are defined on mesh edges,
and the discrete magnetic flux densities :math:`\mathbf{b}` are defined on mesh faces.
This implies :math:`\mathbf{j}` must be defined on mesh edges and :math:`\mathbf{h}` must
be defined on mesh faces. Where :math:`\mathbf{u_e}` and :math:`\mathbf{u_f}` represent
test functions discretized to edges and faces, respectively, we obtain the following
set of discrete inner-products:

.. math::
    &\mathbf{u_f^T M_f C e} + i \omega \mathbf{u_f^T M_f b} =
    \mathbf{u_f^T M_f s_m} \\
    &\mathbf{u_e^T C^T M_f h} - \mathbf{u_e^T M_e j} = \mathbf{u_e^T s_e} \\
    &\mathbf{u_e^T M_e j} = \mathbf{u_e^T M_{e\sigma} e} \\
    &\mathbf{u_f^T M_f h} = \mathbf{u_f^T M_{f \mu} b}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
* :math:`\mathbf{M_e}` is the edge inner-product matrix
* :math:`\mathbf{M_f}` is the face inner-product matrix
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

By cancelling like-terms and combining the discrete expressions to solve for the
magnetic flux density, we obtain:

.. math::
    \mathbf{A \, b} = \mathbf{q}

where

* :math:`\mathbf{A}=\mathbf{C M_{e\sigma}^{-1}C^T M_{f\frac{1}{\mu}}}+i\omega \mathbf{I}`
* :math:`\mathbf{q}=\mathbf{C M_{e\sigma}^{-1} s_e} + \mathbf{s_m}`

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticFluxDensity.getA (simpeg/electromagnetics/frequency_domain/simulation.py, line 1037)]
signature: def getA(self, freq):

Get system matrix for the frequency provided.

This method returns the system matrix for the frequency provided:

.. math::
    \mathbf{A} = \mathbf{C M_{e\sigma}^{-1} C^T M_{f\frac{1}{\mu}}} + i\omega \mathbf{I}

where

* :math:`\mathbf{I}` is the identity matrix
* :math:`\mathbf{C}` is the curl operator
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Parameters
----------
freq : float
    The frequency in Hz.

Returns
-------
(n_faces, n_faces) sp.sparse.csr_matrix
    The system matrix.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticFluxDensity.getADeriv_sigma (simpeg/electromagnetics/frequency_domain/simulation.py, line 1084)]
signature: def getADeriv_sigma(self, freq, u, v, adjoint=False):

Get conductivity derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C M_{e\sigma}^{-1} C^T M_{f\frac{1}{\mu}}} + i\omega \mathbf{I}

where

* :math:`\mathbf{I}` is the identity matrix
* :math:`\mathbf{C}` is the curl operator
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}_\boldsymbol{\sigma}` are the set of model parameters defining
the conductivity, :math:`\mathbf{v}` is a vector and :math:`\mathbf{b}` is the
discrete magnetic flux density solution,
this method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, b})}{\partial \mathbf{m}_\boldsymbol{\sigma}}
    \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, b})}{\partial \mathbf{m}_\boldsymbol{\sigma}}^T
    \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_faces,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_faces,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_faces,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticFluxDensity.getADeriv_mui (simpeg/electromagnetics/frequency_domain/simulation.py, line 1150)]
signature: def getADeriv_mui(self, freq, u, v, adjoint=False):

Get inverse permeability derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C M_{e\sigma}^{-1} C^T M_{f\frac{1}{\mu}}} + i\omega \mathbf{I}

where

* :math:`\mathbf{I}` is the identity matrix
* :math:`\mathbf{C}` is the curl operator
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}_\boldsymbol{\mu}` are the set of model parameters defining
the permeability, :math:`\mathbf{v}` is a vector and :math:`\mathbf{b}` is the
discrete magnetic flux density solution,
this method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, b})}{\partial \mathbf{m}_\boldsymbol{\mu}}
    \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, b})}{\partial \mathbf{m}_\boldsymbol{\mu}}^T
    \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_faces,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_faces,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_faces,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticFluxDensity.getADeriv (simpeg/electromagnetics/frequency_domain/simulation.py, line 1211)]
signature: def getADeriv(self, freq, u, v, adjoint=False):

Get derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C M_{e\sigma}^{-1} C^T M_{f\frac{1}{\mu}}} + i\omega \mathbf{I}

where

* :math:`\mathbf{I}` is the identity matrix
* :math:`\mathbf{C}` is the curl operator
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters defining the electromagnetic
properties, :math:`\mathbf{v}` is a vector and :math:`\mathbf{b}` is the discrete
magnetic flux density solution,
this method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, b})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, b})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_faces,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_faces,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_faces,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticFluxDensity.getRHS (simpeg/electromagnetics/frequency_domain/simulation.py, line 1274)]
signature: def getRHS(self, freq):

Get right-hand sides for the given frequency.

This method returns the right-hand sides for the frequency provided.
The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q} = \mathbf{C M_{e\sigma}^{-1} s_e} + \mathbf{s_m }

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for
  conductivities projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Parameters
----------
freq : float
    The frequency in Hz.

Returns
-------
(n_faces, n_sources) numpy.ndarray
    The right-hand sides.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticFluxDensity.getRHSDeriv (simpeg/electromagnetics/frequency_domain/simulation.py, line 1322)]
signature: def getRHSDeriv(self, freq, src, v, adjoint=False):

Get right-hand side derivative times a vector for a given source and frequency.

The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q} = \mathbf{C M_{e\sigma}^{-1} s_e} + \mathbf{s_m }

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters and :math:`\mathbf{v}`
is a vector, this method returns

.. math::
    \frac{\partial \mathbf{q_k}}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial \mathbf{q_k}}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
freq : int
    The frequency in Hz.
src : .frequency_domain.sources.BaseFDEMSrc
    The FDEM source object.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_faces,)
    for the adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of the right-hand sides times a vector. (n_faces,) for the
    standard operation. (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DCurrentDensity (simpeg/electromagnetics/frequency_domain/simulation.py, line 1400)]
signature: class Simulation3DCurrentDensity(BaseFDEMSimulation):

3D FDEM simulation in terms of the current density.

This simulation solves for the current density at each frequency.
In this formulation, the magnetic fields are defined on mesh edges and the
current densities are defined on mesh faces; i.e. it is an HJ formulation.
See the *Notes* section for a comprehensive description of the formulation.

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh.
survey : .frequency_domain.survey.Survey
    The frequency-domain EM survey.
forward_only : bool, optional
    If ``True``, the factorization for the inverse of the system matrix at each
    frequency is discarded after the fields are computed at that frequency.
    If ``False``, the factorizations of the system matrices for all frequencies are stored.
permittivity : (n_cells,) numpy.ndarray, optional
    Dielectric permittivity (F/m) defined on the entire mesh. If ``None``, electric
    displacement is ignored. Please note that `permittivity` is not an invertible
    property, and that future
    development will result in the deprecation of this propery.
storeJ : bool, optional
    Whether to compute and store the sensitivity matrix.

Notes
-----
Here, we start with the Maxwell's equations in the frequency-domain where a
:math:`+i\omega t` Fourier convention is used:

.. math::
    \begin{aligned}
    &\nabla \times \vec{E} + i\omega \vec{B} = \vec{S}_m \\
    &\nabla \times \vec{H} - \vec{J} = \vec{S}_e
    \end{aligned}

where :math:`\vec{S}_e` is an electric source term that defines a source current density,
and :math:`\vec{S}_m` magnetic source term that defines a source magnetic flux density.
For now, we neglect displacement current (the `permittivity` attribute is ``None``).
We define the constitutive relations for the electrical resistivity :math:`\rho`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{E} &= \rho \vec{J} \\
    \vec{B} &= \mu \vec{H}

We then take the inner products of all previous expressions with a vector test
function :math:`\vec{u}`. Through vector calculus identities and the divergence
theorem, we obtain:

.. math::
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{E} \; dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{E} \times \hat{n} ) \, da
    + i \omega \int_\Omega \vec{u} \cdot \vec{B} \, dv
    = \int_\Omega \vec{u} \cdot \vec{S}_m dv \\
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{H} ) \, dv
    - \int_\Omega \vec{u} \cdot \vec{J} \, dv =
    \int_\Omega \vec{u} \cdot \vec{S}_j \, dv\\
    & \int_\Omega \vec{u} \cdot \vec{E} \, dv =
    \int_\Omega \vec{u} \cdot \rho \vec{J} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{B} \, dv =
    \int_\Omega \vec{u} \cdot \mu \vec{H} \, dv

Assuming natural boundary conditions, the surface integral is zero.

The above expressions are discretized in space according to the finite volume method.
The discrete magnetic fields :math:`\mathbf{h}` are defined on mesh edges,
and the discrete current densities :math:`\mathbf{j}` are defined on mesh faces.
This implies :math:`\mathbf{b}` must be defined on mesh edges and :math:`\mathbf{e}` must
be defined on mesh faces. Where :math:`\mathbf{u_e}` and :math:`\mathbf{u_f}` represent
test functions discretized to edges and faces, respectively, we obtain the following
set of discrete inner-products:

.. math::
    &\mathbf{u_e^T C^T M_f \, e } + i \omega \mathbf{u_e^T M_e b} =
    \mathbf{u_e^T s_m} \\
    &\mathbf{u_f^T M_f \, C \, h} - \mathbf{u_f^T M_f \, j} = \mathbf{u_f^T M_f\, s_e} \\
    &\mathbf{u_f^T M_f e} = \mathbf{u_f^T M_{f\rho} j} \\
    &\mathbf{u_e^T M_e b} = \mathbf{u_e^T M_{e \mu} h}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
* :math:`\mathbf{M_e}` is the edge inner-product matrix
* :math:`\mathbf{M_f}` is the face inner-product matrix
* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities projected
  to faces
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities projected
  to edges

By cancelling like-terms and combining the discrete expressions to solve for the
current density, we obtain:

.. math::
    \mathbf{A \, j} = \mathbf{q}

where

* :math:`\mathbf{A} = \mathbf{C M_{e\mu}^{-1} C^T M_{f\rho} + i\omega \mathbf{I}`
* :math:`\mathbf{q} = - i \omega \mathbf{s_e} + \mathbf{C M_{e\mu}^{-1} s_m}`

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DCurrentDensity.getA (simpeg/electromagnetics/frequency_domain/simulation.py, line 1518)]
signature: def getA(self, freq):

Get system matrix for the frequency provided.

This method returns the system matrix for the frequency provided.
The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C M_{e\mu}^{-1} C^T M_{f\rho}} + i\omega \mathbf{I}

where

* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities
  projected to faces
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Parameters
----------
freq : float
    The frequency in Hz.

Returns
-------
(n_faces, n_faces) sp.sparse.csr_matrix
    The system matrix.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DCurrentDensity.getADeriv_rho (simpeg/electromagnetics/frequency_domain/simulation.py, line 1564)]
signature: def getADeriv_rho(self, freq, u, v, adjoint=False):

Get resistivity derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C M_{e\mu}^{-1} C^T M_{f\rho}} + i\omega \mathbf{I}

where

* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities
  projected to faces
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}_\boldsymbol{\rho}` are the set of model parameters defining
the resistivity, :math:`\mathbf{v}` is a vector and :math:`\mathbf{j}` is the discrete
current density solution, this method assumes
the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, j})}{\partial \mathbf{m}_\boldsymbol{\sigma}}
    \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, j})}{\partial \mathbf{m}_\boldsymbol{\sigma}}^T
    \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_faces,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_faces,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_faces,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DCurrentDensity.getADeriv_mu (simpeg/electromagnetics/frequency_domain/simulation.py, line 1623)]
signature: def getADeriv_mu(self, freq, u, v, adjoint=False):

Get permeability derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C M_{e\mu}^{-1} C^T M_{f\rho}} + i\omega \mathbf{I}

where

* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities
  projected to faces
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}_\boldsymbol{\mu}` are the set of model parameters defining
the permeability, :math:`\mathbf{v}` is a vector and :math:`\mathbf{j}` is the
discrete current density solution, this method assumes
the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, j})}{\partial \mathbf{m}_\boldsymbol{\mu}} \,
    \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, j})}{\partial \mathbf{m}_\boldsymbol{\mu}}^T \,
    \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_faces,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_faces,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_faces,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DCurrentDensity.getADeriv (simpeg/electromagnetics/frequency_domain/simulation.py, line 1689)]
signature: def getADeriv(self, freq, u, v, adjoint=False):

Get derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C M_{e\mu}^{-1} C^T M_{f\rho}} + i\omega \mathbf{I}

where

* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities
  projected to faces
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters defining the
electromagnetic properties, :math:`\mathbf{v}` is a vector and :math:`\mathbf{j}`
is the discrete current density solution, this method assumes
the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, j})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, j})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_faces,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_faces,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_faces,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DCurrentDensity.getRHS (simpeg/electromagnetics/frequency_domain/simulation.py, line 1750)]
signature: def getRHS(self, freq):

Get right-hand sides for the given frequency.

This method returns the right-hand sides for the frequency provided.
The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q} = - i \omega \mathbf{s_e} + \mathbf{C M_{e\mu}^{-1} s_m}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrices for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Parameters
----------
freq : float
    The frequency in Hz.

Returns
-------
(n_faces, n_sources) numpy.ndarray
    The right-hand sides.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DCurrentDensity.getRHSDeriv (simpeg/electromagnetics/frequency_domain/simulation.py, line 1791)]
signature: def getRHSDeriv(self, freq, src, v, adjoint=False):

Get right-hand side derivative times a vector for a given source and frequency.

The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q} = - i \omega \mathbf{s_e} + \mathbf{C M_{e\mu}^{-1} s_m}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrices for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters and :math:`\mathbf{v}`
is a vector, this method returns

.. math::
    \frac{\partial \mathbf{q_k}}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial \mathbf{q_k}}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
freq : int
    The frequency in Hz.
src : .frequency_domain.sources.BaseFDEMSrc
    The FDEM source object.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_faces,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of the right-hand sides times a vector. (n_faces,) for the
    standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticField (simpeg/electromagnetics/frequency_domain/simulation.py, line 1872)]
signature: class Simulation3DMagneticField(BaseFDEMSimulation):

3D FDEM simulation in terms of the magnetic field.

This simulation solves for the magnetic field at each frequency.
In this formulation, the magnetic fields are defined on mesh edges and the
current densities are defined on mesh faces; i.e. it is an HJ formulation.
See the *Notes* section for a comprehensive description of the formulation.

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh.
survey : .frequency_domain.survey.Survey
    The frequency-domain EM survey.
forward_only : bool, optional
    If ``True``, the factorization for the inverse of the system matrix at each
    frequency is discarded after the fields are computed at that frequency.
    If ``False``, the factorizations of the system matrices for all frequencies are stored.
permittivity : (n_cells,) numpy.ndarray, optional
    Dielectric permittivity (F/m) defined on the entire mesh. If ``None``,
    electric displacement is ignored. Please note that `permittivity` is not an
    invertible property, and that future
    development will result in the deprecation of this propery.
storeJ : bool, optional
    Whether to compute and store the sensitivity matrix.

Notes
-----
Here, we start with the Maxwell's equations in the frequency-domain where a
:math:`+i\omega t` Fourier convention is used:

.. math::
    \begin{aligned}
    &\nabla \times \vec{E} + i\omega \vec{B} = \vec{S}_m \\
    &\nabla \times \vec{H} - \vec{J} = \vec{S}_e
    \end{aligned}

where :math:`\vec{S}_e` is an electric source term that defines a source current density,
and :math:`\vec{S}_m` magnetic source term that defines a source magnetic flux density.
For now, we neglect displacement current (the `permittivity` attribute is ``None``).
We define the constitutive relations for the electrical resistivity :math:`\rho`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{E} &= \rho \vec{J} \\
    \vec{B} &= \mu \vec{H}

We then take the inner products of all previous expressions with a vector test
function :math:`\vec{u}`.
Through vector calculus identities and the divergence theorem, we obtain:

.. math::
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{E} \; dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{E} \times \hat{n} ) \, da
    + i \omega \int_\Omega \vec{u} \cdot \vec{B} \, dv
    = \int_\Omega \vec{u} \cdot \vec{S}_m dv \\
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{H} ) \, dv
    - \int_\Omega \vec{u} \cdot \vec{J} \, dv =
    \int_\Omega \vec{u} \cdot \vec{S}_j \, dv\\
    & \int_\Omega \vec{u} \cdot \vec{E} \, dv =
    \int_\Omega \vec{u} \cdot \rho \vec{J} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{B} \, dv =
    \int_\Omega \vec{u} \cdot \mu \vec{H} \, dv

Assuming natural boundary conditions, the surface integral is zero.

The above expressions are discretized in space according to the finite volume method.
The discrete magnetic fields :math:`\mathbf{h}` are defined on mesh edges,
and the discrete current densities :math:`\mathbf{j}` are defined on mesh faces.
This implies :math:`\mathbf{b}` must be defined on mesh edges and :math:`\mathbf{e}` must
be defined on mesh faces. Where :math:`\mathbf{u_e}` and :math:`\mathbf{u_f}` represent
test functions discretized to edges and faces, respectively, we obtain the following
set of discrete inner-products:

.. math::
    &\mathbf{u_e^T C^T M_f \, e } + i \omega \mathbf{u_e^T M_e b} =
    \mathbf{u_e^T s_m} \\
    &\mathbf{u_f^T M_f \, C \, h} - \mathbf{u_f^T M_f \, j} = \mathbf{u_f^T M_f \, s_e} \\
    &\mathbf{u_f^T M_f e} = \mathbf{u_f^T M_{f\rho} j} \\
    &\mathbf{u_e^T M_e b} = \mathbf{u_e^T M_{e \mu} h}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
* :math:`\mathbf{M_e}` is the edge inner-product matrix
* :math:`\mathbf{M_f}` is the face inner-product matrix
* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities
  projected to faces
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

By cancelling like-terms and combining the discrete expressions to solve for the
magnetic field, we obtain:

.. math::
    \mathbf{A \, h} = \mathbf{q}

where

* :math:`\mathbf{A} = \mathbf{C^T M_{f\rho} C} + i\omega \mathbf{M_{e\mu}}`
* :math:`\mathbf{q} = \mathbf{C^T M_{f\rho} s_e} + \mathbf{s_m}`

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticField.getA (simpeg/electromagnetics/frequency_domain/simulation.py, line 1982)]
signature: def getA(self, freq):

System matrix for the frequency provided.

This method returns the system matrix for the frequency provided.
The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C^T M_{f\rho} C} + i\omega \mathbf{M_{e\mu}}

where

* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities
  projected to faces
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Parameters
----------
freq : float
    The frequency in Hz.

Returns
-------
(n_edges, n_edges) sp.sparse.csr_matrix
    The system matrix.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticField.getADeriv_rho (simpeg/electromagnetics/frequency_domain/simulation.py, line 2023)]
signature: def getADeriv_rho(self, freq, u, v, adjoint=False):

Get resistivity derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C^T M_{f\rho} C} + i\omega \mathbf{M_{e\mu}}

where

* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities
  projected to faces
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Where :math:`\mathbf{m}_\boldsymbol{\sigma}` are the set of model parameters
defining the conductivity, :math:`\mathbf{v}` is a vector and :math:`\mathbf{h}`
is the discrete magnetic field solution, this method assumes
the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, h})}{\partial \mathbf{m}_\boldsymbol{\sigma}}
    \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, h})}{\partial \mathbf{m}_\boldsymbol{\sigma}}^T
    \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_edges,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_edges,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_edges,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticField.getADeriv_mu (simpeg/electromagnetics/frequency_domain/simulation.py, line 2079)]
signature: def getADeriv_mu(self, freq, u, v, adjoint=False):

Get permeability derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C^T M_{f\rho} C} + i\omega \mathbf{M_{e\mu}}

where

* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities
  projected to faces
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Where :math:`\mathbf{m}_\boldsymbol{\mu}` are the set of model parameters defining
the permeability, :math:`\mathbf{v}` is a vector and :math:`\mathbf{h}` is the
discrete magnetic field solution, this method assumes the discrete solution is
fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, h})}{\partial \mathbf{m}_\boldsymbol{\mu}}
    \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, h})}{\partial \mathbf{m}_\boldsymbol{\mu}}^T
    \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_edges,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_edges,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_edges,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticField.getADeriv (simpeg/electromagnetics/frequency_domain/simulation.py, line 2137)]
signature: def getADeriv(self, freq, u, v, adjoint=False):

Get derivative operation for the system matrix times a vector.

The system matrix at each frequency is given by:

.. math::
    \mathbf{A} = \mathbf{C^T M_{f\rho} C} + i\omega \mathbf{M_{e\mu}}

where

* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities
  projected to faces
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters defining the electromagnetic
properties, :math:`\mathbf{v}` is a vector and :math:`\mathbf{h}` is the discrete
electric field solution, this method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A \, h})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A \, h})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
freq : float
    The frequency in Hz.
u : (n_edges,) numpy.ndarray
    The solution for the fields for the current model at the specified frequency.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_edges,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of system matrix times a vector. (n_edges,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticField.getRHS (simpeg/electromagnetics/frequency_domain/simulation.py, line 2189)]
signature: def getRHS(self, freq):

Get right-hand sides for the given frequency.

This method returns the right-hand sides for the frequency provided.
The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q} = \mathbf{C^T M_{f\rho} s_e} + \mathbf{s_m}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrices for permeabilities
  projected to edges
* :math:`\mathbf{M_{f\rho}}` is the inner-product matrices for resistivities
  projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Parameters
----------
freq : float
    The frequency in Hz.

Returns
-------
(n_edges, n_sources) numpy.ndarray
    The right-hand sides.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DMagneticField.getRHSDeriv (simpeg/electromagnetics/frequency_domain/simulation.py, line 2233)]
signature: def getRHSDeriv(self, freq, src, v, adjoint=False):

Get right-hand side derivative times a vector for a given source and frequency.

The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q} = \mathbf{C^T M_{f\rho} s_e} + \mathbf{s_m}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrices for permeabilities
  projected to edges
* :math:`\mathbf{M_{f\rho}}` is the inner-product matrices for resistivities
  projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters and :math:`\mathbf{v}`
is a vector, this method returns

.. math::
    \frac{\partial \mathbf{q_k}}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial \mathbf{q_k}}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
freq : int
    The frequency in Hz.
src : .frequency_domain.sources.BaseFDEMSrc
    The FDEM source object.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation.
    (n_edges,) for the adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of the right-hand sides times a vector. (n_edges,)
    for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DHierarchicalElectricField (simpeg/electromagnetics/frequency_domain/simulation.py, line 2306)]
signature: class Simulation3DHierarchicalElectricField(BaseHierarchicalElectricalSimulation, Simulation3DElectricField):

3D hierarchical FDEM simulation in terms of the electric field.

This simulation solves for the electric field at each frequency.
In this formulation, the electric fields are defined on mesh edges and the
magnetic flux density is defined on mesh faces; i.e. it is an EB formulation.
This simulation adopts the hierarchical framework wherein:

* Thick structures are parameterized as conductivities at cell centers. This property
  and the corresponding mapping are set with `sigma` and `sigmaMap`.
* Sheet-like structures can be parameterized as conductances on mesh faces. This property
  and the corresponding mapping are set with `face_conductance` and `face_conductance_map`.
* Wire-like structures can be parameterized as area-integrated conductivities on
  mesh edges. This property and the corresponding mapping as set with
  `edge_area_conductance` and `edge_area_conductance_map`.

See the *Notes* section for a comprehensive description of the formulation.

Notes
-----
Here, we start with the Maxwell's equations in the frequency-domain where a
:math:`+i\omega t` Fourier convention is used:

.. math::
    \begin{aligned}
    &\nabla \times \vec{E} + i\omega \vec{B} = \vec{S}_m \\
    &\nabla \times \vec{H} - \vec{J} = \vec{S}_e
    \end{aligned}

where :math:`\vec{S}_e` is an electric source term that defines a source current density,
and :math:`\vec{S}_m` magnetic source term that defines a source magnetic flux density.
We define the constitutive relations for the electrical conductivity :math:`\sigma`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{J} &= \sigma \vec{E} \\
    \vec{H} &= \mu^{-1} \vec{B}

We then take the inner products of all previous expressions with a vector test function
math:`\vec{u}`. Through vector calculus identities and the divergence theorem, we obtain:

.. math::
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{E}) \, dv
    + i \omega \int_\Omega \vec{u} \cdot \vec{B} \, dv
    = \int_\Omega \vec{u} \cdot \vec{S}_m \, dv \\
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{H} \, dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{H} \times \hat{n}) \, da
    - \int_\Omega \vec{u} \cdot \vec{J} \, dv
    = \int_\Omega \vec{u} \cdot \vec{S}_j \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{J} \, dv =
    \int_\Omega \vec{u} \cdot \sigma \vec{E} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{H} \, dv =
    \int_\Omega \vec{u} \cdot \mu^{-1} \vec{B} \, dv

Assuming natural boundary conditions, the surface integral is zero.

The hierarchical approach assumes the existence of infinitesimally thin plate-like
regions between adjacent mesh faces and infinitesimally thin wire-like regions
between adjacent mesh edges. We re-express the inner-product with Ohm's law as follows:

.. math::
    \int_\Omega \vec{u} \cdot \vec{j} \, dv =&
    \sum_{n}^{nc} \int \vec{u} \cdot \sigma_n \vec{e} \, dv \\
    &+ \sum_{n}^{nf} \int \vec{u} \cdot \tau_n \vec{e} \, da \\
    &+ \sum_{n}^{ne} \int \vec{u} \cdot \kappa_n \vec{e} \, d\ell

where :math:`\sigma_n` is the conductivity in cell *n*, :math:`\tau_n` is the face
conductance on face *n*, and :math:`\kappa_n` is the area-integrated conductivity
on edge *n*.

The above expressions are discretized in space according to the finite volume method.
The discrete electric fields :math:`\mathbf{e}` are defined on mesh edges,
and the discrete magnetic flux densities :math:`\mathbf{b}` are defined on mesh faces.
This implies :math:`\mathbf{j}` must be defined on mesh edges and :math:`\mathbf{h}` must
be defined on mesh faces. Where :math:`\mathbf{u_e}` and :math:`\mathbf{u_f}` represent
test functions discretized to edges and faces, respectively, we obtain the following
set of discrete inner-products:

.. math::
    &\mathbf{u_f^T M_f C e} + i \omega \mathbf{u_f^T M_f b} =
    \mathbf{u_f^T M_f s_m} \\
    &\mathbf{u_e^T C^T M_f h} - \mathbf{u_e^T M_e j} = \mathbf{u_e^T s_e} \\
    &\mathbf{u_e^T M_e j} = \mathbf{u_e^T M_{e \Sigma} e} \\
    &\mathbf{u_f^T M_f h} = \mathbf{u_f^T M_{f \mu} b}

where

.. math::
    \mathbf{M_{e\Sigma}} = \mathbf{M_{e\sigma} + M_{e\tau} + M_{e\kappa}}

and

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_e}` is the edge inner-product matrix
* :math:`\mathbf{M_f}` is the face inner-product matrix
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{e\tau}}` is the inner-product matrix for conductances
  projected to edges
* :math:`\mathbf{M_{e\kappa}}` is the inner-product matrix for area integrated
  conductivities projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

By cancelling like-terms and combining the discrete expressions to solve for
the electric field, we obtain:

.. math::
    \mathbf{A \, e} = \mathbf{q}

where

* :math:`\mathbf{A}=\mathbf{C^T M_{f\frac{1}{\mu}} C}+i\omega \mathbf{M_{e\Sigma}}`
* :math:`\mathbf{q} = -i\omega \mathbf{s_e} + \mathbf{C^T M_{f\frac{1}{\mu}} s_m }`

[docstring: simpeg.electromagnetics.frequency_domain.simulation.Simulation3DHierarchicalMagneticFluxDensity (simpeg/electromagnetics/frequency_domain/simulation.py, line 2430)]
signature: class Simulation3DHierarchicalMagneticFluxDensity(BaseHierarchicalElectricalSimulation, Simulation3DMagneticFluxDensity):

3D hierarchical FDEM simulation in terms of the magnetic flux field.

This simulation solves for the magnetic flux density at each frequency.
In this formulation, the electric fields are defined on mesh edges and the
magnetic flux density is defined on mesh faces; i.e. it is an EB formulation.
This simulation adopts the hierarchical framework wherein:

* Thick structures are parameterized as conductivities at cell centers. This property
  and the corresponding mapping are set with `sigma` and `sigmaMap`.
* Sheet-like structures can be parameterized as conductances on mesh faces. This property
  and the corresponding mapping are set with `face_conductance` and `face_conductance_map`.
* Wire-like structures can be parameterized as area-integrated conductivities on
  mesh edges. This property and the corresponding mapping as set with
  `edge_area_conductance` and `edge_area_conductance_map`.

See the *Notes* section for a comprehensive description of the formulation.

Notes
-----
Here, we start with the Maxwell's equations in the frequency-domain where a
:math:`+i\omega t` Fourier convention is used:

.. math::
    \begin{aligned}
    &\nabla \times \vec{E} + i\omega \vec{B} = \vec{S}_m \\
    &\nabla \times \vec{H} - \vec{J} = \vec{S}_e
    \end{aligned}

where :math:`\vec{S}_e` is an electric source term that defines a source current density,
and :math:`\vec{S}_m` magnetic source term that defines a source magnetic flux density.
We define the constitutive relations for the electrical conductivity :math:`\sigma`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{J} &= \sigma \vec{E} \\
    \vec{H} &= \mu^{-1} \vec{B}

We then take the inner products of all previous expressions with a vector
test function :math:`\vec{u}`.
Through vector calculus identities and the divergence theorem, we obtain:

.. math::
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{E}) \, dv
    + i \omega \int_\Omega \vec{u} \cdot \vec{B} \, dv
    = \int_\Omega \vec{u} \cdot \vec{S}_m \, dv \\
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{H} \, dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{H} \times \hat{n}) \, da
    - \int_\Omega \vec{u} \cdot \vec{J} \, dv
    = \int_\Omega \vec{u} \cdot \vec{S}_j \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{J} \, dv =
    \int_\Omega \vec{u} \cdot \sigma \vec{E} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{H} \, dv =
    \int_\Omega \vec{u} \cdot \mu^{-1} \vec{B} \, dv

Assuming natural boundary conditions, the surface integral is zero.

The hierarchical approach assumes the existence of infinitesimally thin plate-like
regions between adjacent mesh faces and infinitesimally thin wire-like regions
between adjacent mesh edges. We re-express the inner-product with Ohm's law as follows:

.. math::
    \int_\Omega \vec{u} \cdot \vec{j} \, dv =&
    \sum_{n}^{nc} \int \vec{u} \cdot \sigma_n \vec{e} \, dv \\
    &+ \sum_{n}^{nf} \int \vec{u} \cdot \tau_n \vec{e} \, da \\
    &+ \sum_{n}^{ne} \int \vec{u} \cdot \kappa_n \vec{e} \, d\ell

where :math:`\sigma_n` is the conductivity in cell *n*, :math:`\tau_n` is the face
conductance on face *n*, and :math:`\kappa_n` is the area-integrated conductivity
on edge *n*.

The above expressions are discretized in space according to the finite volume method.
The discrete electric fields :math:`\mathbf{e}` are defined on mesh edges,
and the discrete magnetic flux densities :math:`\mathbf{b}` are defined on mesh faces.
This implies :math:`\mathbf{j}` must be defined on mesh edges and :math:`\mathbf{h}` must
be defined on mesh faces. Where :math:`\mathbf{u_e}` and :math:`\mathbf{u_f}` represent
test functions discretized to edges and faces, respectively, we obtain the following
set of discrete inner-products:

.. math::
    &\mathbf{u_f^T M_f C e} + i \omega \mathbf{u_f^T M_f b} =
    \mathbf{u_f^T M_f s_m} \\
    &\mathbf{u_e^T C^T M_f h} - \mathbf{u_e^T M_e j} = \mathbf{u_e^T s_e} \\
    &\mathbf{u_e^T M_e j} = \mathbf{u_e^T M_{e\Sigma} e} \\
    &\mathbf{u_f^T M_f h} = \mathbf{u_f^T M_{f \mu} b}

where:

.. math::
    \mathbf{M_{e\Sigma}} = \mathbf{M_{e\sigma} + M_{e\tau} + M_{e\kappa}}

and

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_e}` is the edge inner-product matrix
* :math:`\mathbf{M_f}` is the face inner-product matrix
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for electrical conductivities
  projected to edges
* :math:`\mathbf{M_{e\tau}}` is the inner-product matrix for conductances
  projected to edges
* :math:`\mathbf{M_{e\kappa}}` is the inner-product matrix for area integrated
  conductivities projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

By cancelling like-terms and combining the discrete expressions to solve for the
magnetic flux density, we obtain:

.. math::
    \mathbf{A \, b} = \mathbf{q}

where

* :math:`\mathbf{A}=\mathbf{C M_{e\Sigma}^{-1}C^T M_{f\frac{1}{\mu}}}+i\omega \mathbf{I}`
* :math:`\mathbf{q}=\mathbf{C M_{e\Sigma}^{-1}s_e} + \mathbf{s_m}`
