# Docstrings from simpeg/electromagnetics/time_domain/simulation_1d.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.time_domain.simulation_1d.Simulation1DLayered (simpeg/electromagnetics/time_domain/simulation_1d.py, line 31)]
signature: class Simulation1DLayered(BaseEM1DSimulation):

Simulation class for simulating the TEM response over a 1D layered Earth
for a single sounding.

[docstring: simpeg.electromagnetics.time_domain.simulation_1d.Simulation1DLayered.survey (simpeg/electromagnetics/time_domain/simulation_1d.py, line 43)]
signature: def survey(self):

The survey for the simulation
Returns
-------
simpeg.electromagnetics.time_domain.survey.Survey

[docstring: simpeg.electromagnetics.time_domain.simulation_1d.Simulation1DLayered.dpred (simpeg/electromagnetics/time_domain/simulation_1d.py, line 214)]
signature: def dpred(self, m, f=None):

Return predicted data.
Predicted data, (`_pred`) are computed when
self.fields is called.

[docstring: simpeg.electromagnetics.time_domain.simulation_1d.Simulation1DLayered.fields (simpeg/electromagnetics/time_domain/simulation_1d.py, line 225)]
signature: def fields(self, m):

This method evaluates the Hankel transform for each source and
receiver and outputs it as a list. Used for computing response
or sensitivities.

[docstring: simpeg.electromagnetics.time_domain.simulation_1d.Simulation1DLayered._getJ (simpeg/electromagnetics/time_domain/simulation_1d.py, line 252)]
signature: def _getJ(self, m, f=None):

Build Jacobian matrix by blocks.

This method builds the Jacobian matrix by blocks, each block for a particular
invertible property (receiver height, conductivity, permeability, layer
thickness). Each block of the Jacobian matrix is stored within a dictionary.

Parameters
----------
m : (n_param,) numpy.ndarray
    The model parameters.
f : Ignored
    Not used, present here for API consistency by convention.

Returns
-------
dict
    Dictionary containing the blocks of the Jacobian matrix for the invertible
    properties. The keys of the dictionary can be `"dh"`, `"ds"`, `"dmu"`, and
    `"dthick"`.

[docstring: simpeg.electromagnetics.time_domain.simulation_1d.Simulation1DLayered.getJ (simpeg/electromagnetics/time_domain/simulation_1d.py, line 369)]
signature: def getJ(self, m, f=None):

Get the Jacobian matrix.

This method generates and stores the full Jacobian matrix for the
model provided. I.e.:

.. math::
    \mathbf{J} = \dfrac{\partial f(\mu(\mathbf{m}))}{\partial \mathbf{m}}

where :math:`f()` is the forward modelling function, :math:`\mu()` is the
mapping, and :math:`\mathbf{m}` is the model vector.

Parameters
----------
m : (n_param,) numpy.ndarray
    The model parameters.
f : Ignored
    Not used, present here for API consistency by convention.

Returns
-------
(n_data, n_param) numpy.ndarray
    The full Jacobian matrix.
