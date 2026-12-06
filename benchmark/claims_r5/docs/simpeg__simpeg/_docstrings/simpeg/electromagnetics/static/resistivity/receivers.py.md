# Docstrings from simpeg/electromagnetics/static/resistivity/receivers.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.static.resistivity.receivers.BaseRx (simpeg/electromagnetics/static/resistivity/receivers.py, line 10)]
signature: class BaseRx(BaseSimPEGRx):

Base DC/IP receiver class

Parameters
----------
locations : (n_loc, n_dim) numpy.ndarray
    Receiver locations.
data_type : {"volt", "apparent_resistivity", "apparent_chargeability"}
    Type of data observered
orientation : {None, "x", "y", "z"}
projField : {"phi", "e", "j"}
    Fields solved on the mesh.

[docstring: simpeg.electromagnetics.static.resistivity.receivers.BaseRx.orientation (simpeg/electromagnetics/static/resistivity/receivers.py, line 41)]
signature: def orientation(self):

Orientation of the receiver.

Returns
-------
str
    Orientation of the receiver. One of {None, 'x', 'y', 'z'}

[docstring: simpeg.electromagnetics.static.resistivity.receivers.BaseRx.projField (simpeg/electromagnetics/static/resistivity/receivers.py, line 63)]
signature: def projField(self):

Fields on the mesh

Returns
-------
str
    Fields defined on mesh. One of {"phi", "e", "j"}

[docstring: simpeg.electromagnetics.static.resistivity.receivers.BaseRx.data_type (simpeg/electromagnetics/static/resistivity/receivers.py, line 78)]
signature: def data_type(self):

Data type; i.e. "volt", "apparent_resistivity", "apparent_chargeability"

Returns
-------
str
    Data type; i.e. "volt", "apparent_resistivity", "apparent_chargeability"

[docstring: simpeg.electromagnetics.static.resistivity.receivers.BaseRx.geometric_factor (simpeg/electromagnetics/static/resistivity/receivers.py, line 126)]
signature: def geometric_factor(self):

Calculate geometric factor for every receiver.

Consider you have current electrodes *A* and *B*, and potential electrodes *M* and *N*.
Let :math:`R_{AM}` represents the scalar horizontal distance between electrodes *A*
and *M*; likewise for :math:`R_{BM}`, :math:`R_{AN}` and :math:`R_{BN}`.
The geometric factor is given by:

.. math::
    G = \frac{1}{C} \bigg [ \frac{1}{R_{AM}} - \frac{1}{R_{BM}} - \frac{1}{R_{AN}} + \frac{1}{R_{BN}}  \bigg ]

where :math:`C=2\pi` for a halfspace and :math:`C=4\pi` for a wholespace.

Returns
-------
(nD) numpy.ndarray
    Geometric factor for each datum

[docstring: simpeg.electromagnetics.static.resistivity.receivers.BaseRx.eval (simpeg/electromagnetics/static/resistivity/receivers.py, line 156)]
signature: def eval(self, src, mesh, f):

Project fields from the mesh to the receiver(s).

Parameters
----------
src : simpeg.electromagnetics.static.resistivity.sources.BaseSrc
    A DC/IP source
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
f : simpeg.electromagnetic.static.fields.FieldsDC
    The solution for the fields defined on the mesh

Returns
-------
numpy.ndarray
    Fields projected to the receiver(s)

[docstring: simpeg.electromagnetics.static.resistivity.receivers.BaseRx.evalDeriv (simpeg/electromagnetics/static/resistivity/receivers.py, line 194)]
signature: def evalDeriv(self, src, mesh, f, v=None, adjoint=False):

Derivative of the projected fields with respect to the model, times a vector.

Parameters
----------
src : simpeg.electromagnetics.static.resistivity.sources.BaseSrc
    A frequency-domain EM source
mesh : discretize.base.BaseMesh
    The mesh on which the discrete set of equations is solved
f : simpeg.electromagnetic.static.resistivity.fields.FieldsDC
    The solution for the fields defined on the mesh
du_dm_v : numpy.ndarray, default = ``None``
    The derivative of the fields on the mesh with respect to the model,
    times a vector.
v : numpy.ndarray
    The vector which being multiplied
adjoint : bool, default = ``False``
    If ``True``, return the adjoint

Returns
-------
numpy.ndarray
    The derivative times a vector at the receiver(s)

[docstring: simpeg.electromagnetics.static.resistivity.receivers.Dipole (simpeg/electromagnetics/static/resistivity/receivers.py, line 247)]
signature: class Dipole(BaseRx):

Dipole receiver class

Parameters
----------
locations_m : (n_loc, dim) numpy.ndarray
    M electrode locations; remember to set 'locations_n' keyword argument to define N electrode locations.
locations_n : (n_loc, dim) numpy.ndarray
    N electrode locations; remember to set 'locations_m' keyword argument to define M electrode locations.
locations : list or tuple of length 2 of numpy.ndarray
    M and N electrode locations. In this case, do not set the 'locations_m' and 'locations_n'
    keyword arguments. And we supply a list or tuple of the form [locations_m, locations_n].
data_type : {'volt', 'apparent_resistivity', 'apparent_chargeability'}
    Data type.

Notes
-----
Either pass both `locations_m` and `locations_n` arguments, or pass only `locations`
argument.

[docstring: simpeg.electromagnetics.static.resistivity.receivers.Dipole.locations (simpeg/electromagnetics/static/resistivity/receivers.py, line 313)]
signature: def locations(self):

M and N electrode locations

Returns
-------
list of 2 (n_loc, dim) np.ndarray
    M and N electrode locations.

[docstring: simpeg.electromagnetics.static.resistivity.receivers.Dipole.locations_m (simpeg/electromagnetics/static/resistivity/receivers.py, line 347)]
signature: def locations_m(self):

Locations of the M-electrodes

Returns
-------
(n, dim) numpy.ndarray
    Locations of the M-electrodes

[docstring: simpeg.electromagnetics.static.resistivity.receivers.Dipole.locations_n (simpeg/electromagnetics/static/resistivity/receivers.py, line 358)]
signature: def locations_n(self):

Locations of the N-electrodes

Returns
-------
(n, dim) numpy.ndarray
    Locations of the N-electrodes

[docstring: simpeg.electromagnetics.static.resistivity.receivers.Dipole.nD (simpeg/electromagnetics/static/resistivity/receivers.py, line 369)]
signature: def nD(self):

Number of data associate with the receiver(s).

Returns
-------
int
    Number of data associated with the receiver(s).

[docstring: simpeg.electromagnetics.static.resistivity.receivers.Dipole.getP (simpeg/electromagnetics/static/resistivity/receivers.py, line 379)]
signature: def getP(self, mesh, projected_grid, transpose=False):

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

transpose : bool, default = ``False``
    Return the transpose of the projection matrix

Returns
-------
scipy.sparse.csr_matrix
    P, the interpolation matrix

[docstring: simpeg.electromagnetics.static.resistivity.receivers.Pole (simpeg/electromagnetics/static/resistivity/receivers.py, line 427)]
signature: class Pole(BaseRx):

Pole receiver class

Parameters
----------
locations : (n_loc, dim) numpy.ndarray
    Receiver locations.
data_type : {"volt", "apparent_resistivity", "apparent_chargeability"}
    Data type.

[docstring: simpeg.electromagnetics.static.resistivity.receivers.Pole.nD (simpeg/electromagnetics/static/resistivity/receivers.py, line 451)]
signature: def nD(self):

Number of data associate with the receiver(s).

Returns
-------
int
    Number of data associated with the receiver(s).

[docstring: simpeg.electromagnetics.static.resistivity.receivers.Pole.getP (simpeg/electromagnetics/static/resistivity/receivers.py, line 461)]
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
