# Docstrings from simpeg/electromagnetics/static/resistivity/IODC.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.survey_layout (simpeg/electromagnetics/static/resistivity/IODC.py, line 109)]
signature: def survey_layout(self):

Survey geometry of DC surveys.

Returns
-------
{"SURFACE", "BOREHOLE", "GENERAL"}

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.survey_type (simpeg/electromagnetics/static/resistivity/IODC.py, line 125)]
signature: def survey_type(self):

Survey geometry of DC surveys.

Returns
-------
{"dipole-dipole", "pole-dipole", "dipole-pole", "pole-pole"}

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.dimension (simpeg/electromagnetics/static/resistivity/IODC.py, line 143)]
signature: def dimension(self):

Dimension of electrode locations.

Returns
-------
int

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.a_locations (simpeg/electromagnetics/static/resistivity/IODC.py, line 157)]
signature: def a_locations(self):

Locations of the positive (+) current electrodes.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.b_locations (simpeg/electromagnetics/static/resistivity/IODC.py, line 173)]
signature: def b_locations(self):

Locations of the negative (-) current electrodes.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.m_locations (simpeg/electromagnetics/static/resistivity/IODC.py, line 189)]
signature: def m_locations(self):

Locations of the positive (+) potential electrodes.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.n_locations (simpeg/electromagnetics/static/resistivity/IODC.py, line 205)]
signature: def n_locations(self):

Locations of the negative (-) potential electrodes.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.electrode_locations (simpeg/electromagnetics/static/resistivity/IODC.py, line 221)]
signature: def electrode_locations(self):

Unique locations of a, b, m, n electrodes.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.data_dc_type (simpeg/electromagnetics/static/resistivity/IODC.py, line 240)]
signature: def data_dc_type(self):

Type of DC-IP survey.

Returns
-------
{"volt", "apparent_resistivity", "apparent_conductivity"}

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.data_dc (simpeg/electromagnetics/static/resistivity/IODC.py, line 258)]
signature: def data_dc(self):

Measured DC data.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.data_ip_type (simpeg/electromagnetics/static/resistivity/IODC.py, line 274)]
signature: def data_ip_type(self):

Type of DC-IP survey.

Returns
-------
{"volt", "apparent_chargeability"}

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.data_ip (simpeg/electromagnetics/static/resistivity/IODC.py, line 290)]
signature: def data_ip(self):

Measured IP data.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.data_sip_type (simpeg/electromagnetics/static/resistivity/IODC.py, line 306)]
signature: def data_sip_type(self):

Type of DC-IP survey.

Returns
-------
{"volt", "apparent_chargeability"}

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.data_sip (simpeg/electromagnetics/static/resistivity/IODC.py, line 322)]
signature: def data_sip(self):

Measured Spectral IP data.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.times_ip (simpeg/electromagnetics/static/resistivity/IODC.py, line 338)]
signature: def times_ip(self):

Time channels of measured Spectral IP voltages (s).

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.G (simpeg/electromagnetics/static/resistivity/IODC.py, line 354)]
signature: def G(self):

Geometric factor of DC-IP survey.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.grids (simpeg/electromagnetics/static/resistivity/IODC.py, line 370)]
signature: def grids(self):

Geometric factor of DC-IP survey.

Returns
-------
numpy.ndarray of float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.space_type (simpeg/electromagnetics/static/resistivity/IODC.py, line 386)]
signature: def space_type(self):

Type of DC-IP survey.

Returns
-------
{"half-space", "whole-space"}

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.line_inds (simpeg/electromagnetics/static/resistivity/IODC.py, line 402)]
signature: def line_inds(self):

Line indices.

Returns
-------
numpy.ndarray of int

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.sort_inds (simpeg/electromagnetics/static/resistivity/IODC.py, line 420)]
signature: def sort_inds(self):

Sorting indices from ABMN

Returns
-------
numpy.ndarray of int

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.mesh (simpeg/electromagnetics/static/resistivity/IODC.py, line 439)]
signature: def mesh(self):

Mesh for discretization.

Returns
-------
discretize.base.BaseMesh

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.dx (simpeg/electromagnetics/static/resistivity/IODC.py, line 455)]
signature: def dx(self):

Length of corecell in x-direction.

Returns
-------
float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.dy (simpeg/electromagnetics/static/resistivity/IODC.py, line 471)]
signature: def dy(self):

Length of corecell in y-direction.

Returns
-------
float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.dz (simpeg/electromagnetics/static/resistivity/IODC.py, line 487)]
signature: def dz(self):

Length of corecell in z-direction.

Returns
-------
float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.npad_x (simpeg/electromagnetics/static/resistivity/IODC.py, line 503)]
signature: def npad_x(self):

The number of padding cells x-direction.

Returns
-------
int

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.npad_y (simpeg/electromagnetics/static/resistivity/IODC.py, line 517)]
signature: def npad_y(self):

The number of padding cells y-direction.

Returns
-------
int

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.npad_z (simpeg/electromagnetics/static/resistivity/IODC.py, line 531)]
signature: def npad_z(self):

The number of padding cells y-direction.

Returns
-------
int

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.pad_rate_x (simpeg/electromagnetics/static/resistivity/IODC.py, line 545)]
signature: def pad_rate_x(self):

Expansion rate of padding cells in  x-direction.

Returns
-------
float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.pad_rate_y (simpeg/electromagnetics/static/resistivity/IODC.py, line 559)]
signature: def pad_rate_y(self):

Expansion rate of padding cells in  x-direction.

Returns
-------
float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.pad_rate_z (simpeg/electromagnetics/static/resistivity/IODC.py, line 573)]
signature: def pad_rate_z(self):

Expansion rate of padding cells in  x-direction.

Returns
-------
float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.ncell_per_dipole (simpeg/electromagnetics/static/resistivity/IODC.py, line 587)]
signature: def ncell_per_dipole(self):

The number of cells between dipole electrodes.

Returns
-------
int

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.corezlength (simpeg/electromagnetics/static/resistivity/IODC.py, line 601)]
signature: def corezlength(self):

Core depth (m).

Returns
-------
float

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.voltages (simpeg/electromagnetics/static/resistivity/IODC.py, line 625)]
signature: def voltages(self):

Votages (V)

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.apparent_resistivity (simpeg/electromagnetics/static/resistivity/IODC.py, line 639)]
signature: def apparent_resistivity(self):

Apparent Resistivity (Ohm-m)

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.apparent_conductivity (simpeg/electromagnetics/static/resistivity/IODC.py, line 654)]
signature: def apparent_conductivity(self):

Apparent Conductivity (S/m)

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.voltages_ip (simpeg/electromagnetics/static/resistivity/IODC.py, line 667)]
signature: def voltages_ip(self):

IP votages (V)

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.voltages_sip (simpeg/electromagnetics/static/resistivity/IODC.py, line 682)]
signature: def voltages_sip(self):

IP votages (V)

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.apparent_chargeability (simpeg/electromagnetics/static/resistivity/IODC.py, line 696)]
signature: def apparent_chargeability(self):

Apparent Conductivity (S/m)

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.apparent_chargeability_sip (simpeg/electromagnetics/static/resistivity/IODC.py, line 713)]
signature: def apparent_chargeability_sip(self):

Apparent Conductivity (S/m)

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.geometric_factor (simpeg/electromagnetics/static/resistivity/IODC.py, line 728)]
signature: def geometric_factor(self, survey):

Compute geometric factor, G, using locational informaition
in survey object

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.from_abmn_locations_to_survey (simpeg/electromagnetics/static/resistivity/IODC.py, line 736)]
signature: def from_abmn_locations_to_survey(self, a_locations, b_locations, m_locations, n_locations, survey_type=None, data_dc=None, data_ip=None, data_sip=None, data_dc_type='volt', data_ip_type='volt', data_sip_type='volt', fname=None, dimension=2, line_inds=None, times_ip=None):

read A, B, M, N electrode location and data (V or apparent_resistivity)

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.set_mesh (simpeg/electromagnetics/static/resistivity/IODC.py, line 860)]
signature: def set_mesh(self, topo=None, dx=None, dy=None, dz=None, corezlength=None, npad_x=None, npad_y=None, npad_z=None, pad_rate_x=None, pad_rate_y=None, pad_rate_z=None, ncell_per_dipole=None, mesh_type='TensorMesh', dimension=2, method='nearest'):

Set up a mesh for a given DC survey

[docstring: simpeg.electromagnetics.static.resistivity.IODC.IO.plotPseudoSection (simpeg/electromagnetics/static/resistivity/IODC.py, line 1123)]
signature: def plotPseudoSection(self, data_type='apparent_resistivity', data=None, dataloc=True, aspect_ratio=2, scale='log', cmap='viridis', ncontour=10, ax=None, figname=None, clim=None, label=None, iline=0, orientation='vertical'):

Plot 2D pseudo-section for DC-IP data
