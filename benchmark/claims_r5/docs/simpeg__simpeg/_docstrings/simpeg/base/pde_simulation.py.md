# Docstrings from simpeg/base/pde_simulation.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.base.pde_simulation (simpeg/base/pde_simulation.py, line 1)]
signature: module simpeg.base.pde_simulation

Base classes for PDE simulations.

[docstring: simpeg.base.pde_simulation._inner_mat_mul_op (simpeg/base/pde_simulation.py, line 17)]
signature: def _inner_mat_mul_op(M, u, v=None, adjoint=False):

Get inner product matrix multiplication.

[docstring: simpeg.base.pde_simulation.with_property_mass_matrices (simpeg/base/pde_simulation.py, line 89)]
signature: def with_property_mass_matrices(property_name):

Generate decorator that automatically populates the mass matrices.

Given the property "prop", this will add properties and functions to the class
representing all of the possible mass matrix operations on the mesh.

For a given property, "prop", they will be named:

* MccProp
* MccPropDeriv
* MccPropI
* MccPropIDeriv

and so on for each "Mcc", "Mn", "Mf", and "Me".

[docstring: simpeg.base.pde_simulation.with_surface_property_mass_matrices (simpeg/base/pde_simulation.py, line 383)]
signature: def with_surface_property_mass_matrices(property_name):

Generate decorator that automatically populates the face property mass matrices.

Given the property "prop", this will add properties and functions to the class
representing all of the possible mass matrix operations on the mesh.

For a given property, "prop", they will be named:

* _Me_prop
* _Me_prop_deriv
* _MeI_prop
* _MeI_prop_deriv
* _Mf_prop
* _Mf_prop_deriv
* _MfI_prop
* _MfI_prop_deriv

Parameters
----------
property_name : str
    The name of property that users will use when interacting with the class.
    E.g. 'face_conductance'.

[docstring: simpeg.base.pde_simulation.with_line_property_mass_matrices (simpeg/base/pde_simulation.py, line 544)]
signature: def with_line_property_mass_matrices(property_name):

Generate decorator that automatically populates the line property mass matrices.

Given the property "prop", this will add properties and functions to the class
representing all of the possible mass matrix operations on the mesh.

For a given property, "prop", they will be named:

* _Me_prop
* _Me_prop_deriv
* _MeI_prop
* _MeI_prop_deriv

Parameters
----------
property_name : str
    The name of property that users will use when interacting with the class.
    E.g. 'edge_area_conductivity'.

[docstring: simpeg.base.pde_simulation.BasePDESimulation (simpeg/base/pde_simulation.py, line 640)]
signature: class BasePDESimulation(BaseSimulation):

Base simulation for PDE solutions.

Parameters
----------
mesh : discretize.base.BaseMesh
    Mesh on which the forward problem is discretized.
solver : type[pymatsolver.base.Base], optional
    Numerical solver used to solve the forward problem. If ``None``,
    an appropriate solver specific to the simulation class is set by default.
solver_opts : dict, optional
    Solver-specific parameters. If ``None``, default parameters are used for
    the solver set by ``solver``. Otherwise, the ``dict`` must contain appropriate
    pairs of keyword arguments and parameter values for the solver. Please visit
    `pymatsolver <https://pymatsolver.readthedocs.io/en/latest/>`__ to learn more
    about solvers and their parameters.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.mesh (simpeg/base/pde_simulation.py, line 680)]
signature: def mesh(self):

Mesh for the simulation.

For more on meshes, visit :py:class:`discretize.base.BaseMesh`.

Returns
-------
discretize.base.BaseMesh
    Mesh on which the forward problem is discretized.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.solver (simpeg/base/pde_simulation.py, line 697)]
signature: def solver(self):

Numerical solver used in the forward simulation.

Many forward simulations in SimPEG require solutions to discrete linear
systems of the form:

.. math::
    \mathbf{A}(\mathbf{m}) \, \mathbf{u} = \mathbf{q}

where :math:`\mathbf{A}` is an invertible matrix that depends on the
model :math:`\mathbf{m}`. The numerical solver can be set using the
``solver`` property. In SimPEG, the
`pymatsolver <https://pymatsolver.readthedocs.io/en/latest/>`__ package
is used to create solver objects. Parameters specific to each solver
can be set manually using the ``solver_opts`` property.

Returns
-------
type[pymatsolver.solvers.Base]
    Numerical solver used to solve the forward problem.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.solver_opts (simpeg/base/pde_simulation.py, line 741)]
signature: def solver_opts(self):

Set solver-specific parameters.

The parameters specific to the solver set with the ``solver`` property are set
upon instantiation. The ``solver_opts`` property is used to set solver-specific
properties. This is done by providing a ``dict`` that contains appropriate pairs
of keyword arguments and parameter values. Please visit
`pymatsolver <https://pymatsolver.readthedocs.io/en/latest/>`__
to learn more about solvers and their parameters.

Returns
-------
dict
    keyword arguments and parameters passed to the solver.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.Vol (simpeg/base/pde_simulation.py, line 763)]
signature: def Vol(self):

Get volumes.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.Mcc (simpeg/base/pde_simulation.py, line 768)]
signature: def Mcc(self):

Get cell inner product matrix.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.Mn (simpeg/base/pde_simulation.py, line 775)]
signature: def Mn(self):

Get node inner product matrix.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.Mf (simpeg/base/pde_simulation.py, line 783)]
signature: def Mf(self):

Get face inner product matrix.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.Me (simpeg/base/pde_simulation.py, line 790)]
signature: def Me(self):

Get edge inner product matrix.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.MccI (simpeg/base/pde_simulation.py, line 797)]
signature: def MccI(self):

Get inverse of cell inner product matrix.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.MnI (simpeg/base/pde_simulation.py, line 804)]
signature: def MnI(self):

Get inverse of node inner product matrix.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.MfI (simpeg/base/pde_simulation.py, line 812)]
signature: def MfI(self):

Get inverse of face inner product matrix.

[docstring: simpeg.base.pde_simulation.BasePDESimulation.MeI (simpeg/base/pde_simulation.py, line 819)]
signature: def MeI(self):

Get inverse of edge inner product matrix.

[docstring: simpeg.base.pde_simulation.BaseElectricalPDESimulation (simpeg/base/pde_simulation.py, line 828)]
signature: class BaseElectricalPDESimulation(BasePDESimulation):

Base class for PDE simulations with electrical properties.

[docstring: simpeg.base.pde_simulation.BaseElectricalPDESimulation.__setattr__ (simpeg/base/pde_simulation.py, line 853)]
signature: def __setattr__(self, name, value):

Set items to delete on updating cell centered electric properties.

[docstring: simpeg.base.pde_simulation.BaseMagneticPDESimulation (simpeg/base/pde_simulation.py, line 864)]
signature: class BaseMagneticPDESimulation(BasePDESimulation):

Base class for PDE simulations with magnetic properties.

[docstring: simpeg.base.pde_simulation.BaseMagneticPDESimulation.__setattr__ (simpeg/base/pde_simulation.py, line 880)]
signature: def __setattr__(self, name, value):

Set items to delete on updating magnetic permeabilities.

[docstring: simpeg.base.pde_simulation.BaseMagneticPDESimulation._delete_on_model_update (simpeg/base/pde_simulation.py, line 889)]
signature: def _delete_on_model_update(self):

Set items to delete on updating magnetic permeabilities.

[docstring: simpeg.base.pde_simulation.BaseElectricalEdgePropertyPDESimulation (simpeg/base/pde_simulation.py, line 898)]
signature: class BaseElectricalEdgePropertyPDESimulation(BaseElectricalPDESimulation):

Base class for simulations with edge electrical properties.

An electrical simulation can inherit this class and it will replace MeSigma
operations with the heirarchical operators.

[docstring: simpeg.base.pde_simulation.BaseElectricalEdgePropertyPDESimulation._delete_on_model_update (simpeg/base/pde_simulation.py, line 933)]
signature: def _delete_on_model_update(self):

Set items to delete on updating edge electric properties.

[docstring: simpeg.base.pde_simulation.BaseElectricalFacePropertyPDESimulation (simpeg/base/pde_simulation.py, line 942)]
signature: class BaseElectricalFacePropertyPDESimulation(BaseElectricalPDESimulation):

Base class for simulations with face electrical properties.

An electrical simulation can inherit this class and it will replace MeSigma
operations with the heirarchical operators.

[docstring: simpeg.base.pde_simulation.BaseElectricalFacePropertyPDESimulation.__setattr__ (simpeg/base/pde_simulation.py, line 967)]
signature: def __setattr__(self, name, value):

Set items to delete on updating face electric properties.

[docstring: simpeg.base.pde_simulation.BaseElectricalFacePropertyPDESimulation._delete_on_model_update (simpeg/base/pde_simulation.py, line 976)]
signature: def _delete_on_model_update(self):

Set items to delete on updating face electric properties.

[docstring: simpeg.base.pde_simulation.BaseHierarchicalElectricalSimulation (simpeg/base/pde_simulation.py, line 984)]
signature: class BaseHierarchicalElectricalSimulation(BaseElectricalEdgePropertyPDESimulation, BaseElectricalFacePropertyPDESimulation):

Base class for all hierarchical EM simulations.

An electrical simulation can inherit this class and it will replace MeSigma
operations with the heirarchical operators.

[docstring: simpeg.base.pde_simulation.BaseHierarchicalElectricalSimulation.MeSigma (simpeg/base/pde_simulation.py, line 996)]
signature: def MeSigma(self):

Get conductivity inner-product matrix.

[docstring: simpeg.base.pde_simulation.BaseHierarchicalElectricalSimulation.MeSigmaI (simpeg/base/pde_simulation.py, line 1008)]
signature: def MeSigmaI(self):

Get inverse of conductivity inner-product matrix.

[docstring: simpeg.base.pde_simulation.BaseHierarchicalElectricalSimulation.MeSigmaDeriv (simpeg/base/pde_simulation.py, line 1024)]
signature: def MeSigmaDeriv(self, u, v=None, adjoint=False):

Compute derivative operation for conductivity inner-product matrix.

[docstring: simpeg.base.pde_simulation.BaseHierarchicalElectricalSimulation.MeSigmaIDeriv (simpeg/base/pde_simulation.py, line 1033)]
signature: def MeSigmaIDeriv(self, u, v=None, adjoint=False):

Compute derivative operation for inversion of conductivity inner-product matrix.

[docstring: simpeg.base.pde_simulation.BaseHierarchicalElectricalSimulation.__setattr__ (simpeg/base/pde_simulation.py, line 1051)]
signature: def __setattr__(self, name, value):

Set items to delete on updating hierarchical electric properties.
