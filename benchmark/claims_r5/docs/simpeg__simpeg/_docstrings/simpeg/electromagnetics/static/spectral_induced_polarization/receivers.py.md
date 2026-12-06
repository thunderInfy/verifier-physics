# Docstrings from simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.BaseRx (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 8)]
signature: class BaseRx(BaseTimeRx):

Base spectral IP receiver class

Parameters
----------
locations : (n_loc, dim) numpy.ndarray
    Receiver locations.
times : numpy.array_like
    Time channels
orientation : {``None``, 'x', 'y', 'z'}
    Receiver orientation
data_type : {"volt", "apparent_chargeability"}
    Data type.
projField : {"phi", "e", "j"}
    Fields solved on the mesh.

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.BaseRx.orientation (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 42)]
signature: def orientation(self):

Orientation of the receiver.

Returns
-------
str
    Orientation of the receiver. One of {None, 'x', 'y', 'z'}

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.BaseRx.projField (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 59)]
signature: def projField(self):

Fields on the mesh

Returns
-------
str
    Fields defined on mesh. One of {"phi", "e", "j"}

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.BaseRx.data_type (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 75)]
signature: def data_type(self):

Data type; i.e. "volt", "apparent_resistivity", "apparent_chargeability"

Returns
-------
str
    Data type; i.e. "volt", "apparent_resistivity", "apparent_chargeability"

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.BaseRx.dc_voltage (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 108)]
signature: def dc_voltage(self):

DC voltage

Returns
-------
numpy.ndarray
    DC data for each receiver

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.BaseRx.getTimeP (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 124)]
signature: def getTimeP(self, times_all):

Returns the time projection matrix.

This is not stored in memory, but is created on demand.

Parameters
----------
times_all : numpy.ndarray
    All times using the time-stepping

Returns
-------
numpy.ndarray
    Time projection from time-steps to time channels

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.BaseRx.eval (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 142)]
signature: def eval(self, src, mesh, f):

Project fields to receivers to get data.

Parameters
----------
src : simpeg.electromagnetics.static.spectral_induced_polarization.sources.BaseRx
    A spectral IP receiver
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
f : simpeg.electromagnetic.static.spectral_induced_polarization.Fields
    The solution for the fields defined on the mesh

Returns
-------
numpy.ndarray
    Fields projected to the receiver(s)

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.BaseRx.evalDeriv (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 170)]
signature: def evalDeriv(self, src, mesh, f, v, adjoint=False):

Derivative of projected fields with respect to the inversion model times a vector.

Parameters
----------
src : simpeg.electromagnetics.static.spectral_induced_polarization.sources.BaseRx
    A spectral IP receiver
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
f : simpeg.electromagnetic.static.spectral_induced_polarization.Fields
    The solution for the fields defined on the mesh
v : numpy.ndarray
    A vector
adjoint : bool, default = ``False``
    If ``True``, return the adjoint

Returns
-------
numpy.ndarray
    derivative of fields times a vector projected to the receiver(s)

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.Dipole (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 203)]
signature: class Dipole(BaseRx):

Spectral IP dipole receiver class

Parameters
----------
locations_m : (n_loc, dim) numpy.ndarray
    M electrode locations; remember to set 'locations_n' keyword argument to define N electrode locations.
locations_n : (n_loc, dim) numpy.ndarray
    N electrode locations; remember to set 'locations_m' keyword argument to define M electrode locations.
locations : list or tuple of length 2 of numpy.ndarray
    M and N electrode locations. In this case, do not set the 'locations_m' and 'locations_n'
    keyword arguments. And we supply a list or tuple of the form [locations_m, locations_n].
orientation : {``None``, 'x', 'y', 'z'}
    Receiver orientation.
data_type : {"volt", "apparent_chargeability"}
    Data type.

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.Dipole.locations (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 262)]
signature: def locations(self):

M and N electrode locations

Returns
-------
list of 2 (n_loc, dim) np.ndarray
    M and N electrode locations.

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.Dipole.locations_m (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 297)]
signature: def locations_m(self):

Locations of the M-electrodes

Returns
-------
(n, dim) numpy.ndarray
    Locations of the M-electrodes

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.Dipole.locations_n (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 308)]
signature: def locations_n(self):

Locations of the N-electrodes

Returns
-------
(n, dim) numpy.ndarray
    Locations of the N-electrodes

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.Dipole.nD (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 320)]
signature: def nD(self):

Number of data associate with the receiver(s).

Returns
-------
int
    Number of data associated with the receiver(s).

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.Dipole.getP (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 330)]
signature: def getP(self, mesh, projected_grid):

Get projection matrix from mesh to receivers

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
projected_grid : str
    Tensor locations on the mesh being interpolated from. *projected_grid* must be one of:

    - 'Ex', 'edges_x'           -> x-component of field defined on x edges
    - 'Ey', 'edges_y'           -> y-component of field defined on y edges
    - 'Ez', 'edges_z'           -> z-component of field defined on z edges
    - 'Fx', 'faces_x'           -> x-component of field defined on x faces
    - 'Fy', 'faces_y'           -> y-component of field defined on y faces
    - 'Fz', 'faces_z'           -> z-component of field defined on z faces
    - 'N', 'nodes'              -> scalar field defined on nodes
    - 'CC', 'cell_centers'      -> scalar field defined on cell centers
    - 'CCVx', 'cell_centers_x'  -> x-component of vector field defined on cell centers
    - 'CCVy', 'cell_centers_y'  -> y-component of vector field defined on cell centers
    - 'CCVz', 'cell_centers_z'  -> z-component of vector field defined on cell centers

Returns
-------
scipy.sparse.csr_matrix
    P, the interpolation matrix

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.Pole (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 377)]
signature: class Pole(BaseRx):

Spectral IP pole receiver class

Parameters
----------
locations : (n_loc, dim) numpy.ndarray
    Receiver locations.
orientation : {``None``, 'x', 'y', 'z'}
    Receiver orientation.
data_type : {"volt", "apparent_resistivity", "apparent_chargeability"}
    Data type.

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.Pole.nD (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 393)]
signature: def nD(self):

Number of data associate with the receiver(s).

Returns
-------
int
    Number of data associated with the receiver(s).

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.receivers.Pole.getP (simpeg/electromagnetics/static/spectral_induced_polarization/receivers.py, line 403)]
signature: def getP(self, mesh, projected_grid):

Get projection matrix from mesh to receivers

Parameters
----------
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
projected_grid : str
    Tensor locations on the mesh being interpolated from. *projected_grid* must be one of:

    - 'Ex', 'edges_x'           -> x-component of field defined on x edges
    - 'Ey', 'edges_y'           -> y-component of field defined on y edges
    - 'Ez', 'edges_z'           -> z-component of field defined on z edges
    - 'Fx', 'faces_x'           -> x-component of field defined on x faces
    - 'Fy', 'faces_y'           -> y-component of field defined on y faces
    - 'Fz', 'faces_z'           -> z-component of field defined on z faces
    - 'N', 'nodes'              -> scalar field defined on nodes
    - 'CC', 'cell_centers'      -> scalar field defined on cell centers
    - 'CCVx', 'cell_centers_x'  -> x-component of vector field defined on cell centers
    - 'CCVy', 'cell_centers_y'  -> y-component of vector field defined on cell centers
    - 'CCVz', 'cell_centers_z'  -> z-component of vector field defined on cell centers

Returns
-------
scipy.sparse.csr_matrix
    P, the interpolation matrix
