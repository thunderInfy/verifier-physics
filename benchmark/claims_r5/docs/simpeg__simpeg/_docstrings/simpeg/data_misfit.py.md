# Docstrings from simpeg/data_misfit.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.data_misfit.BaseDataMisfit (simpeg/data_misfit.py, line 10)]
signature: class BaseDataMisfit(L2ObjectiveFunction):

Base data misfit class.

Inherit this class to build your own data misfit function. The ``BaseDataMisfit``
class inherits the :py:class:`simpeg.objective_function.L2ObjectiveFunction`.
And as a result, it is limited to building data misfit functions of the form:

.. important::
    This class is not meant to be instantiated. You should inherit from it to
    create your own data misfit class.

.. math::
    \phi_d (\mathbf{m}) = \| \mathbf{W} f(\mathbf{m}) \|_2^2

where :math:`\mathbf{m}` is the model vector, :math:`\mathbf{W}` is a linear weighting
matrix, and :math:`f` is a mapping function that acts on the model.

Parameters
----------
data : simpeg.data.Data
    A SimPEG data object.
simulation : simpeg.simulation.BaseSimulation
    A SimPEG simulation object.
debug : bool
    Print debugging information.
counter : None or simpeg.utils.Counter
    Assign a SimPEG ``Counter`` object to store iterations and run-times.

[docstring: simpeg.data_misfit.BaseDataMisfit.data (simpeg/data_misfit.py, line 46)]
signature: def data(self):

A SimPEG data object.

Returns
-------
simpeg.data.Data
    A SimPEG data object.

[docstring: simpeg.data_misfit.BaseDataMisfit.simulation (simpeg/data_misfit.py, line 61)]
signature: def simulation(self):

A SimPEG simulation object.

Returns
-------
simpeg.simulation.BaseSimulation
    A SimPEG simulation object.

[docstring: simpeg.data_misfit.BaseDataMisfit.debug (simpeg/data_misfit.py, line 78)]
signature: def debug(self):

Print debugging information.

Returns
-------
bool
    Print debugging information.

[docstring: simpeg.data_misfit.BaseDataMisfit.counter (simpeg/data_misfit.py, line 93)]
signature: def counter(self):

SimPEG ``Counter`` object to store iterations and run-times.

Returns
-------
None or simpeg.utils.Counter
    SimPEG ``Counter`` object to store iterations and run-times.

[docstring: simpeg.data_misfit.BaseDataMisfit.nP (simpeg/data_misfit.py, line 109)]
signature: def nP(self):

Number of model parameters.

Returns
-------
int
    Number of model parameters.

[docstring: simpeg.data_misfit.BaseDataMisfit.nD (simpeg/data_misfit.py, line 125)]
signature: def nD(self):

Number of data.

Returns
-------
int
    Number of data.

[docstring: simpeg.data_misfit.BaseDataMisfit.shape (simpeg/data_misfit.py, line 136)]
signature: def shape(self):

Shape of the Jacobian.

The number of data by the number of model parameters.

Returns
-------
tuple of int (n_data, n_param)
    Shape of the Jacobian; i.e. number of data by the number of model parameters.

[docstring: simpeg.data_misfit.BaseDataMisfit.W (simpeg/data_misfit.py, line 149)]
signature: def W(self):

The data weighting matrix.

For a discrete least-squares data misfit function of the form:

.. math::
    \phi_d (\mathbf{m}) = \| \mathbf{W} \mathbf{f}(\mathbf{m}) \|_2^2

:math:`\mathbf{W}` is a linear weighting matrix, :math:`\mathbf{m}` is the model vector,
and :math:`\mathbf{f}` is a discrete mapping function that acts on the model vector.

Returns
-------
scipy.sparse.csr_matrix
    The data weighting matrix.

[docstring: simpeg.data_misfit.BaseDataMisfit.residual (simpeg/data_misfit.py, line 205)]
signature: def residual(self, m, f=None):

Computes the data residual vector for a given model.

Where :math:`\mathbf{d}_\text{obs}` is the observed data vector and :math:`\mathbf{d}_\text{pred}`
is the predicted data vector for a model vector :math:`\mathbf{m}`, this function
computes the data residual:

.. math::
    \mathbf{r} = \mathbf{d}_\text{pred} - \mathbf{d}_\text{obs}

Parameters
----------
m : (n_param, ) numpy.ndarray
    The model for which the function is evaluated.
f : None or simpeg.fields.Fields, optional
    A SimPEG fields object. Used when the fields for the model *m* have
    already been computed.

Returns
-------
(n_data, ) numpy.ndarray
    The data residual vector.

[docstring: simpeg.data_misfit.L2DataMisfit (simpeg/data_misfit.py, line 238)]
signature: class L2DataMisfit(BaseDataMisfit):

Least-squares data misfit.

Define the data misfit as the L2-norm of the weighted residual between observed
data and predicted data for a given model. I.e.:

.. math::
    \phi_d (\mathbf{m}) = \big \| \mathbf{W_d}
    \big ( \mathbf{d}_\text{pred} - \mathbf{d}_\text{obs} \big ) \big \|_2^2

where :math:`\mathbf{d}_\text{obs}` is the observed data vector, :math:`\mathbf{d}_\text{pred}`
is the predicted data vector for a model vector :math:`\mathbf{m}`, and
:math:`\mathbf{W_d}` is the data weighting matrix. The diagonal elements of
:math:`\mathbf{W_d}` are the reciprocals of the data uncertainties
:math:`\boldsymbol{\varepsilon}`. Thus:

.. math::
    \mathbf{W_d} = \text{diag} \left ( \boldsymbol{\varepsilon}^{-1} \right )

Parameters
----------
data : simpeg.data.Data
    A SimPEG data object that has observed data and uncertainties.
simulation : simpeg.simulation.BaseSimulation
    A SimPEG simulation object.
debug : bool
    Print debugging information.
counter : None or simpeg.utils.Counter
    Assign a SimPEG ``Counter`` object to store iterations and run-times.

[docstring: simpeg.data_misfit.L2DataMisfit.__call__ (simpeg/data_misfit.py, line 270)]
signature: def __call__(self, m, f=None):

Evaluate the residual for a given model.

[docstring: simpeg.data_misfit.L2DataMisfit.deriv (simpeg/data_misfit.py, line 280)]
signature: def deriv(self, m, f=None):

Gradient of the data misfit function evaluated for the model provided.

Where :math:`\phi_d (\mathbf{m})` is the data misfit function,
this method evaluates and returns the derivative with respect to the model parameters; i.e.
the gradient:

.. math::
    \frac{\partial \phi_d}{\partial \mathbf{m}}

Parameters
----------
m : (n_param, ) numpy.ndarray
    The model for which the gradient is evaluated.

Returns
-------
(n_param, ) numpy.ndarray
    The gradient of the data misfit function evaluated for the model provided.

[docstring: simpeg.data_misfit.L2DataMisfit.deriv2 (simpeg/data_misfit.py, line 309)]
signature: def deriv2(self, m, v, f=None):

Hessian of the data misfit function evaluated for the model provided.

Where :math:`\phi_d (\mathbf{m})` is the data misfit function,
this method returns the second-derivative (Hessian) with respect to the model parameters:

.. math::
    \frac{\partial^2 \phi_d}{\partial \mathbf{m}^2}

or the second-derivative (Hessian) multiplied by a vector :math:`(\mathbf{v})`:

.. math::
    \frac{\partial^2 \phi_d}{\partial \mathbf{m}^2} \, \mathbf{v}

Parameters
----------
m : (n_param, ) numpy.ndarray
    The model for which the Hessian is evaluated.
v : None or (n_param, ) numpy.ndarray, optional
    A vector.

Returns
-------
(n_param, n_param) scipy.sparse.csr_matrix or (n_param, ) numpy.ndarray
    If the input argument *v* is ``None``, the Hessian of the data misfit
    function for the model provided is returned. If *v* is not ``None``,
    the Hessian multiplied by the vector provided is returned.
