# Docstrings from simpeg/electromagnetics/time_domain/receivers.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.time_domain.receivers.BaseRx (simpeg/electromagnetics/time_domain/receivers.py, line 8)]
signature: class BaseRx(BaseTimeRx):

Base TDEM receiver class

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
orientation : {'z', 'x', 'y'} or numpy.ndarray
    Receiver orientation.
times : (n_times) numpy.ndarray
    Time channels

[docstring: simpeg.electromagnetics.time_domain.receivers.BaseRx.orientation (simpeg/electromagnetics/time_domain/receivers.py, line 43)]
signature: def orientation(self):

Orientation of the receiver.

Returns
-------
numpy.ndarray
    Orientation of the receiver.

[docstring: simpeg.electromagnetics.time_domain.receivers.BaseRx.use_source_receiver_offset (simpeg/electromagnetics/time_domain/receivers.py, line 58)]
signature: def use_source_receiver_offset(self):

Use source-receiver offset.

Whether to interpret the location as a source-receiver offset.

Returns
-------
bool

Notes
-----
This is currently only implemented for the 1D layered code.

[docstring: simpeg.electromagnetics.time_domain.receivers.BaseRx.getSpatialP (simpeg/electromagnetics/time_domain/receivers.py, line 79)]
signature: def getSpatialP(self, mesh, f):

Get spatial projection matrix from mesh to receivers.

Only constructed when called.

Parameters
----------
mesh : discretize.BaseMesh
    A discretize mesh
f : simpeg.electromagnetics.time_domain.fields.FieldsTDEM

Returns
-------
scipy.sparse.csr_matrix
    P, the interpolation matrix

[docstring: simpeg.electromagnetics.time_domain.receivers.BaseRx.getTimeP (simpeg/electromagnetics/time_domain/receivers.py, line 104)]
signature: def getTimeP(self, time_mesh, f):

Get time projection matrix from mesh to receivers.

Only constructed when called.

Parameters
----------
time_mesh : discretize.TensorMesh
    A 1D ``TensorMesh`` defining the time discretization
f : simpeg.electromagnetics.time_domain.fields.FieldsTDEM

Returns
-------
scipy.sparse.csr_matrix
    P, the interpolation matrix

[docstring: simpeg.electromagnetics.time_domain.receivers.BaseRx.getP (simpeg/electromagnetics/time_domain/receivers.py, line 123)]
signature: def getP(self, mesh, time_mesh, f):

Returns projection matrices as a list for all components collected by the receivers.

Parameters
----------
mesh : discretize.BaseMesh
    A discretize mesh defining spatial discretization
time_mesh : discretize.TensorMesh
    A 1D ``TensorMesh`` defining the time discretization
f : simpeg.electromagnetics.time_domain.fields.FieldsTDEM

Returns
-------
scipy.sparse.csr_matrix
    Returns full projection matrix from fields to receivers.

Notes
-----
Projection matrices are stored as a dictionary (mesh, time_mesh) if storeProjections is True

[docstring: simpeg.electromagnetics.time_domain.receivers.BaseRx.eval (simpeg/electromagnetics/time_domain/receivers.py, line 155)]
signature: def eval(self, src, mesh, time_mesh, f):

Project fields to receivers to get data.

Parameters
----------
src : simpeg.electromagnetics.frequency_domain.sources.BaseTDEMSrc
    A time-domain EM source
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
time_mesh : discretize.TensorMesh
    A 1D ``TensorMesh`` defining the time discretization
f : simpeg.electromagnetic.time_domain.fields.FieldsTDEM
    The solution for the fields defined on the mesh

Returns
-------
numpy.ndarray
    Fields projected to the receiver(s)

[docstring: simpeg.electromagnetics.time_domain.receivers.BaseRx.evalDeriv (simpeg/electromagnetics/time_domain/receivers.py, line 178)]
signature: def evalDeriv(self, src, mesh, time_mesh, f, v, adjoint=False):

Derivative of projected fields with respect to the inversion model times a vector.

Parameters
----------
src : simpeg.electromagnetics.frequency_domain.sources.BaseTDEMSrc
    A time-domain EM source
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
time_mesh : discretize.TensorMesh
    A 1D ``TensorMesh`` defining the time discretization
f : simpeg.electromagnetic.time_domain.fields.FieldsTDEM
    The solution for the fields defined on the mesh
v : numpy.ndarray
    A vector
adjoint : bool, default = ``False``
    If ``True``, return the adjoint

Returns
-------
numpy.ndarray
    derivative of fields times a vector projected to the receiver(s)

[docstring: simpeg.electromagnetics.time_domain.receivers.PointElectricField (simpeg/electromagnetics/time_domain/receivers.py, line 211)]
signature: class PointElectricField(BaseRx):

Measure TDEM electric field at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
times : (n_times) numpy.ndarray
    Time channels
orientation : {'z', 'x', 'y'}
    Receiver orientation.

[docstring: simpeg.electromagnetics.time_domain.receivers.PointMagneticFluxDensity (simpeg/electromagnetics/time_domain/receivers.py, line 231)]
signature: class PointMagneticFluxDensity(BaseRx):

Measure TDEM magnetic flux density at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
times : (n_times) numpy.ndarray
    Time channels
orientation : {'z', 'x', 'y'}
    Receiver orientation.

[docstring: simpeg.electromagnetics.time_domain.receivers.PointMagneticFluxTimeDerivative (simpeg/electromagnetics/time_domain/receivers.py, line 251)]
signature: class PointMagneticFluxTimeDerivative(BaseRx):

Measure time-derivative of magnetic flux density at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
times : (n_times) numpy.ndarray
    Time channels
orientation : {'z', 'x', 'y'}
    Receiver orientation.

[docstring: simpeg.electromagnetics.time_domain.receivers.PointMagneticFluxTimeDerivative.eval (simpeg/electromagnetics/time_domain/receivers.py, line 270)]
signature: def eval(self, src, mesh, time_mesh, f):

Project solution of fields to receivers to get data.

Parameters
----------
src : simpeg.electromagnetics.frequency_domain.sources.BaseTDEMSrc
    A time-domain EM source
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
time_mesh : discretize.TensorMesh
    A 1D ``TensorMesh`` defining the time discretization
f : simpeg.electromagnetic.time_domain.fields.FieldsTDEM
    The solution for the fields defined on the mesh

Returns
-------
numpy.ndarray
    Fields projected to the receiver(s)

[docstring: simpeg.electromagnetics.time_domain.receivers.PointMagneticFluxTimeDerivative.getTimeP (simpeg/electromagnetics/time_domain/receivers.py, line 299)]
signature: def getTimeP(self, time_mesh, f):

Get time projection matrix from mesh to receivers.

Only constructed when called.

Parameters
----------
time_mesh : discretize.TensorMesh
    A 1D ``TensorMesh`` defining the time discretization
f : simpeg.electromagnetics.time_domain.fields.FieldsTDEM

Returns
-------
scipy.sparse.csr_matrix
    P, the interpolation matrix

[docstring: simpeg.electromagnetics.time_domain.receivers.PointMagneticField (simpeg/electromagnetics/time_domain/receivers.py, line 324)]
signature: class PointMagneticField(BaseRx):

Measure TDEM magnetic field at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
times : (n_times) numpy.ndarray
    Time channels
orientation : {'z', 'x', 'y'}
    Receiver orientation.

[docstring: simpeg.electromagnetics.time_domain.receivers.PointCurrentDensity (simpeg/electromagnetics/time_domain/receivers.py, line 344)]
signature: class PointCurrentDensity(BaseRx):

Measure TDEM current density at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
times : (n_times) numpy.ndarray
    Time channels
orientation : {'z', 'x', 'y'}
    Receiver orientation.

[docstring: simpeg.electromagnetics.time_domain.receivers.PointMagneticFieldTimeDerivative (simpeg/electromagnetics/time_domain/receivers.py, line 364)]
signature: class PointMagneticFieldTimeDerivative(BaseRx):

Measure time-derivative of magnet field at a point.

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
times : (n_times) numpy.ndarray
    Time channels
orientation : {'z', 'x', 'y'}
    Receiver orientation.
