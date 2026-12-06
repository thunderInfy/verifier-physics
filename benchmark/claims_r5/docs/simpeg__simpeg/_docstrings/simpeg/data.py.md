# Docstrings from simpeg/data.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.data.Data (simpeg/data.py, line 10)]
signature: class Data:

Class for defining data in SimPEG.

The ``Data`` class is used to create an object which connects the survey geometry,
observed data and data uncertainties.

Parameters
----------
survey : simpeg.survey.BaseSurvey
    A SimPEG survey object. For each geophysical method, the survey object defines
    the survey geometry; i.e. sources, receivers, data type.
dobs : (n) numpy.ndarray
    Observed data.
relative_error : None or float or numpy.ndarray, optional
    Assign relative uncertainties to the data using relative error; sometimes
    referred to as percent uncertainties. For each datum, we assume the
    standard deviation of Gaussian noise is the relative error times the
    absolute value of the datum; i.e. :math:`C_{err} \times |d|`.
noise_floor : None or float or numpy.ndarray, optional
    Assign floor/absolute uncertainties to the data. For each datum, we assume
    standard deviation of Gaussian noise is equal to *noise_floor*.
standard_deviation : None or float or numpy.ndarray, optional
    Directly define the uncertainties on the data by assuming we know the standard
    deviations of the Gaussian noise. This is essentially the same as *noise_floor*.
    If set however, this will override *relative_error* and *noise_floor*. If none
    are given, this defaults to 0.0

Notes
-----
If *noise_floor* (:math:`\varepsilon_{floor}`) and *relative_error*
(:math:`C_{err}`) are used to define the uncertainties on the data, then for
each datum (:math:`d`), the total uncertainty is given by:

.. math::
    \varepsilon = \sqrt{\varepsilon_{floor}^2 + \big ( C_{err} |d| \big )^2}

By using *standard_deviation* to assign the uncertainties, we are effectively
providing :math:`\varepsilon` directly.

[docstring: simpeg.data.Data.survey (simpeg/data.py, line 96)]
signature: def survey(self):

The survey for this data.

Returns
-------
simpeg.simulation.BaseSurvey

[docstring: simpeg.data.Data.dobs (simpeg/data.py, line 110)]
signature: def dobs(self):

Vector of the observed data.

Returns
-------
numpy.ndarray

Notes
-----
This array can also be modified by directly indexing the data object
using the a tuple of the survey's sources and receivers.

>>> data = Data(survey)
>>> for src in survey.source_list:
...     for rx in src.receiver_list:
...         data[src, rx] = datum

[docstring: simpeg.data.Data.relative_error (simpeg/data.py, line 136)]
signature: def relative_error(self):

Relative error of the data.

This can be set using an array of the
same size as the data (e.g. if you want to assign a different relative
error to each datum) or as a scalar if you would like to assign a
the same relative error to all data.

The standard_deviation is constructed as follows::

    np.sqrt( (relative_error * np.abs(dobs))**2 + noise_floor**2 )

For example, if you set

>>> data = Data(survey, dobs=dobs)
>>> data.relative_error = 0.05

then the contribution to the standard_deviation is equal to

>>> data.relative_error * np.abs(data.dobs)

Returns
-------
None or float or numpy.ndarray

[docstring: simpeg.data.Data.noise_floor (simpeg/data.py, line 179)]
signature: def noise_floor(self):

Noise floor of the data.

This can be set using an array of the
same size as the data (e.g. if you want to assign a different noise
floor to each datum) or as a scalar if you would like to assign a
the same noise floor to all data.

The standard_deviation is constructed as follows::

    np.sqrt( (relative_error * np.abs(dobs))**2 + noise_floor**2 )

For example, if you set

>>> data = Data(survey, dobs=dobs)
>>> data.noise_floor = 1e-10

then the contribution to the standard_deviation is equal to

>>> data.noise_floor

Returns
-------
None or float or numpy.ndarray

[docstring: simpeg.data.Data.standard_deviation (simpeg/data.py, line 222)]
signature: def standard_deviation(self):

Return data uncertainties; i.e. the estimates of the standard deviations of the noise.

If the *standard_deviation* property has already been set, it is returned
directly. However if **standard_deviations** is ``None``, then uncertainties
are computed and returned according to the values assigned to the *noise_floor*
and *relative_error* properties.

Where :math:`\varepsilon_{floor}` is the floor uncertainty and :math:`C_{err}`
is the relative error for each datum :math:`d`, the total uncertainty
:math:`\varepsilon` is given by:

.. math::
    \varepsilon = \sqrt{\varepsilon_{floor}^2 + \big ( C_{err} |d| \big )^2}

Returns
-------
numpy.ndarray
    The uncertainties applied to the data. Assuming the noise on the data
    are independent Gaussian with zero mean, the uncertainties represent
    estimates of the standard deviations of the noise on the data.

[docstring: simpeg.data.Data.nD (simpeg/data.py, line 265)]
signature: def nD(self):

The number of observed data

Returns
-------
int
    The number of observed data

[docstring: simpeg.data.Data.shape (simpeg/data.py, line 276)]
signature: def shape(self):

The shape of the array containing the observed data

Returns
-------
int or tuple of int
    The shape of the array containing the observed data

[docstring: simpeg.data.Data.tovec (simpeg/data.py, line 298)]
signature: def tovec(self):

Convert observed data to a vector

Returns
-------
(nD) numpy.ndarray
    Observed data organized in a vector

[docstring: simpeg.data.Data.fromvec (simpeg/data.py, line 308)]
signature: def fromvec(self, v):

Convert data to vector and assign to observed data

This method converts the input numerical array *v* to a vector using
`py:meth:mkvc`, then replaces the current *dobs* property of the data
object with the new vector.

Parameters
----------
v : numpy.ndarray
    A numerical array that will be converted to a vector and
    used to replace the current quantity stored in the *dobs* property.

[docstring: simpeg.data.SyntheticData (simpeg/data.py, line 325)]
signature: class SyntheticData(Data):

Synthetic data class.

The ``SyntheticData`` class is a :py:class:`simpeg.data.Data` class that allows the
user to keep track of both clean and noisy data.

Parameters
----------
survey : simpeg.survey.BaseSurvey
    A SimPEG survey object. For each geophysical method, the survey object defines
    the survey geometry; i.e. sources, receivers, data type.
dobs : numpy.ndarray
    Observed data.
dclean : (nD) numpy.ndarray
    Noiseless data.
relative_error : float or np.ndarray
    Assign relative uncertainties to the data using relative error; sometimes
    referred to as percent uncertainties. For each datum, we assume the
    standard deviation of Gaussian noise is the relative error times the
    absolute value of the datum; i.e. :math:`C_{err} \times |d|`.
noise_floor : float or np.ndarray
    Assign floor/absolute uncertainties to the data. For each datum, we assume
    standard deviation of Gaussian noise is equal to *noise_floor*.

[docstring: simpeg.data.SyntheticData.dclean (simpeg/data.py, line 365)]
signature: def dclean(self):

Vector of the clean synthetic data.

Returns
-------
numpy.ndarray

Notes
-----
This array should be indexing the data object
using a tuple of the survey's sources and receivers.

>>> data = Data(survey)
>>> for src in survey.source_list:
...     for rx in src.receiver_list:
...         data.dclean[src, rx] = datum
