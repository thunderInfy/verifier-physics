# Docstrings from simpeg/electromagnetics/base.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.base.BaseEMSimulation (simpeg/electromagnetics/base.py, line 15)]
signature: class BaseEMSimulation(BaseElectricalPDESimulation, BaseMagneticPDESimulation):

Base electromagnetic simulation class

[docstring: simpeg.electromagnetics.base.BaseEMSimulation.storeInnerProduct (simpeg/electromagnetics/base.py, line 23)]
signature: def storeInnerProduct(self):

Whether to store inner product matrices

Returns
-------
bool

[docstring: simpeg.electromagnetics.base.BaseEMSrc (simpeg/electromagnetics/base.py, line 53)]
signature: class BaseEMSrc(BaseSrc):

Base class for a electromagnetic sources

Parameters
----------
location : (n_dim) numpy.ndarray
    Location of the source
receiver_list : list of simpeg.survey.BaseRx objects
    Sets the receivers associated with the source
uid : uuid.UUID
    A universally unique identifier
integrate : bool
    If ``True``, we integrate the source term

[docstring: simpeg.electromagnetics.base.BaseEMSrc.integrate (simpeg/electromagnetics/base.py, line 75)]
signature: def integrate(self):

Integrated source term

Returns
-------
bool
    If ``True``, the source term is integrated

[docstring: simpeg.electromagnetics.base.BaseEMSrc.eval (simpeg/electromagnetics/base.py, line 91)]
signature: def eval(self, simulation):

Return magnetic and electric source terms

Parameters
----------
simulation : simpeg.electromagnetics.base.BaseEMSimulation
    An instance of an electromagnetic simulation

Returns
-------
tuple
    A tuple (s_m, s_e), where s_m is the discretized magnetic source term
    and s_e is the discretized electric course term.

[docstring: simpeg.electromagnetics.base.BaseEMSrc.evalDeriv (simpeg/electromagnetics/base.py, line 109)]
signature: def evalDeriv(self, simulation, v=None, adjoint=False):

Return derivative of the magnetic and electric source terms with respect to the model.

Parameters
----------
simulation : simpeg.electromagnetics.base.BaseEMSimulation
    An instance of an electromagnetic simulation
v : np.ndarray
    A vector
adjoint : bool
    If ``True``, return the adjoint operation

Returns
-------
tuple
    A tuple (s_mDeriv, s_eDerive). If `v` is not ``None``, the method returns
    the derivatives of the magnetic and electric sources times the vector `v`.
    If `v` is ``None``, the method returns the functions for multiplying the
    derivatives with a vector.

[docstring: simpeg.electromagnetics.base.BaseEMSrc.s_m (simpeg/electromagnetics/base.py, line 140)]
signature: def s_m(self, simulation):

Magnetic source term

Parameters
----------
simulation : BaseEMSimulation
    An EM Simulation object

Returns
-------
numpy.ndarray
    Magnetic source term defined on the mesh. Defined on faces for EB formulations,
    and defined on edges for HJ formulations.

[docstring: simpeg.electromagnetics.base.BaseEMSrc.s_e (simpeg/electromagnetics/base.py, line 156)]
signature: def s_e(self, simulation):

Electric source term

Parameters
----------
simulation : BaseEMSimulation
    An EM Simulation object

Returns
-------
numpy.ndarray
    Electric source term defined on the mesh. Defined on edges for EB formulations,
    and defined on faces for HJ formulations.

[docstring: simpeg.electromagnetics.base.BaseEMSrc.s_mDeriv (simpeg/electromagnetics/base.py, line 172)]
signature: def s_mDeriv(self, simulation, v, adjoint=False):

Derivative of magnetic source term with respect to the inversion model

Parameters
----------
simulation : BaseEMSimulation
    An EM Simulation object
v : numpy.ndarray
    A vector to take the dot product with
adjoint : bool, default==Fasel
    If ``True``, return the adjoint operation

Returns
-------
numpy.ndarray
    Product of the derivative of the magnetic source term and a vector

[docstring: simpeg.electromagnetics.base.BaseEMSrc.s_eDeriv (simpeg/electromagnetics/base.py, line 193)]
signature: def s_eDeriv(self, simulation, v, adjoint=False):

Derivative of electric source term with respect to the inversion model

Parameters
----------
simulation : BaseEMSimulation
    An EM Simulation object
v : numpy.ndarray
    A vector to take the dot product with
adjoint : bool, default==Fasel
    If ``True``, return the adjoint operation

Returns
-------
numpy.ndarray
    Product of the derivative of the electric source term and a vector
