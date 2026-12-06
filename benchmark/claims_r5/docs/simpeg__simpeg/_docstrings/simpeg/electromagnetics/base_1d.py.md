# Docstrings from simpeg/electromagnetics/base_1d.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.base_1d.BaseEM1DSimulation (simpeg/electromagnetics/base_1d.py, line 38)]
signature: class BaseEM1DSimulation(BaseSimulation):

Base simulation class for simulating the EM response over a 1D layered Earth
for a single sounding. The simulation computes the fields by solving the
Hankel transform solutions from Electromagnetic Theory for Geophysical
Applications: Chapter 4 (Ward and Hohmann, 1988).

[docstring: simpeg.electromagnetics.base_1d.BaseEM1DSimulation.hankel_filter (simpeg/electromagnetics/base_1d.py, line 151)]
signature: def hankel_filter(self):

The hankel filter used.

Returns
-------
str

See Also
--------
libdlf.hankel
    The package housing the filter values.

[docstring: simpeg.electromagnetics.base_1d.BaseEM1DSimulation.fix_Jmatrix (simpeg/electromagnetics/base_1d.py, line 178)]
signature: def fix_Jmatrix(self):

Whether to fix the sensitivity matrix.

Returns
-------
bool

[docstring: simpeg.electromagnetics.base_1d.BaseEM1DSimulation.topo (simpeg/electromagnetics/base_1d.py, line 192)]
signature: def topo(self):

Topography.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.base_1d.BaseEM1DSimulation.n_layer (simpeg/electromagnetics/base_1d.py, line 206)]
signature: def n_layer(self):

number of layers

[docstring: simpeg.electromagnetics.base_1d.BaseEM1DSimulation.n_filter (simpeg/electromagnetics/base_1d.py, line 211)]
signature: def n_filter(self):

Length of filter

[docstring: simpeg.electromagnetics.base_1d.BaseEM1DSimulation.depth (simpeg/electromagnetics/base_1d.py, line 216)]
signature: def depth(self):

layer depths

[docstring: simpeg.electromagnetics.base_1d.BaseEM1DSimulation.n_points_per_path (simpeg/electromagnetics/base_1d.py, line 223)]
signature: def n_points_per_path(self):

The number of integration points for each segment of line current sources.

Returns
-------
int

[docstring: simpeg.electromagnetics.base_1d.BaseEM1DSimulation.compute_complex_sigma (simpeg/electromagnetics/base_1d.py, line 236)]
signature: def compute_complex_sigma(self, frequencies):

Computes the complex conductivity matrix using Pelton's Cole-Cole model:

Parameters
----------
frequencies : (n_frequencies,) array
    Array with frequencies.

    .. important::

        For IP cases (non-null chargeability), computations assume
        conductivity/frequency at infinite frequency were passed
        (see notes below).

Returns
-------
out : (n_layers, n_frequencies) array
    A 2D array of complex conductivities for all layers.

Notes
-----
Complex conductivity is obtained following (Pelton, 1978):

.. math ::

    \sigma (\omega ) = \sigma_{\infty} \Bigg (
        1 - \frac{\eta}{1 + (1-\eta ) (i\omega \tau)^c}
    \Bigg )

where :math:`\eta`, :math:`\tau` and :math:`c` are the model
chargeability (V/V), relaxation time (s) and frequency exponent (-)

This formulation relies on the conductivity at infinite frequency
:math:`\sigma_{\infty}` which lightly differs from Pelton's — based on
the conductivity at 0 frequency :math:`\sigma_0`:

.. math ::

    \sigma_0 = ( 1 - \eta ) \sigma_{\infty}

[docstring: simpeg.electromagnetics.base_1d.BaseEM1DSimulation.compute_complex_mu (simpeg/electromagnetics/base_1d.py, line 309)]
signature: def compute_complex_mu(self, frequencies):

Computes the complex magnetic permeability matrix assuming a log-uniform
distribution of time-relaxation constants:

Parameters
----------
frequencies : (n_frequencies,) array
    Array with frequencies.

Returns
-------
out : (n_layers, n_frequencies) array
    The complex magnetic susceptibility matrix.

Notes
-----
Formulation is:

.. math::

    \chi (\omega ) = \chi + \Delta \chi \Bigg [
        1 - \Bigg ( \frac{1}{ln (\tau_2 / \tau_1 )} \Bigg )
        ln \Bigg ( \frac{1 + i\omega \tau_2}{1 + i\omega tau_1} ) \Bigg )
    \Bigg ]
