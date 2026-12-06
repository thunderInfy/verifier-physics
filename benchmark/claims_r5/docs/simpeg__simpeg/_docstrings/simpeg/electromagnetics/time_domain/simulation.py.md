# Docstrings from simpeg/electromagnetics/time_domain/simulation.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.time_domain.simulation (simpeg/electromagnetics/time_domain/simulation.py, line 1)]
signature: module simpeg.electromagnetics.time_domain.simulation

3D TDEM simulations.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation (simpeg/electromagnetics/time_domain/simulation.py, line 21)]
signature: class BaseTDEMSimulation(BaseTimeSimulation, BaseEMSimulation):

Base class for quasi-static TDEM simulation with finite volume.

This class is used to define properties and methods necessary for solving
3D time-domain EM problems. In the quasi-static regime, we ignore electric
displacement, and Maxwell's equations are expressed as:

.. math::
    \begin{aligned}
    \nabla \times \vec{e} + \frac{\partial \vec{b}}{\partial t}
    &= -\frac{\partial \vec{s}_m}{\partial t} \\
    \nabla \times \vec{h} - \vec{j} &= \vec{s}_e
    \end{aligned}

where the constitutive relations between fields and fluxes are given by:

* :math:`\vec{j} = \sigma \vec{e}`
* :math:`\vec{b} = \mu \vec{h}`

and:

* :math:`\vec{s}_m` represents a magnetic source term
* :math:`\vec{s}_e` represents a current source term

Child classes of ``BaseTDEMSimulation`` solve the above expression numerically
for various cases using mimetic finite volume and backward Euler time discretization.

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh.
survey : .time_domain.survey.Survey
    The time-domain EM survey.
dt_threshold : float
    Threshold used when determining the unique time-step lengths.
store_factors : bool, optional
    Whether to store the factorization of the system matrix for each unique
    time-step length, so they can be reused by `Jvec` and `Jtvec`.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation.survey (simpeg/electromagnetics/time_domain/simulation.py, line 74)]
signature: def survey(self):

The TDEM survey object.

Returns
-------
.time_domain.survey.Survey
    The TDEM survey object.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation.dt_threshold (simpeg/electromagnetics/time_domain/simulation.py, line 93)]
signature: def dt_threshold(self):

Threshold used when determining the unique time-step lengths.

The number of linear systems that must be factored to solve the forward
problem is equal to the number of unique time-step lengths. *dt_threshold*
effectively sets the round-off error when determining the unique time-step
lengths used by the simulation.

Returns
-------
float
    Threshold used when determining the unique time-step lengths.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation.store_factors (simpeg/electromagnetics/time_domain/simulation.py, line 115)]
signature: def store_factors(self):

Whether the factorization for each unique time step is stored.

If True, the factorizations of the system matrix (and its transpose) are kept
between calls to `fields`, `Jvec`, and `Jtvec`. This can significantly speed
up the sensitivity operations in an inversion, at the cost of increased
memory usage. The stored factors are released the next time `fields` is
called, or when this property is set to False.

Returns
-------
bool

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation._get_stored_factor (simpeg/electromagnetics/time_domain/simulation.py, line 137)]
signature: def _get_stored_factor(self, tInd):

Get the factorization of the system matrix at a time step.

The factorization is created if it does not exist yet. The factorizations are
keyed by the time step length, and the transposed solves needed by `Jtvec` use
the `T` of the same factorization. If `store_factors` is False, only the most
recent factorization is kept (`fields`, `Jvec` and `Jtvec` release it when
they finish).

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation.fields (simpeg/electromagnetics/time_domain/simulation.py, line 166)]
signature: def fields(self, m):

Compute and return the fields for the model provided.

Parameters
----------
m : (n_param,) numpy.ndarray
    The model.

Returns
-------
.time_domain.fields.FieldsTDEM
    The TDEM fields object.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation.Jvec (simpeg/electromagnetics/time_domain/simulation.py, line 219)]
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
f : .time_domain.fields.FieldsTDEM, optional
    Fields solved for all sources.

Returns
-------
(n_data,) numpy.ndarray
    The sensitivity matrix times a vector.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation.Jtvec (simpeg/electromagnetics/time_domain/simulation.py, line 329)]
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
f : .time_domain.fields.FieldsTDEM, optional
    Fields solved for all sources.

Returns
-------
(n_param,) numpy.ndarray
    The adjoint sensitivity matrix times a vector.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation.getSourceTerm (simpeg/electromagnetics/time_domain/simulation.py, line 473)]
signature: def getSourceTerm(self, tInd):

Return the discrete source terms for the time index provided.

This method computes and returns the discrete magnetic and electric source terms for
all soundings at the time index provided. The exact shape and implementation of source
terms when solving for the fields at each time-step is formulation dependent.

For definitions of the discrete magnetic (:math:`\mathbf{s_m}`) and electric
(:math:`\mathbf{s_e}`) source terms for each simulation, see the *Notes* sections
of the docstrings for:

* :class:`.time_domain.Simulation3DElectricField`
* :class:`.time_domain.Simulation3DMagneticField`
* :class:`.time_domain.Simulation3DCurrentDensity`
* :class:`.time_domain.Simulation3DMagneticFluxDensity`

Parameters
----------
tInd : int
    The time index. Value between ``[0, n_steps]``.

Returns
-------
s_m : numpy.ndarray
    The magnetic sources terms. (n_faces, n_sources) for EB-formulations.
    (n_edges, n_sources) for HJ-formulations.
s_e : numpy.ndarray
    The electric sources terms. (n_edges, n_sources) for EB-formulations.
    (n_faces, n_sources) for HJ-formulations.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation.getInitialFields (simpeg/electromagnetics/time_domain/simulation.py, line 519)]
signature: def getInitialFields(self):

Return the fields for all sources at the initial time.

Returns
-------
(n_edges or n_faces, n_sources) numpy.ndarray
    The fields for all sources at the initial time.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation.getInitialFieldsDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 544)]
signature: def getInitialFieldsDeriv(self, src, v, adjoint=False, f=None):

Return derivative of initial fields with respect to the model for a given source.

For a given source object `src`, let :math:`\mathbf{u_0}` represent the initial
fields discretized to the mesh. Where :math:`\mathbf{m}` are the model parameters
and :math:`\mathbf{v}` is a vector, this method computes and returns:

.. math::
    \dfrac{\partial \mathbf{u_0}}{\partial \mathbf{m}} \, \mathbf{v}

or the adjoint operation:

.. math::
    \dfrac{\partial \mathbf{u_0}}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
src : .time_domain.sources.BaseTDEMSrc
    A TDEM source.
v : numpy.ndarray
    A vector of appropriate dimension. When `adjoint` is ``False``, `v` is a
    (n_param,) numpy.ndarray. When `adjoint` is ``True``, `v` is a
    (n_edges or n_faces,) numpy.ndarray.
adjoint : bool
    Whether to perform the adjoint operation.
f : .time_domain.fields.BaseTDEMFields, optional
    The TDEM fields object.

Returns
-------
numpy.ndarray
    Derivatives of the initial fields with respect to the model for
    a given source.
    (n_edges or n_faces,) numpy.ndarray when ``adjoint`` is ``False``.
    (n_param,) numpy.ndarray when ``adjoint`` is ``True``.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation.Adcinv (simpeg/electromagnetics/time_domain/simulation.py, line 605)]
signature: def Adcinv(self):

Inverse of the factored system matrix for the DC resistivity problem.

The solution to the DC resistivity problem is necessary at the initial time for
galvanic sources whose currents are non-zero at the initial time.
This property is used to compute and store the inverse of the factored linear system
matrix for the DC resistivity problem given by:

.. math::
    \mathbf{A_{dc}} \, \boldsymbol{\phi_0} = \mathbf{q_{dc}}

where :math:`\mathbf{A_{dc}}` is the system matrix, :math:`\boldsymbol{\phi_0}`
represents the discrete solution for the electric potential and :math:`\mathbf{q_{dc}}`
is the discrete right-hand side. Electric fields are computed by applying a discrete
gradient operator to the discrete electric potential solution.

Returns
-------
pymatsolver.solvers.Base
    Inver of the factored systems matrix for the DC resistivity problem.

Notes
-----
See the docstrings for :class:`.resistivity.BaseDCSimulation`,
:class:`.resistivity.Simulation3DCellCentered` and
:class:`.resistivity.Simulation3DNodal` to learn
more about how the DC resistivity problem is solved.

[docstring: simpeg.electromagnetics.time_domain.simulation.BaseTDEMSimulation._delete_on_model_update (simpeg/electromagnetics/time_domain/simulation.py, line 646)]
signature: def _delete_on_model_update(self):

List of model-dependent attributes to clean upon model update.

Some of the TDEM simulation's attributes are model-dependent. This property specifies
the model-dependent attributes that much be cleared when the model is updated.

Returns
-------
list of str
    List of the model-dependent attributes to clean upon model update.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticFluxDensity (simpeg/electromagnetics/time_domain/simulation.py, line 673)]
signature: class Simulation3DMagneticFluxDensity(BaseTDEMSimulation):

3D TDEM simulation in terms of the magnetic flux density.

This simulation solves for the magnetic flux density at each time-step.
In this formulation, the electric fields are defined on mesh edges and the
magnetic flux density is defined on mesh faces; i.e. it is an EB formulation.
See the *Notes* section for a comprehensive description of the formulation.

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh.
survey : .time_domain.survey.Survey
    The time-domain EM survey.
dt_threshold : float
    Threshold used when determining the unique time-step lengths.

Notes
-----
Here, we start with the quasi-static approximation for Maxwell's equations by neglecting
electric displacement:

.. math::
    &\nabla \times \vec{e} + \frac{\partial \vec{b}}{\partial t} =
    - \frac{\partial \vec{s}_m}{\partial t} \\
    &\nabla \times \vec{h} - \vec{j} = \vec{s}_e

where :math:`\vec{s}_e` is an electric source term that defines a source current density,
and :math:`\vec{s}_m` magnetic source term that defines a source magnetic flux density.
We define the constitutive relations for the electrical conductivity :math:`\sigma`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{j} &= \sigma \vec{e} \\
    \vec{h} &= \mu^{-1} \vec{b}

We then take the inner products of all previous expressions with a vector test function
:math:`\vec{u}`. Through vector calculus identities and the divergence theorem, we obtain:

.. math::
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{e}) \, dv
    + \int_\Omega \vec{u} \cdot \frac{\partial \vec{b}}{\partial t} \, dv
    = - \int_\Omega \vec{u} \cdot \frac{\partial \vec{s}_m}{\partial t} \, dv \\
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{h} \, dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{h} \times \hat{n}) \, da
    - \int_\Omega \vec{u} \cdot \vec{j} \, dv =
    \int_\Omega \vec{u} \cdot \vec{s}_e \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{j} \, dv =
    \int_\Omega \vec{u} \cdot \sigma \vec{e} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{h} \, dv =
    \int_\Omega \vec{u} \cdot \mu^{-1} \vec{b} \, dv

Assuming natural boundary conditions, the surface integral is zero.

The above expressions are discretized in space according to the finite volume method.
The discrete electric fields :math:`\mathbf{e}` are defined on mesh edges,
and the discrete magnetic flux densities :math:`\mathbf{b}` are defined on mesh faces.
This implies :math:`\mathbf{j}` must be defined on mesh edges and :math:`\mathbf{h}` must
be defined on mesh faces. Where :math:`\mathbf{u_e}` and :math:`\mathbf{u_f}` represent
test functions discretized to edges and faces, respectively, we obtain the following
set of discrete inner-products:

.. math::
    &\mathbf{u_f^T C e} + \mathbf{u_f^T } \, \frac{\partial \mathbf{b}}{\partial t}
    = - \mathbf{u_f^T } \, \frac{\partial \mathbf{s_m}}{\partial t} \\
    &\mathbf{u_e^T C^T M_f h} - \mathbf{u_e^T M_e j} = \mathbf{u_e^T s_e} \\
    &\mathbf{u_e^T M_e j} = \mathbf{u_e^T M_{e\sigma} e} \\
    &\mathbf{u_f^T M_f h} = \mathbf{u_f^T M_{f \frac{1}{\mu}} b}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_e}` is the edge inner-product matrix
* :math:`\mathbf{M_f}` is the face inner-product matrix
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrix for inverse
  permeabilities projected to faces

By cancelling like-terms and combining the discrete expressions in terms of the
magnetic flux density, we obtain:

.. math::
    \mathbf{C M_{e\sigma}^{-1} C^T M_{f\frac{1}{\mu}} b}
    + \frac{\partial \mathbf{b}}{\partial t}
    = \mathbf{C M_{e\sigma}^{-1}} \mathbf{s_e}
    - \frac{\partial \mathbf{s_m}}{\partial t}

Finally, we discretize in time according to backward Euler. The discrete magnetic flux
density on mesh faces at time :math:`t_k > t_0` is obtained by solving the following
at each time-step:

.. math::
    \mathbf{A}_k \mathbf{b}_k = \mathbf{q_k} - \mathbf{B}_k \mathbf{b}_{k-1}

where :math:`\Delta t_k = t_k - t_{k-1}` and

.. math::
    &\mathbf{A}_k = \mathbf{C M_{e\sigma}^{-1} C^T M_{f\frac{1}{\mu}}}
    + \frac{1}{\Delta t_k} \mathbf{I} \\
    &\mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{I}\\
    &\mathbf{q}_k = \mathbf{C M_{e\sigma}^{-1}} \mathbf{s}_{\mathbf{e}, k} \;
    - \; \frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{m}, k}
    - \mathbf{s}_{\mathbf{m}, k-1} \big ]

Although the following system is never explicitly formed, we can represent
the solution at all time-steps as:

.. math::
    \begin{bmatrix}
    \mathbf{A_1} & & & & \\
    \mathbf{B_2} & \mathbf{A_2} & & & \\
    & & \ddots & & \\
    & & & \mathbf{B_n} & \mathbf{A_n}
    \end{bmatrix}
    \begin{bmatrix}
    \mathbf{b_1} \\ \mathbf{b_2} \\ \vdots \\ \mathbf{b_n}
    \end{bmatrix} =
    \begin{bmatrix}
    \mathbf{q_1} \\ \mathbf{q_2} \\ \vdots \\ \mathbf{q_n}
    \end{bmatrix} -
    \begin{bmatrix}
    \mathbf{B_1 b_0} \\ \mathbf{0} \\ \vdots \\ \mathbf{0}
    \end{bmatrix}

where the magnetic flux densities at the initial time :math:`\mathbf{b_0}`
are computed analytically or numerically depending on whether the source
carries non-zero current at the initial time.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticFluxDensity.getAdiag (simpeg/electromagnetics/time_domain/simulation.py, line 811)]
signature: def getAdiag(self, tInd):

Return diagonal system matrix for the given time-step index.

This method returns the diagonal system matrix for the time-step index provided:

.. math::
    \mathbf{A}_k = \mathbf{C M_{e\sigma}^{-1} C^T M_{f\frac{1}{\mu}}}
    + \frac{1}{\Delta t_k} \mathbf{I}

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{I}` is the identity matrix
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{M_{e \sigma}}` is the conductivity inner-product matrix on edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inverse permeability inner-product
  matrix on faces

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.

Returns
-------
(n_faces, n_faces) sp.sparse.csr_matrix
    The diagonal system matrix.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticFluxDensity.getAdiagDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 856)]
signature: def getAdiagDeriv(self, tInd, u, v, adjoint=False):

Return derivative operation for the diagonal system matrix times a vector.

The diagonal system matrix for time-step index *k* is given by:

.. math::
    \mathbf{A}_k = \mathbf{C M_{e\sigma}^{-1} C^T M_{f\frac{1}{\mu}}}
    + \frac{1}{\Delta t_k} \mathbf{I}

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{I}` is the identity matrix
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{M_{e \sigma}}` is the conductivity inner-product matrix on edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inverse permeability inner-product
  matrix on faces

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters, :math:`\mathbf{v}` is a
vector and :math:`\mathbf{b_k}` is the discrete solution for time-step *k*, this
method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A_k \, b_k})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A_k \, b_k})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.
u : (n_faces,) numpy.ndarray
    The solution for the fields for the current model; i.e. :math:`\mathbf{b_k}`.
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

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticFluxDensity.getAsubdiag (simpeg/electromagnetics/time_domain/simulation.py, line 925)]
signature: def getAsubdiag(self, tInd):

Return sub-diagonal system matrix for the time-step index provided.

This method returns the sub-diagonal system matrix for the time-step index provided:

.. math::
    \mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{I}

where :math:`\Delta t_k` is the step length and :math:`\mathbf{I}` is the identity
matrix.

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time index; between ``[0, n_steps-1]``.

Returns
-------
(n_faces, n_faces) sp.sparse.csr_matrix
    The sub-diagonal system matrix.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticFluxDensity.getAsubdiagDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 958)]
signature: def getAsubdiagDeriv(self, tInd, u, v, adjoint=False):

Return derivative operation for the sub-diagonal system matrix times a vector.

The sub-diagonal system matrix for time-step index *k* is given by:

.. math::
    \mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{I}

where :math:`\Delta t_k` is the step length and :math:`\mathbf{I}` is the identity
matrix.

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters, :math:`\mathbf{v}` is a
vector and :math:`\mathbf{b_{k-1}}` is the discrete solution for the previous
time-step, this method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{B_k \, b_{k-1}})}{\partial \mathbf{m}} \, \mathbf{v}
    = \mathbf{0}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{B_k \, b_{k-1}})}{\partial \mathbf{m}}^T \, \mathbf{v}
    = \mathbf{0}

The derivative operation returns a vector of zeros because the sub-diagonal
system matrix does not depend on the model!!!

Parameters
----------
tInd : int
    The time index; between ``[0, n_steps-1]``.
u : (n_faces,) numpy.ndarray
    The solution for the fields for the current model for the previous time-step;
    i.e. :math:`\mathbf{b_{k-1}}`.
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

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticFluxDensity.getRHS (simpeg/electromagnetics/time_domain/simulation.py, line 1010)]
signature: def getRHS(self, tInd):

Return right-hand sides for the given time index.

This method returns the right-hand sides for the time index provided.
The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q}_k = \mathbf{C M_{e\sigma}^{-1}} \mathbf{s}_{\mathbf{e}, k} \;
    - \; \frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{m}, k}
    - \mathbf{s}_{\mathbf{m}, k-1} \big ]

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
* :math:`\mathbf{M_{e\sigma}}` is the inner-product matrix for conductivities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticFluxDensity`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time index; between ``[0, n_steps]``.

Returns
-------
(n_faces, n_sources) numpy.ndarray
    The right-hand sides.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticFluxDensity.getRHSDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 1054)]
signature: def getRHSDeriv(self, tInd, src, v, adjoint=False):

Return right-hand side derivative times a vector for a given source and time index.

The right-hand side for a given source at time index *k* is constructed according to:

.. math::
    \mathbf{q}_k = \mathbf{C M_{e\sigma}^{-1}} \mathbf{s}_{\mathbf{e}, k} \;
    - \; \frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{m}, k}
    - \mathbf{s}_{\mathbf{m}, k-1} \big ]

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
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
tInd : int
    The time index; between ``[0, n_steps]``.
src : .time_domain.sources.BaseTDEMSrc
    The TDEM source object.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_faces,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of the right-hand sides times a vector. (n_faces,) for the
    standard operation. (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DElectricField (simpeg/electromagnetics/time_domain/simulation.py, line 1136)]
signature: class Simulation3DElectricField(BaseTDEMSimulation):

3D TDEM simulation in terms of the electric field.

This simulation solves for the electric field at each time-step.
In this formulation, the electric fields are defined on mesh edges and the
magnetic flux density is defined on mesh faces; i.e. it is an EB formulation.
See the *Notes* section for a comprehensive description of the formulation.

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh.
survey : .time_domain.survey.Survey
    The time-domain EM survey.
dt_threshold : float
    Threshold used when determining the unique time-step lengths.

Notes
-----
Here, we start with the quasi-static approximation for Maxwell's equations by neglecting
electric displacement:

.. math::
    &\nabla \times \vec{e} + \frac{\partial \vec{b}}{\partial t} =
    - \frac{\partial \vec{s}_m}{\partial t} \\
    &\nabla \times \vec{h} - \vec{j} = \vec{s}_e

where :math:`\vec{s}_e` is an electric source term that defines a source current density,
and :math:`\vec{s}_m` magnetic source term that defines a source magnetic flux density.
We define the constitutive relations for the electrical conductivity :math:`\sigma`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{j} &= \sigma \vec{e} \\
    \vec{h} &= \mu^{-1} \vec{b}

We then take the inner products of all previous expressions with a vector test
function :math:`\vec{u}`. Through vector calculus identities and the divergence theorem,
we obtain:

.. math::
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{e}) \, dv
    + \int_\Omega \vec{u} \cdot \frac{\partial \vec{b}}{\partial t} \, dv
    = - \int_\Omega \vec{u} \cdot \frac{\partial \vec{s}_m}{\partial t} \, dv \\
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{h} \, dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{h} \times \hat{n}) \, da
    - \int_\Omega \vec{u} \cdot \vec{j} \, dv =
    \int_\Omega \vec{u} \cdot \vec{s}_e \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{j} \, dv =
    \int_\Omega \vec{u} \cdot \sigma \vec{e} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{h} \, dv =
    \int_\Omega \vec{u} \cdot \mu^{-1} \vec{b} \, dv

Assuming natural boundary conditions, the surface integral is zero.

The above expressions are discretized in space according to the finite volume method.
The discrete electric fields :math:`\mathbf{e}` are defined on mesh edges,
and the discrete magnetic flux densities :math:`\mathbf{b}` are defined on mesh faces.
This implies :math:`\mathbf{j}` must be defined on mesh edges and :math:`\mathbf{h}` must
be defined on mesh faces. Where :math:`\mathbf{u_e}` and :math:`\mathbf{u_f}` represent
test functions discretized to edges and faces, respectively, we obtain the following
set of discrete inner-products:

.. math::
    &\mathbf{u_f^T C e} + \mathbf{u_f^T } \, \frac{\partial \mathbf{b}}{\partial t}
    = - \mathbf{u_f^T } \, \frac{\partial \mathbf{s_m}}{\partial t} \\
    &\mathbf{u_e^T C^T M_f h} - \mathbf{u_e^T M_e j} = \mathbf{u_e^T s_e} \\
    &\mathbf{u_e^T M_e j} = \mathbf{u_e^T M_{e\sigma} e} \\
    &\mathbf{u_f^T M_f h} = \mathbf{u_f^T M_{f \frac{1}{\mu}} b}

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

By cancelling like-terms and combining the discrete expressions in terms of the
electric field, we obtain:

.. math::
    \mathbf{C^T M_{f\frac{1}{\mu}} C e}
    + \mathbf{M_{e\sigma}}\frac{\partial \mathbf{e}}{\partial t}
    = \mathbf{C^T M_{f\frac{1}{\mu}}} \frac{\partial \mathbf{s_m}}{\partial t}
    - \frac{\partial \mathbf{s_e}}{\partial t}

Finally, we discretize in time according to backward Euler. The discrete electric fields
on mesh edges at time :math:`t_k > t_0` is obtained by solving the following at each
time-step:

.. math::
    \mathbf{A}_k \mathbf{b}_k = \mathbf{q}_k - \mathbf{B}_k \mathbf{b}_{k-1}

where :math:`\Delta t_k = t_k - t_{k-1}` and

.. math::
    &\mathbf{A}_k = \mathbf{C^T M_{f\frac{1}{\mu}} C}
    + \frac{1}{\Delta t_k} \mathbf{M_{e\sigma}} \\
    &\mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{M_{e\sigma}} \\
    &\mathbf{q}_k = \frac{1}{\Delta t_k} \mathbf{C^T M_{f\frac{1}{\mu}}}
    \big [ \mathbf{s}_{\mathbf{m}, k} - \mathbf{s}_{\mathbf{m}, k-1} \big ]
    -\frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{e}, k}
    - \mathbf{s}_{\mathbf{e}, k-1} \big ]

Although the following system is never explicitly formed, we can represent
the solution at all time-steps as:

.. math::
    \begin{bmatrix}
    \mathbf{A_1} & & & & \\
    \mathbf{B_2} & \mathbf{A_2} & & & \\
    & & \ddots & & \\
    & & & \mathbf{B_n} & \mathbf{A_n}
    \end{bmatrix}
    \begin{bmatrix}
    \mathbf{e_1} \\ \mathbf{e_2} \\ \vdots \\ \mathbf{e_n}
    \end{bmatrix} =
    \begin{bmatrix}
    \mathbf{q_1} \\ \mathbf{q_2} \\ \vdots \\ \mathbf{q_n}
    \end{bmatrix} -
    \begin{bmatrix}
    \mathbf{B_1 e_0} \\ \mathbf{0} \\ \vdots \\ \mathbf{0}
    \end{bmatrix}

where the electric fields at the initial time :math:`\mathbf{e_0}`
are computed analytically or numerically depending on whether the
source is galvanic and carries non-zero current at the initial time.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DElectricField.getAdiag (simpeg/electromagnetics/time_domain/simulation.py, line 1426)]
signature: def getAdiag(self, tInd):

Return diagonal system matrix for the time-step index provided.

This method returns the diagonal system matrix for the time-step index provided:

.. math::
    \mathbf{A}_k = \mathbf{C^T M_{f\frac{1}{\mu}} C}
    + \frac{1}{\Delta t_k} \mathbf{M_{e\sigma}}

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{M_{e \sigma}}` is the conductivity inner-product matrix on edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inverse permeability
  inner-product matrix on faces

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.

Returns
-------
(n_edges, n_edges) sp.sparse.csr_matrix
    The diagonal system matrix.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DElectricField.getAdiagDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 1466)]
signature: def getAdiagDeriv(self, tInd, u, v, adjoint=False):

Return derivative operation for the diagonal system matrix times a vector.

The diagonal system matrix for time-step index *k* is given by:

.. math::
    \mathbf{A}_k = \mathbf{C^T M_{f\frac{1}{\mu}} C} +
    \frac{1}{\Delta t_k} \mathbf{M_{e\sigma}}

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{M_{e \sigma}}` is the conductivity inner-product matrix on edges
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inverse permeability inner-product
  matrix on faces

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters, :math:`\mathbf{v}` is a
vector and :math:`\mathbf{e_k}` is the discrete solution for time-step *k*, this
method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A_k \, e_k})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A_k \, e_k})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.
u : (n_edges,) numpy.ndarray
    The solution for the fields for the current model for the specified time-step;
    i.e. :math:`\mathbf{e_k}`.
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

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DElectricField.getAsubdiag (simpeg/electromagnetics/time_domain/simulation.py, line 1524)]
signature: def getAsubdiag(self, tInd):

Return sub-diagonal system matrix for the time-step index provided.

This method returns the sub-diagonal system matrix for the time-step index provided:

.. math::
    \mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{M_{e\sigma}}

where :math:`\Delta t_k` is the step-length and :math:`\mathbf{M_{e \sigma}}` is the
conductivity inner-product matrix on edges.

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.

Returns
-------
(n_edges, n_edges) sp.sparse.csr_matrix
    The sub-diagonal system matrix.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DElectricField.getAsubdiagDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 1555)]
signature: def getAsubdiagDeriv(self, tInd, u, v, adjoint=False):

Return derivative operation for the sub-diagonal system matrix times a vector.

The sub-diagonal system matrix for time-step index *k* is given by:

.. math::
    \mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{M_{e\sigma}}

where :math:`\Delta t_k` is the step-length and :math:`\mathbf{M_{e \sigma}}` is the
conductivity inner-product matrix on edges.

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters, :math:`\mathbf{v}` is
a vector and :math:`\mathbf{e_{k-1}}` is the discrete solution for the previous
time-step, this method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{B_k \, e_{k-1}})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{B_k \, e_{k-1}})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.
u : (n_edges,) numpy.ndarray
    The solution for the fields for the current model for the previous time-step;
    i.e. :math:`\mathbf{e_{k-1}}`.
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

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DElectricField.getRHS (simpeg/electromagnetics/time_domain/simulation.py, line 1607)]
signature: def getRHS(self, tInd):

Return right-hand sides for the given time index.

This method returns the right-hand sides for the time index provided.
The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q}_k =
    -\frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{e}, k}
    - \mathbf{s}_{\mathbf{e}, k-1} \big ]
    - \frac{1}{\Delta t_k} \mathbf{C^T M_{f\frac{1}{\mu}}}
    \big [ \mathbf{s}_{\mathbf{m}, k} - \mathbf{s}_{\mathbf{m}, k-1} \big ]

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_{f\frac{1}{\mu}}}` is the inner-product matrices for
  inverse permeabilities projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DElectricField`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time index; between ``[0, n_steps]``.

Returns
-------
(n_edges, n_sources) numpy.ndarray
    The right-hand sides.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DElectricField.getRHSDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 1652)]
signature: def getRHSDeriv(self, tInd, src, v, adjoint=False):

Return right-hand side derivative times a vector for a given source and time index.

The right-hand side for a given source at time index *k* is constructed according to:

.. math::
    \mathbf{q}_k =
    -\frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{e}, k}
    - \mathbf{s}_{\mathbf{e}, k-1} \big ]
    - \frac{1}{\Delta t_k} \mathbf{C^T M_{f\frac{1}{\mu}} }
    \big [ \mathbf{s}_{\mathbf{m}, k} - \mathbf{s}_{\mathbf{m}, k-1} \big ]



* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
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
tInd : int
    The time index; between ``[0, n_steps]``.
src : .time_domain.sources.BaseTDEMSrc
    The TDEM source object.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_edges,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of the right-hand sides times a vector. (n_edges,) for the
    standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DElectricField.getAdc (simpeg/electromagnetics/time_domain/simulation.py, line 1709)]
signature: def getAdc(self):

Return the system matrix for the DC resistivity problem.

The solution to the DC resistivity problem is necessary at the initial time for
galvanic sources whose currents are non-zero at the initial time.
The discrete solution to the 3D DC resistivity problem is expressed as:

.. math::
    \mathbf{A_{dc}}\,\boldsymbol{\phi_0} = \mathbf{q_{dc}}

where :math:`\mathbf{A_{dc}}` is the DC resistivity system matrix,
:math:`\boldsymbol{\phi_0}` is the discrete solution for the electric potentials
at the initial time, and :math:`\mathbf{q_{dc}}`
is the galvanic source term. This method returns the system matrix
for the nodal formulation, i.e.:

.. math::
    \mathbf{A_{dc}} = \mathbf{G^T \, M_{e\sigma} \, G}

where :math:`\mathbf{G}` is the nodal gradient operator with imposed boundary
conditions, and :math:`\mathbf{M_{e\sigma}}` is the inner product matrix for
conductivities projected to edges.

The electric fields at the initial time :math:`\mathbf{e_0}` are obtained by
applying the nodal gradient operator. I.e.:

.. math::
    \mathbf{e_0} = \mathbf{G} \, \boldsymbol{\phi_0}

See the *Notes* section of the doc strings for :class:`.resistivity.Simulation3DNodal`
for a full description of the nodal DC resistivity formulation.

Returns
-------
(n_nodes, n_nodes) sp.sparse.csr_matrix
    The system matrix for the DC resistivity problem.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DElectricField.getAdcDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 1753)]
signature: def getAdcDeriv(self, u, v, adjoint=False):

Return derivative operation for the DC resistivity system matrix times a vector.

The discrete solution to the 3D DC resistivity problem is expressed as:

.. math::
    \mathbf{A_{dc}}\boldsymbol{\phi_0} = \mathbf{q_{dc}}

where :math:`\mathbf{A_{dc}}` is the DC resistivity system matrix,
:math:`\boldsymbol{\phi_0}` is the discrete solution for the electric potentials
at the initial time, and :math:`\mathbf{q_{dc}}`
is the galvanic source term. For a vector :math:`\mathbf{v}`, this method assumes
the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A_{dc}}\boldsymbol{\phi_0})}{\partial \mathbf{m}}
    \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A_{dc}}\boldsymbol{\phi_0})}{\partial \mathbf{m}}^T
    \, \mathbf{v}

Parameters
----------
u : (n_nodes,) numpy.ndarray
    The solution for the fields for the current model; i.e. electric potentials
    at nodes.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_nodes,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of the DC resistivity system matrix times a vector.
    (n_nodes,) for the standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticField (simpeg/electromagnetics/time_domain/simulation.py, line 1811)]
signature: class Simulation3DMagneticField(BaseTDEMSimulation):

3D TDEM simulation in terms of the magnetic field.

This simulation solves for the magnetic field at each time-step.
In this formulation, the magnetic fields are defined on mesh edges and the
current density is defined on mesh faces; i.e. it is an HJ formulation.
See the *Notes* section for a comprehensive description of the formulation.

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh.
survey : .time_domain.survey.Survey
    The time-domain EM survey.
dt_threshold : float
    Threshold used when determining the unique time-step lengths.

Notes
-----
Here, we start with the quasi-static approximation for Maxwell's equations by neglecting
electric displacement:

.. math::
    &\nabla \times \vec{e} + \frac{\partial \vec{b}}{\partial t} =
    - \frac{\partial \vec{s}_m}{\partial t} \\
    &\nabla \times \vec{h} - \vec{j} = \vec{s}_e

where :math:`\vec{s}_e` is an electric source term that defines a source current density,
and :math:`\vec{s}_m` magnetic source term that defines a source magnetic flux density.
We define the constitutive relations for the electrical resistivity :math:`\rho`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{e} &= \rho \vec{e} \\
    \vec{b} &= \mu \vec{h}

We then take the inner products of all previous expressions with a vector test
function :math:`\vec{u}`. Through vector calculus identities and the divergence theorem,
we obtain:

.. math::
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{e} \; dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{e} \times \hat{n} ) \, da
    + \int_\Omega \vec{u} \cdot \frac{\partial \vec{b}}{\partial t} \, dv
    = - \int_\Omega \vec{u} \cdot \frac{\partial \vec{s}_m}{\partial t} \, dv \\
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{h} ) \, dv
    - \int_\Omega \vec{u} \cdot \vec{j} \, dv
    = \int_\Omega \vec{u} \cdot \vec{s}_e \, dv\\
    & \int_\Omega \vec{u} \cdot \vec{e} \, dv =
    \int_\Omega \vec{u} \cdot \rho \vec{j} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{b} \, dv =
    \int_\Omega \vec{u} \cdot \mu \vec{h} \, dv

Assuming natural boundary conditions, the surface integral is zero.

The above expressions are discretized in space according to the finite volume method.
The discrete magnetic fields :math:`\mathbf{h}` are defined on mesh edges,
and the discrete current densities :math:`\mathbf{j}` are defined on mesh faces.
This implies :math:`\mathbf{b}` must be defined on mesh edges and :math:`\mathbf{e}` must
be defined on mesh faces. Where :math:`\mathbf{u_e}` and :math:`\mathbf{u_f}` represent
test functions discretized to edges and faces, respectively, we obtain the following
set of discrete inner-products:

.. math::
    &\mathbf{u_e^T C^T M_f \, e }
    + \mathbf{u_e^T M_e} \frac{\partial \mathbf{b}}{\partial t}
    = - \mathbf{u_e^T} \, \frac{\partial \mathbf{s_m}}{\partial t} \\
    &\mathbf{u_f^T C \, h} - \mathbf{u_f^T j} = \mathbf{u_f^T s_e} \\
    &\mathbf{u_f^T M_f e} = \mathbf{u_f^T M_{f\rho} \, j} \\
    &\mathbf{u_e^T M_e b} = \mathbf{u_e^T M_{e \mu} h}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and electric
  source terms, respectively
* :math:`\mathbf{M_e}` is the edge inner-product matrix
* :math:`\mathbf{M_f}` is the face inner-product matrix
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities projected
  to edges
* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities projected
  to faces

Cancelling like-terms and combining the discrete expressions in terms of the magnetic
field, we obtain:

.. math::
    \mathbf{C^T M_{f\rho} C \, h}
    + \mathbf{M_{e\mu}} \frac{\partial \mathbf{h}}{\partial t}
    = \mathbf{C^T M_{f\rho} s_e} - \frac{\partial \mathbf{s_m}}{\partial t}

Finally, we discretize in time according to backward Euler. The discrete magnetic field
on mesh edges at time :math:`t_k > t_0` is obtained by solving the following at
each time-step:

.. math::
    \mathbf{A}_k \mathbf{h}_k = \mathbf{q}_k - \mathbf{B}_k \mathbf{h}_{k-1}

where :math:`\Delta t_k = t_k - t_{k-1}` and

.. math::
    &\mathbf{A}_k = \mathbf{C^T M_{f\rho} C} + \frac{1}{\Delta t_k} \mathbf{M_{e\mu}} \\
    &\mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{M_{e\mu}}\\
    &\mathbf{q}_k = \mathbf{C^T M_{f\rho} s}_{\mathbf{e},k} \;
    - \frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{m},k}
    + \mathbf{s}_{\mathbf{m},k-1} \big ]

Although the following system is never explicitly formed, we can represent
the solution at all time-steps as:

.. math::
    \begin{bmatrix}
    \mathbf{A_1} & & & & \\
    \mathbf{B_2} & \mathbf{A_2} & & & \\
    & & \ddots & & \\
    & & & \mathbf{B_n} & \mathbf{A_n}
    \end{bmatrix}
    \begin{bmatrix}
    \mathbf{h_1} \\ \mathbf{h_2} \\ \vdots \\ \mathbf{h_n}
    \end{bmatrix} =
    \begin{bmatrix}
    \mathbf{q_1} \\ \mathbf{q_2} \\ \vdots \\ \mathbf{q_n}
    \end{bmatrix} -
    \begin{bmatrix}
    \mathbf{B_1 h_0} \\ \mathbf{0} \\ \vdots \\ \mathbf{0}
    \end{bmatrix}

where the magnetic fields at the initial time :math:`\mathbf{h_0}`
are computed analytically or numerically depending on whether the source
carries non-zero current at the initial time.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticField.getAdiag (simpeg/electromagnetics/time_domain/simulation.py, line 1948)]
signature: def getAdiag(self, tInd):

Return diagonal system matrix for the given time-step index.

This method returns the diagonal system matrix for the time-step index provided:

.. math::
    \mathbf{A}_k = \mathbf{C^T M_{f\rho} C} + \frac{1}{\Delta t_k} \mathbf{M_{e\mu}}

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{M_{f \rho}}` is the resistivity inner-product matrix on faces
* :math:`\mathbf{M_{e\mu}}` is the permeability inner-product matrix on edges

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.

Returns
-------
(n_edges, n_edges) sp.sparse.csr_matrix
    The diagonal system matrix.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticField.getAdiagDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 1986)]
signature: def getAdiagDeriv(self, tInd, u, v, adjoint=False):

Return derivative operation for the diagonal system matrix times a vector.

The diagonal system matrix for time-step index *k* is given by:

.. math::
    \mathbf{A}_k = \mathbf{C^T M_{f\rho} C} + \frac{1}{\Delta t_k} \mathbf{M_{e\mu}}

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{M_{f \rho}}` is the resistivity inner-product matrix on faces
* :math:`\mathbf{M_{e\mu}}` is the permeability inner-product matrix on edges

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters, :math:`\mathbf{v}` is a
vector and :math:`\mathbf{h_k}` is the discrete solution for time-step *k*, this
method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A_k \, h_k})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A_k \, h_k})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.
u : (n_edges,) numpy.ndarray
    The solution for the fields for the current model; i.e. :math:`\mathbf{h_k}`.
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

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticField.getAsubdiag (simpeg/electromagnetics/time_domain/simulation.py, line 2043)]
signature: def getAsubdiag(self, tInd):

Return sub-diagonal system matrix for the time-step index provided.

This method returns the sub-diagonal system matrix for the time-step index provided:

.. math::
    \mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{M_{e\mu}}

where :math:`\Delta t_k` is the step-length and :math:`\mathbf{M_{e \mu}}` is the
permeability inner-product matrix on edges.

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.

Returns
-------
(n_edges, n_edges) sp.sparse.csr_matrix
    The sub-diagonal system matrix.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticField.getAsubdiagDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 2073)]
signature: def getAsubdiagDeriv(self, tInd, u, v, adjoint=False):

Return derivative operation for the sub-diagonal system matrix times a vector.

The sub-diagonal system matrix for time-step index *k* is given by:

.. math::
    \mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{M_{e\mu}}

where :math:`\Delta t_k` is the step-length and :math:`\mathbf{M_{e \mu}}` is the
permeability inner-product matrix on edges.

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters, :math:`\mathbf{v}`
is a vector and :math:`\mathbf{h_{k-1}}` is the discrete solution for the previous
time-step, this method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{B_k \, h_{k-1}})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{B_k \, h_{k-1}})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.
u : (n_edges,) numpy.ndarray
    The solution for the fields for the current model for the previous time-step;
    i.e. :math:`\mathbf{h_{k-1}}`.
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

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticField.getRHS (simpeg/electromagnetics/time_domain/simulation.py, line 2120)]
signature: def getRHS(self, tInd):

Return right-hand sides for the given time index.

This method returns the right-hand sides for the time index provided.
The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q}_k = \mathbf{C^T M_{f\rho} s}_{\mathbf{e},k} \;
    - \frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{m},k}
    + \mathbf{s}_{\mathbf{m},k-1} \big ]

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resisitivites
  projected to faces

See the *Notes* section of the doc strings for :class:`Simulation3DMagneticField`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time index; between ``[0, n_steps]``.

Returns
-------
(n_edges, n_sources) numpy.ndarray
    The right-hand sides.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticField.getRHSDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 2159)]
signature: def getRHSDeriv(self, tInd, src, v, adjoint=False):

Return right-hand side derivative times a vector for a given source and time index.

The right-hand side for a given source at time index *k* is constructed according to:

.. math::
    \mathbf{q}_k = \mathbf{C^T M_{f\rho} s}_{\mathbf{e},k} \;
    - \frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{m},k}
    + \mathbf{s}_{\mathbf{m},k-1} \big ]

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resisitivites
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
tInd : int
    The time index; between ``[0, n_steps]``.
src : .time_domain.sources.BaseTDEMSrc
    The TDEM source object.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_edges,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of the right-hand sides times a vector. (n_edges,) for the
    standard operation.
    (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticField.getAdc (simpeg/electromagnetics/time_domain/simulation.py, line 2220)]
signature: def getAdc(self):

Return the system matrix for the DC resistivity problem.

The solution to the DC resistivity problem is necessary at the initial time for
galvanic sources whose currents are non-zero at the initial time.
The discrete solution to the 3D DC resistivity problem is expressed as:

.. math::
    \mathbf{A_{dc}}\,\boldsymbol{\phi_0} = \mathbf{q_{dc}}

where :math:`\mathbf{A_{dc}}` is the DC resistivity system matrix,
:math:`\boldsymbol{\phi_0}` is the discrete solution for the electric potentials
at the initial time, and :math:`\mathbf{q_{dc}}`
is the galvanic source term. This method returns the system matrix
for the cell-centered formulation, i.e.:

.. math::
    \mathbf{D \, M_{f\rho}^{-1} \, G}

where :math:`\mathbf{D}` is the face divergence operator, :math:`\mathbf{G}` is
the cell gradient operator with imposed boundary conditions, and
:math:`\mathbf{M_{f\rho}}` is the inner product
matrix for resistivities projected to faces.

See the *Notes* section of the doc strings for
:class:`.resistivity.Simulation3DCellCentered`
for a full description of the cell centered DC resistivity formulation.

Returns
-------
(n_cells, n_cells) sp.sparse.csr_matrix
    The system matrix for the DC resistivity problem.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DMagneticField.getAdcDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 2258)]
signature: def getAdcDeriv(self, u, v, adjoint=False):

Return derivative operation for the DC resistivity system matrix times a vector.

The discrete solution to the 3D DC resistivity problem is expressed as:

.. math::
    \mathbf{A_{dc}}\boldsymbol{\phi_0} = \mathbf{q_{dc}}

where :math:`\mathbf{A_{dc}}` is the DC resistivity system matrix,
:math:`\boldsymbol{\phi_0}` is the discrete solution for the electric potentials
at the initial time, and :math:`\mathbf{q_{dc}}`
is the galvanic source term. For a vector :math:`\mathbf{v}`, this method assumes
the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A_{dc}}\boldsymbol{\phi_0})}{\partial \mathbf{m}} \,
    \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A_{dc}}\boldsymbol{\phi_0})}{\partial \mathbf{m}}^T \,
    \mathbf{v}

Parameters
----------
u : (n_cells,) numpy.ndarray
    The solution for the fields for the current model; i.e. electric potentials at
    cell centers.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_cells,) for the
    adjoint operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of the DC resistivity system matrix times a vector. (n_cells,)
    for the standard operation. (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DCurrentDensity (simpeg/electromagnetics/time_domain/simulation.py, line 2312)]
signature: class Simulation3DCurrentDensity(BaseTDEMSimulation):

3D TDEM simulation in terms of the current density.

This simulation solves for the current density at each time-step.
In this formulation, the magnetic fields are defined on mesh edges and the
current densities are defined on mesh faces; i.e. it is an HJ formulation.
See the *Notes* section for a comprehensive description of the formulation.

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh.
survey : .time_domain.survey.Survey
    The time-domain EM survey.
dt_threshold : float
    Threshold used when determining the unique time-step lengths.

Notes
-----
Here, we start with the quasi-static approximation for Maxwell's equations by neglecting
electric displacement:

.. math::
    &\nabla \times \vec{e} + \frac{\partial \vec{b}}{\partial t} =
    - \frac{\partial \vec{s}_m}{\partial t} \\
    &\nabla \times \vec{h} - \vec{j} = \vec{s}_e

where :math:`\vec{s}_e` is an electric source term that defines a source current density,
and :math:`\vec{s}_m` magnetic source term that defines a source magnetic flux density.
We define the constitutive relations for the electrical resistivity :math:`\rho`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{e} &= \rho \vec{e} \\
    \vec{b} &= \mu \vec{h}

We then take the inner products of all previous expressions with a vector test function
:math:`\vec{u}`. Through vector calculus identities and the divergence theorem, we obtain:

.. math::
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{e} \; dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{e} \times \hat{n} ) \, da
    + \int_\Omega \vec{u} \cdot \frac{\partial \vec{b}}{\partial t} \, dv
    = - \int_\Omega \vec{u} \cdot \frac{\partial \vec{s}_m}{\partial t} \, dv \\
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{h} ) \, dv
    - \int_\Omega \vec{u} \cdot \vec{j} \, dv
    = \int_\Omega \vec{u} \cdot \vec{s}_e \, dv\\
    & \int_\Omega \vec{u} \cdot \vec{e} \, dv =
    \int_\Omega \vec{u} \cdot \rho \vec{j} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{b} \, dv =
    \int_\Omega \vec{u} \cdot \mu \vec{h} \, dv

Assuming natural boundary conditions, the surface integral is zero.

The above expressions are discretized in space according to the finite volume method.
The discrete magnetic fields :math:`\mathbf{h}` are defined on mesh edges,
and the discrete current densities :math:`\mathbf{j}` are defined on mesh faces.
This implies :math:`\mathbf{b}` must be defined on mesh edges and :math:`\mathbf{e}` must
be defined on mesh faces. Where :math:`\mathbf{u_e}` and :math:`\mathbf{u_f}` represent
test functions discretized to edges and faces, respectively, we obtain the following
set of discrete inner-products:

.. math::
    &\mathbf{u_e^T C^T M_f \, e } + \mathbf{u_e^T M_e}
    \frac{\partial \mathbf{b}}{\partial t}
    = - \mathbf{u_e^T} \, \frac{\partial \mathbf{s_m}}{\partial t} \\
    &\mathbf{u_f^T C \, h} - \mathbf{u_f^T j} = \mathbf{u_f^T s_e} \\
    &\mathbf{u_f^T M_f e} = \mathbf{u_f^T M_{f\rho} \, j} \\
    &\mathbf{u_e^T M_e b} = \mathbf{u_e^T M_{e \mu} h}

where

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_e}` is the edge inner-product matrix
* :math:`\mathbf{M_f}` is the face inner-product matrix
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges
* :math:`\mathbf{M_{f\rho}}` is the inner-product matrix for resistivities
  projected to faces

Cancelling like-terms and combining the discrete expressions in terms of the current
density, we obtain:

.. math::
    \mathbf{C M_{e\mu}^{-1} C^T M_{f\rho} \, j} +
    \frac{\partial \mathbf{j}}{\partial t} =
    - \frac{\partial \mathbf{s_e}}{\partial t}
    - \mathbf{C M_{e\mu}^{-1}} \frac{\partial \mathbf{s_m}}{\partial t}

Finally, we discretize in time according to backward Euler. The discrete current density
on mesh edges at time :math:`t_k > t_0` is obtained by solving the following at
each time-step:

.. math::
    \mathbf{A}_k \mathbf{j}_k = \mathbf{q}_k - \mathbf{B}_k \mathbf{j}_{k-1}

where :math:`\Delta t_k = t_k - t_{k-1}` and

.. math::
    &\mathbf{A}_k = \mathbf{C M_{e\mu}^{-1} C^T M_{f\rho}}
    + \frac{1}{\Delta t_k} \mathbf{I} \\
    &\mathbf{B}_k = - \frac{1}{\Delta t_k} \mathbf{I}\\
    &\mathbf{q}_k = - \frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{e},k}
    + \mathbf{s}_{\mathbf{e},k-1} \big ] \;
    - \; \frac{1}{\Delta t_k} \mathbf{C M_{e\mu}^{-1}}
    \big [ \mathbf{s}_{\mathbf{m},k} + \mathbf{s}_{\mathbf{m},k-1} \big ]

Although the following system is never explicitly formed, we can represent
the solution at all time-steps as:

.. math::
    \begin{bmatrix}
    \mathbf{A_1} & & & & \\
    \mathbf{B_2} & \mathbf{A_2} & & & \\
    & & \ddots & & \\
    & & & \mathbf{B_n} & \mathbf{A_n}
    \end{bmatrix}
    \begin{bmatrix}
    \mathbf{j_1} \\ \mathbf{j_2} \\ \vdots \\ \mathbf{j_n}
    \end{bmatrix} =
    \begin{bmatrix}
    \mathbf{q_1} \\ \mathbf{q_2} \\ \vdots \\ \mathbf{q_n}
    \end{bmatrix} -
    \begin{bmatrix}
    \mathbf{B_1 j_0} \\ \mathbf{0} \\ \vdots \\ \mathbf{0}
    \end{bmatrix}

where the current densities at the initial time :math:`\mathbf{j_0}`
are computed analytically or numerically depending on whether the source
carries non-zero current at the initial time.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DCurrentDensity.getAdiag (simpeg/electromagnetics/time_domain/simulation.py, line 2451)]
signature: def getAdiag(self, tInd):

Return diagonal system matrix for the given time-step index.

This method returns the diagonal system matrix for the time-step index provided:

.. math::
    \mathbf{A}_k = \mathbf{C M_{e\mu}^{-1} C^T M_{f\rho}}
    + \frac{1}{\Delta t_k} \mathbf{I}

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{I}` is the identity matrix
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{M_{e \mu}}` is the permeability inner-product matrix on faces
* :math:`\mathbf{M_{f \rho}}` is the permeability inner-product matrix on edges

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.

Returns
-------
(n_faces, n_faces) sp.sparse.csr_matrix
    The diagonal system matrix.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DCurrentDensity.getAdiagDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 2497)]
signature: def getAdiagDeriv(self, tInd, u, v, adjoint=False):

Return derivative operation for the diagonal system matrix times a vector.

The diagonal system matrix for time-step index *k* is given by:

.. math::
    \mathbf{A}_k = \mathbf{C M_{e\mu}^{-1} C^T M_{f\rho}}
    + \frac{1}{\Delta t_k} \mathbf{I}

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{I}` is the identity matrix
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{M_{e \mu}}` is the permeability inner-product matrix on faces
* :math:`\mathbf{M_{f \rho}}` is the permeability inner-product matrix on edges

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters, :math:`\mathbf{v}` is a
vector and :math:`\mathbf{j_k}` is the discrete solution for time-step *k*, this
method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{A_k \, j_k})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A_k \, j_k})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.
u : (n_faces,) numpy.ndarray
    The solution for the fields for the current model; i.e. :math:`\mathbf{j_k}`.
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

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DCurrentDensity.getAsubdiag (simpeg/electromagnetics/time_domain/simulation.py, line 2563)]
signature: def getAsubdiag(self, tInd):

Return sub-diagonal system matrix for the time-step index provided.

This method returns the sub-diagonal system matrix for the time-step index provided:

.. math::
    \mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{I}

where :math:`\Delta t_k` is the step-length and :math:`\mathbf{I}` is the
identity matrix.

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.

Returns
-------
(n_faces, n_faces) sp.sparse.csr_matrix
    The sub-diagonal system matrix.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DCurrentDensity.getAsubdiagDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 2596)]
signature: def getAsubdiagDeriv(self, tInd, u, v, adjoint=False):

Return derivative operation for the sub-diagonal system matrix times a vector.

The sub-diagonal system matrix for time-step index *k* is given by:

.. math::
    \mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{I}

where :math:`\Delta t_k` is the step-length and :math:`\mathbf{I}` is the
identity matrix.

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters, :math:`\mathbf{v}` is a
vector and :math:`\mathbf{j_{k-1}}` is the discrete solution for the previous
time-step, this method assumes the discrete solution is fixed and returns

.. math::
    \frac{\partial (\mathbf{B_k \, j_{k-1}})}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{B_k \, j_{k-1}})}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
tInd : int
    The time-step index; between ``[0, n_steps-1]``.
u : (n_faces,) numpy.ndarray
    The solution for the fields for the current model for the previous time-step;
    i.e. :math:`\mathbf{j_{k-1}}`.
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

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DCurrentDensity.getRHS (simpeg/electromagnetics/time_domain/simulation.py, line 2643)]
signature: def getRHS(self, tInd):

Right-hand sides for the given time index.

This method returns the right-hand sides for the time index provided.
The right-hand side for each source is constructed according to:

.. math::
    \mathbf{q}_k = - \frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{e},k}
    + \mathbf{s}_{\mathbf{e},k-1} \big ] \;
    - \; \frac{1}{\Delta t_k} \mathbf{C M_{e\mu}^{-1}}
    \big [ \mathbf{s}_{\mathbf{m},k} + \mathbf{s}_{\mathbf{m},k-1} \big ]

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Parameters
----------
tInd : int
    The time index; between ``[0, n_steps]``.

Returns
-------
(n_faces, n_sources) numpy.ndarray
    The right-hand sides.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DCurrentDensity.getRHSDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 2691)]
signature: def getRHSDeriv(self, tInd, src, v, adjoint=False):

Return derivative of right-hand side times a vector for a source and time index.

The right-hand side for a given source at time index *k* is constructed according to:

.. math::
    \mathbf{q}_k = - \frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{e},k}
    + \mathbf{s}_{\mathbf{e},k-1} \big ] \;
    - \; \frac{1}{\Delta t_k} \mathbf{C M_{e\mu}^{-1}}
    \big [ \mathbf{s}_{\mathbf{m},k} + \mathbf{s}_{\mathbf{m},k-1} \big ]

where

* :math:`\Delta t_k` is the step length
* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic
  and electric source terms, respectively
* :math:`\mathbf{M_{e\mu}}` is the inner-product matrix for permeabilities
  projected to edges

See the *Notes* section of the doc strings for :class:`Simulation3DCurrentDensity`
for a full description of the formulation.

Where :math:`\mathbf{m}` are the set of model parameters and :math:`\mathbf{v}`
is a vector,
this method returns

.. math::
    \frac{\partial \mathbf{q_k}}{\partial \mathbf{m}} \, \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial \mathbf{q_k}}{\partial \mathbf{m}}^T \, \mathbf{v}

Parameters
----------
tInd : int
    The time index; between ``[0, n_steps]``.
src : .time_domain.sources.BaseTDEMSrc
    The TDEM source object.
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

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DCurrentDensity.getAdc (simpeg/electromagnetics/time_domain/simulation.py, line 2747)]
signature: def getAdc(self):

Return the system matrix for the DC resistivity problem.

The solution to the DC resistivity problem is necessary at the initial time for
galvanic sources whose currents are non-zero at the initial time.
The discrete solution to the 3D DC resistivity problem is expressed as:

.. math::
    \mathbf{A_{dc}}\,\boldsymbol{\phi_0} = \mathbf{q_{dc}}

where :math:`\mathbf{A_{dc}}` is the DC resistivity system matrix,
:math:`\boldsymbol{\phi_0}` is the discrete solution for the electric potentials at
the initial time, and :math:`\mathbf{q_{dc}}`
is the galvanic source term. This method returns the system matrix
for the cell-centered formulation, i.e.:

.. math::
    \mathbf{D \, M_{f\rho}^{-1} \, G}

where :math:`\mathbf{D}` is the face divergence operator, :math:`\mathbf{G}` is the
cell gradient operator with imposed boundary conditions, and :math:`\mathbf{M_{f\rho}}`
is the inner product matrix for resistivities projected to faces.

The current density at the initial time :math:`\mathbf{j_0}` are obtained by applying:

.. math::
    \mathbf{j_0} = \mathbf{M_{f\rho}^{-1} \, G} \, \boldsymbol{\phi_0}

See the *Notes* section of the doc strings for
:class:`.resistivity.Simulation3DCellCentered`
for a full description of the cell centered DC resistivity formulation.

Returns
-------
(n_cells, n_cells) sp.sparse.csr_matrix
    The system matrix for the DC resistivity problem.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DCurrentDensity.getAdcDeriv (simpeg/electromagnetics/time_domain/simulation.py, line 2789)]
signature: def getAdcDeriv(self, u, v, adjoint=False):

Return derivative operation for DC resistivity system matrix times a vector.

The discrete solution to the 3D DC resistivity problem is expressed as:

.. math::
    \mathbf{A_{dc}}\boldsymbol{\phi_0} = \mathbf{q_{dc}}

where :math:`\mathbf{A_{dc}}` is the DC resistivity system matrix,
:math:`\boldsymbol{\phi_0}` is the discrete solution for the electric potentials at
the initial time, and :math:`\mathbf{q_{dc}}` is the galvanic source term. For a
vector :math:`\mathbf{v}`, this method assumes the discrete solution is fixed
and returns

.. math::
    \frac{\partial (\mathbf{A_{dc}}\boldsymbol{\phi_0})}{\partial \mathbf{m}} \,
    \mathbf{v}

Or the adjoint operation

.. math::
    \frac{\partial (\mathbf{A_{dc}}\boldsymbol{\phi_0})}{\partial \mathbf{m}}^T \,
    \mathbf{v}

Parameters
----------
u : (n_cells,) numpy.ndarray
    The solution for the fields for the current model; i.e. electric potentials at
    cell centers.
v : numpy.ndarray
    The vector. (n_param,) for the standard operation. (n_cells,) for the adjoint
    operation.
adjoint : bool
    Whether to perform the adjoint operation.

Returns
-------
numpy.ndarray
    Derivative of the DC resistivity system matrix times a vector. (n_cells,)
    for the standard operation. (n_param,) for the adjoint operation.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DHierarchicalElectricField (simpeg/electromagnetics/time_domain/simulation.py, line 2843)]
signature: class Simulation3DHierarchicalElectricField(BaseHierarchicalElectricalSimulation, Simulation3DElectricField):

3D hierarchical TDEM simulation in terms of the electric field.

This simulation solves for the electric field at each time-step.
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
Here, we start with the quasi-static approximation for Maxwell's equations by neglecting
electric displacement:

.. math::
    &\nabla \times \vec{e} + \frac{\partial \vec{b}}{\partial t} =
    - \frac{\partial \vec{s}_m}{\partial t} \\
    &\nabla \times \vec{h} - \vec{j} = \vec{s}_e

where :math:`\vec{s}_e` is an electric source term that defines a source current density,
and :math:`\vec{s}_m` magnetic source term that defines a source magnetic flux density.
We define the constitutive relations for the electrical conductivity :math:`\sigma`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{j} &= \sigma \vec{e} \\
    \vec{h} &= \mu^{-1} \vec{b}

We then take the inner products of all previous expressions with a vector test function
:math:`\vec{u}`. Through vector calculus identities and the divergence theorem, we obtain:

.. math::
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{e}) \, dv
    + \int_\Omega \vec{u} \cdot \frac{\partial \vec{b}}{\partial t} \, dv
    = - \int_\Omega \vec{u} \cdot \frac{\partial \vec{s}_m}{\partial t} \, dv \\
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{h} \, dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{h} \times \hat{n}) \, da
    - \int_\Omega \vec{u} \cdot \vec{j} \, dv =
    \int_\Omega \vec{u} \cdot \vec{s}_e \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{j} \, dv =
    \int_\Omega \vec{u} \cdot \sigma \vec{e} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{h} \, dv =
    \int_\Omega \vec{u} \cdot \mu^{-1} \vec{b} \, dv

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
    &\mathbf{u_f^T C e} + \mathbf{u_f^T } \, \frac{\partial \mathbf{b}}{\partial t}
    = - \mathbf{u_f^T } \, \frac{\partial \mathbf{s_m}}{\partial t} \\
    &\mathbf{u_e^T C^T M_f h} - \mathbf{u_e^T M_e j} = \mathbf{u_e^T s_e} \\
    &\mathbf{u_e^T M_e j} = \mathbf{u_e^T M_{e\Sigma} e} \\
    &\mathbf{u_f^T M_f h} = \mathbf{u_f^T M_{f \frac{1}{\mu}} b}

where:

.. math::
    \mathbf{M_{e\Sigma}} = \mathbf{M_{e\sigma} + M_{e\tau} + M_{e\kappa}}

and

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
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

By cancelling like-terms and combining the discrete expressions in terms of the electric
field, we obtain:

.. math::
    \mathbf{C^T M_{f\frac{1}{\mu}} C e} +
    \mathbf{M_{e\Sigma}}\frac{\partial \mathbf{e}}{\partial t}
    = \mathbf{C^T M_{f\frac{1}{\mu}}} \frac{\partial \mathbf{s_m}}{\partial t}
    - \frac{\partial \mathbf{s_e}}{\partial t}

Finally, we discretize in time according to backward Euler. The discrete electric fields
on mesh edges at time :math:`t_k > t_0` is obtained by solving the following at each
time-step:

.. math::
    \mathbf{A}_k \mathbf{b}_k = \mathbf{q}_k - \mathbf{B}_k \mathbf{b}_{k-1}

where :math:`\Delta t_k = t_k - t_{k-1}` and

.. math::
    &\mathbf{A}_k = \mathbf{C^T M_{f\frac{1}{\mu}} C} + \frac{1}{\Delta t_k}
    \mathbf{M_{e\Sigma}} \\
    &\mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{M_{e\Sigma}} \\
    &\mathbf{q}_k = \frac{1}{\Delta t_k} \mathbf{C^T M_{f\frac{1}{\mu}}}
    \big [ \mathbf{s}_{\mathbf{m}, k} - \mathbf{s}_{\mathbf{m}, k-1} \big ]
    -\frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{e}, k}
    - \mathbf{s}_{\mathbf{e}, k-1}\big ]

Although the following system is never explicitly formed, we can represent
the solution at all time-steps as:

.. math::
    \begin{bmatrix}
    \mathbf{A_1} & & & & \\
    \mathbf{B_2} & \mathbf{A_2} & & & \\
    & & \ddots & & \\
    & & & \mathbf{B_n} & \mathbf{A_n}
    \end{bmatrix}
    \begin{bmatrix}
    \mathbf{e_1} \\ \mathbf{e_2} \\ \vdots \\ \mathbf{e_n}
    \end{bmatrix} =
    \begin{bmatrix}
    \mathbf{q_1} \\ \mathbf{q_2} \\ \vdots \\ \mathbf{q_n}
    \end{bmatrix} -
    \begin{bmatrix}
    \mathbf{B_1 e_0} \\ \mathbf{0} \\ \vdots \\ \mathbf{0}
    \end{bmatrix}

where the electric fields at the initial time :math:`\mathbf{e_0}`
are computed analytically or numerically depending on whether the
source is galvanic and carries non-zero current at the initial time.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DHierarchicalElectricField._delete_on_model_update (simpeg/electromagnetics/time_domain/simulation.py, line 3004)]
signature: def _delete_on_model_update(self):

List of model-dependent attributes to clean upon model update.

Some of the TDEM simulation's attributes are model-dependent. This property specifies
the model-dependent attributes that must be cleared when the model is updated.

Returns
-------
list of str
    List of the model-dependent attributes to clean upon model update.

[docstring: simpeg.electromagnetics.time_domain.simulation.Simulation3DHierarchicalMagneticFluxDensity (simpeg/electromagnetics/time_domain/simulation.py, line 3026)]
signature: class Simulation3DHierarchicalMagneticFluxDensity(BaseHierarchicalElectricalSimulation, Simulation3DMagneticFluxDensity):

3D hierarchical TDEM simulation in terms of the magnetic flux density.

This simulation solves for the magnetic flux density at each time-step.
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
Here, we start with the quasi-static approximation for Maxwell's equations by neglecting
electric displacement:

.. math::
    &\nabla \times \vec{e} + \frac{\partial \vec{b}}{\partial t} =
    - \frac{\partial \vec{s}_m}{\partial t} \\
    &\nabla \times \vec{h} - \vec{j} = \vec{s}_e

where :math:`\vec{s}_e` is an electric source term that defines a source current density,
and :math:`\vec{s}_m` magnetic source term that defines a source magnetic flux density.
We define the constitutive relations for the electrical conductivity :math:`\sigma`
and magnetic permeability :math:`\mu` as:

.. math::
    \vec{j} &= \sigma \vec{e} \\
    \vec{h} &= \mu^{-1} \vec{b}

We then take the inner products of all previous expressions with a vector test function
:math:`\vec{u}`. Through vector calculus identities and the divergence theorem, we obtain:

.. math::
    & \int_\Omega \vec{u} \cdot (\nabla \times \vec{e}) \, dv
    + \int_\Omega \vec{u} \cdot \frac{\partial \vec{b}}{\partial t} \, dv
    = - \int_\Omega \vec{u} \cdot \frac{\partial \vec{s}_m}{\partial t} \, dv \\
    & \int_\Omega (\nabla \times \vec{u}) \cdot \vec{h} \, dv
    - \oint_{\partial \Omega} \vec{u} \cdot (\vec{h} \times \hat{n}) \, da
    - \int_\Omega \vec{u} \cdot \vec{j} \, dv =
    \int_\Omega \vec{u} \cdot \vec{s}_e \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{j} \, dv =
    \int_\Omega \vec{u} \cdot \sigma \vec{e} \, dv \\
    & \int_\Omega \vec{u} \cdot \vec{h} \, dv =
    \int_\Omega \vec{u} \cdot \mu^{-1} \vec{b} \, dv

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
    &\mathbf{u_f^T C e} + \mathbf{u_f^T } \, \frac{\partial \mathbf{b}}{\partial t}
    = - \mathbf{u_f^T } \, \frac{\partial \mathbf{s_m}}{\partial t} \\
    &\mathbf{u_e^T C^T M_f h} - \mathbf{u_e^T M_e j} = \mathbf{u_e^T s_e} \\
    &\mathbf{u_e^T M_e j} = \mathbf{u_e^T M_{e\Sigma} e} \\
    &\mathbf{u_f^T M_f h} = \mathbf{u_f^T M_{f \frac{1}{\mu}} b}

where:

.. math::
    \mathbf{M_{e\Sigma}} = \mathbf{M_{e\sigma} + M_{e\tau} + M_{e\kappa}}

and

* :math:`\mathbf{C}` is the discrete curl operator
* :math:`\mathbf{s_m}` and :math:`\mathbf{s_e}` are the integrated magnetic and
  electric source terms, respectively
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

By cancelling like-terms and combining the discrete expressions in terms of the
magnetic flux density, we obtain:

.. math::
    \mathbf{C M_{e\sigma}^{-1} C^T M_{f\frac{1}{\mu}} b}
    + \frac{\partial \mathbf{b}}{\partial t}
    = \mathbf{C M_{e\Sigma}^{-1}} \mathbf{s_e}
    - \frac{\partial \mathbf{s_m}}{\partial t}

Finally, we discretize in time according to backward Euler. The discrete magnetic
flux density on mesh faces at time :math:`t_k > t_0` is obtained by solving the
following at each time-step:

.. math::
    \mathbf{A}_k \mathbf{b}_k = \mathbf{q_k} - \mathbf{B}_k \mathbf{b}_{k-1}

where :math:`\Delta t_k = t_k - t_{k-1}` and

.. math::
    &\mathbf{A}_k = \mathbf{C M_{e\Sigma}^{-1} C^T M_{f\frac{1}{\mu}}}
    + \frac{1}{\Delta t_k} \mathbf{I} \\
    &\mathbf{B}_k = -\frac{1}{\Delta t_k} \mathbf{I}\\
    &\mathbf{q}_k = \mathbf{C M_{e\Sigma}^{-1}} \mathbf{s}_{\mathbf{e}, k} \;
    - \; \frac{1}{\Delta t_k} \big [ \mathbf{s}_{\mathbf{m}, k}
    - \mathbf{s}_{\mathbf{m}, k-1} \big ]

Although the following system is never explicitly formed, we can represent
the solution at all time-steps as:

.. math::
    \begin{bmatrix}
    \mathbf{A_1} & & & & \\
    \mathbf{B_2} & \mathbf{A_2} & & & \\
    & & \ddots & & \\
    & & & \mathbf{B_n} & \mathbf{A_n}
    \end{bmatrix}
    \begin{bmatrix}
    \mathbf{b_1} \\ \mathbf{b_2} \\ \vdots \\ \mathbf{b_n}
    \end{bmatrix} =
    \begin{bmatrix}
    \mathbf{q_1} \\ \mathbf{q_2} \\ \vdots \\ \mathbf{q_n}
    \end{bmatrix} -
    \begin{bmatrix}
    \mathbf{B_1 b_0} \\ \mathbf{0} \\ \vdots \\ \mathbf{0}
    \end{bmatrix}

where the magnetic flux densities at the initial time :math:`\mathbf{b_0}`
are computed analytically or numerically depending on whether the source
carries non-zero current at the initial time.
