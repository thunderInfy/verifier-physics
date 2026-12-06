# Docstrings from simpeg/electromagnetics/frequency_domain/receivers.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.frequency_domain.receivers.BaseRx (simpeg/electromagnetics/frequency_domain/receivers.py, line 6)]
signature: class BaseRx(survey.BaseRx):

Base FDEM receivers class.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
orientation : {'z', 'x', 'y'} or numpy.ndarray
    Receiver orientation.
component : {'real', 'imag', 'both', 'complex'}
    Component of the receiver; i.e. 'real' or 'imag'. The options 'both' and
    'complex' are only available for the 1D layered simulations.
data_type : {'field', 'ppm'}
    Data type observed by the receiver, either field, or ppm secondary
    of the total field.
use_source_receiver_offset : bool, optional
    Whether to interpret the receiver locations as defining the source and receiver
    offset.

[docstring: simpeg.electromagnetics.frequency_domain.receivers.BaseRx.orientation (simpeg/electromagnetics/frequency_domain/receivers.py, line 46)]
signature: def orientation(self):

Orientation of the receiver.

Returns
-------
numpy.ndarray

[docstring: simpeg.electromagnetics.frequency_domain.receivers.BaseRx.component (simpeg/electromagnetics/frequency_domain/receivers.py, line 60)]
signature: def component(self):

Data component; i.e. real or imaginary.

Returns
-------
str : {'real', 'imag', 'both', 'complex'}
    Component of the receiver; i.e. 'real' or 'imag'. The options 'both' and
    'complex' are only available for the 1D layered simulations.

[docstring: simpeg.electromagnetics.frequency_domain.receivers.BaseRx.data_type (simpeg/electromagnetics/frequency_domain/receivers.py, line 92)]
signature: def data_type(self):

The type of data for this receiver.

The data type is either a field measurement or a part per million (ppm) measurement
of the primary field.

Returns
-------
str : {'field', 'ppm'}

Notes
-----
This is currently only implemented for the 1D layered simulations.

[docstring: simpeg.electromagnetics.frequency_domain.receivers.BaseRx.use_source_receiver_offset (simpeg/electromagnetics/frequency_domain/receivers.py, line 115)]
signature: def use_source_receiver_offset(self):

Use source-receiver offset.

Whether to interpret the location as a source-receiver offset.

Returns
-------
bool

Notes
-----
This is currently only implemented for the 1D layered code.

[docstring: simpeg.electromagnetics.frequency_domain.receivers.BaseRx.getP (simpeg/electromagnetics/frequency_domain/receivers.py, line 136)]
signature: def getP(self, mesh, projected_grid):

Get projection matrix from mesh to receivers

Parameters
----------
mesh : discretize.BaseMesh
    A discretize mesh
projected_grid : str
    Define what part of the mesh (i.e. edges, faces, centers, nodes) to
    project from. Must be one of::

        'E', 'edges_'           -> field defined on edges
        'F', 'faces_'           -> field defined on faces
        'CCV', 'cell_centers_'  -> vector field defined on cell centers

Returns
-------
scipy.sparse.csr_matrix
    P, the interpolation matrix

[docstring: simpeg.electromagnetics.frequency_domain.receivers.BaseRx.eval (simpeg/electromagnetics/frequency_domain/receivers.py, line 170)]
signature: def eval(self, src, mesh, f):

Project fields from the mesh to the receiver(s).

Parameters
----------
src : simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc
    A frequency-domain EM source
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
f : simpeg.electromagnetic.frequency_domain.fields.FieldsFDEM
    The solution for the fields defined on the mesh

Returns
-------
numpy.ndarray
    Fields projected to the receiver(s)

[docstring: simpeg.electromagnetics.frequency_domain.receivers.BaseRx.evalDeriv (simpeg/electromagnetics/frequency_domain/receivers.py, line 194)]
signature: def evalDeriv(self, src, mesh, f, du_dm_v=None, v=None, adjoint=False):

Derivative of the projected fields with respect to the model, times a vector.

Parameters
----------
src : simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc
    A frequency-domain EM source
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
f : simpeg.electromagnetic.frequency_domain.fields.FieldsFDEM
    The solution for the fields defined on the mesh
du_dm_v : numpy.ndarray
    The derivative of the fields on the mesh with respect to the model,
    times a vector.
v : numpy.ndarray, optional
    The vector which being multiplied
adjoint : bool
    If ``True``, return the ajoint

Returns
-------
numpy.ndarray
    The derivative times a vector at the receiver(s)

[docstring: simpeg.electromagnetics.frequency_domain.receivers.PointElectricField (simpeg/electromagnetics/frequency_domain/receivers.py, line 261)]
signature: class PointElectricField(BaseRx):

Measure FDEM electric field at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
orientation : {'x', 'y', 'z'}
    Receiver orientation.
component : {'real', 'imag'}
    Real or imaginary component.

[docstring: simpeg.electromagnetics.frequency_domain.receivers.PointMagneticFluxDensity (simpeg/electromagnetics/frequency_domain/receivers.py, line 279)]
signature: class PointMagneticFluxDensity(BaseRx):

Measure FDEM total field magnetic flux density at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
orientation : {'x', 'y', 'z'}
    Receiver orientation.
component : {'real', 'imag'}
    Real or imaginary component.

[docstring: simpeg.electromagnetics.frequency_domain.receivers.PointMagneticFluxDensitySecondary (simpeg/electromagnetics/frequency_domain/receivers.py, line 297)]
signature: class PointMagneticFluxDensitySecondary(BaseRx):

Measure FDEM secondary magnetic flux density at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
orientation : {'x', 'y', 'z'}
    Receiver orientation.
component : {'real', 'imag'}
    Real or imaginary component.

[docstring: simpeg.electromagnetics.frequency_domain.receivers.PointMagneticField (simpeg/electromagnetics/frequency_domain/receivers.py, line 315)]
signature: class PointMagneticField(BaseRx):

Measure FDEM total magnetic field at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
orientation : {'x', 'y', 'z'}
    Receiver orientation.
component : {'real', 'imag', 'both', 'complex'}
    Component of the receiver; i.e. 'real' or 'imag'. The options 'both' and
    'complex' are only available for the 1D layered simulations.
data_type : {'field', 'ppm'}
    Data type observed by the receiver, either field, or ppm secondary
    of the total field.
use_source_receiver_offset : bool, optional
    Whether to interpret the receiver locations as defining the source and receiver
    offset.

Notes
-----
`data_type`, `use_source_receiver_offset`, and the options of `'both'` and
`'complex'` for component are only implemented for the `Simulation1DLayered`.

[docstring: simpeg.electromagnetics.frequency_domain.receivers.PointMagneticFieldSecondary (simpeg/electromagnetics/frequency_domain/receivers.py, line 345)]
signature: class PointMagneticFieldSecondary(BaseRx):

Magnetic flux FDEM receiver


locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
orientation : {'x', 'y', 'z'}
    Receiver orientation
component : {'real', 'imag', 'both', 'complex'}
    Component of the receiver; i.e. 'real' or 'imag'. The options 'both' and
    'complex' are only available for the 1D layered simulations.
data_type : {'field', 'ppm'}
    Data type observed by the receiver, either field, or ppm secondary
    of the total field.
use_source_receiver_offset : bool, optional
    Whether to interpret the receiver locations as defining the source and receiver
    offset.

Notes
-----
`data_type`, `use_source_receiver_offset`, and the options of `'both'` and
`'complex'` for component are only implemented for the `Simulation1DLayered`.

[docstring: simpeg.electromagnetics.frequency_domain.receivers.PointCurrentDensity (simpeg/electromagnetics/frequency_domain/receivers.py, line 377)]
signature: class PointCurrentDensity(BaseRx):

Measure FDEM current density at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
orientation : {'x', 'y', 'z'}
    Receiver orientation.
component : {'real', 'imag'}
    Real or imaginary component.
