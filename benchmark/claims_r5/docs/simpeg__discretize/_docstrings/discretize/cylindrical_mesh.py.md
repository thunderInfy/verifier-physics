# Docstrings from discretize/cylindrical_mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.cylindrical_mesh (discretize/cylindrical_mesh.py, line 1)]
signature: module discretize.cylindrical_mesh

Module containing the cylindrical mesh implementation.

[docstring: discretize.cylindrical_mesh.CylindricalMesh (discretize/cylindrical_mesh.py, line 31)]
signature: class CylindricalMesh(InnerProducts, DiffOperators, BaseTensorMesh, BaseRectangularMesh, InterfaceMixins):

Class for cylindrical meshes.

``CylindricalMesh`` is a mesh class for problems with rotational symmetry.
It supports both cylindrically symmetric and 3D cylindrical meshes where the azimuthal
discretization is user-defined. In discretize, the coordinates for cylindrical
meshes are as follows:

- **x:** radial direction (:math:`r`)
- **y:** azimuthal direction (:math:`\phi`)
- **z:** vertical direction (:math:`z`)

Parameters
----------
h : (dim) iterable of int, numpy.ndarray, or tuple
    Defines the cell widths along each axis. The length of the iterable object is
    equal to the dimension of the mesh (1, 2 or 3). For a 3D mesh, the list would
    have the form *[hr, hphi, hz]* . Note that the sum of cell widths in the phi
    direction **must** equal :math:`2\pi`. You can also use a flat value of
    *hphi* = *1* to define a cylindrically symmetric mesh.

    Along each axis, the user has 3 choices for defining the cells widths:

    - :class:`int` -> A unit interval is equally discretized into `N` cells.
    - :class:`numpy.ndarray` -> The widths are explicity given for each cell
    - the widths are defined as a :class:`list` of :class:`tuple` of the form
      *(dh, nc, [npad])* where *dh* is the cell width, *nc* is the number of cells,
      and *npad* (optional)is a padding factor denoting exponential
      increase/decrease in the cell width or each cell; e.g.
      *[(2., 10, -1.3), (2., 50), (2., 10, 1.3)]*

origin : (dim) iterable, default: 0
    Define the origin or 'anchor point' of the mesh; i.e. the bottom-left-frontmost
    corner. By default, the mesh is anchored such that its origin is at
    ``[0, 0, 0]``.

    For each dimension (r, theta or z), The user may set the origin 2 ways:

    - a ``scalar`` which explicitly defines origin along that dimension.
    - **{'0', 'C', 'N'}** a :class:`str` specifying whether the zero coordinate
      along each axis is the first node location ('0'), in the center ('C') or the
      last node location ('N').

Examples
--------
To create a general 3D cylindrical mesh, we discretize along the radial,
azimuthal and vertical axis. For example:

>>> from discretize import CylindricalMesh
>>> import matplotlib.pyplot as plt
>>> import numpy as np

>>> ncr = 10  # number of mesh cells in r
>>> ncp = 8   # number of mesh cells in phi
>>> ncz = 15  # number of mesh cells in z
>>> dr = 15   # cell width r
>>> dz = 10   # cell width z

>>> hr = dr * np.ones(ncr)
>>> hp = (2 * np.pi / ncp) * np.ones(ncp)
>>> hz = dz * np.ones(ncz)
>>> mesh1 = CylindricalMesh([hr, hp, hz])

>>> mesh1.plot_grid()
>>> plt.show()

For a cylindrically symmetric mesh, the disretization along the
azimuthal direction is set with a flag of *1*. This reduces the
size of numerical systems given that the derivative along the
azimuthal direction is 0. For example:

>>> ncr = 10      # number of mesh cells in r
>>> ncz = 15      # number of mesh cells in z
>>> dr = 15       # cell width r
>>> dz = 10       # cell width z
>>> npad_r = 4    # number of padding cells in r
>>> npad_z = 4    # number of padding cells in z
>>> exp_r = 1.25  # expansion rate of padding cells in r
>>> exp_z = 1.25  # expansion rate of padding cells in z

A value of 1 is used to define the discretization in phi for this case.

>>> hr = [(dr, ncr), (dr, npad_r, exp_r)]
>>> hz = [(dz, npad_z, -exp_z), (dz, ncz), (dz, npad_z, exp_z)]
>>> mesh2 = CylindricalMesh([hr, 1, hz])

>>> mesh2.plot_grid()
>>> plt.show()

[docstring: discretize.cylindrical_mesh.CylindricalMesh.cartesian_origin (discretize/cylindrical_mesh.py, line 151)]
signature: def cartesian_origin(self):

Cartesian origin of the mesh.

Returns the origin or 'anchor point' of the cylindrical mesh
in Cartesian coordinates; i.e. [x0, y0, z0]. For cylindrical
meshes, the origin is the bottom of the z-axis which defines
the mesh's rotational symmetry.

Returns
-------
(dim) numpy.ndarray
    The Cartesian origin (or anchor point) of the mesh

[docstring: discretize.cylindrical_mesh.CylindricalMesh.is_wrapped (discretize/cylindrical_mesh.py, line 178)]
signature: def is_wrapped(self):

Whether the mesh discretizes the full azimuthal space.

Returns
-------
bool

[docstring: discretize.cylindrical_mesh.CylindricalMesh.is_symmetric (discretize/cylindrical_mesh.py, line 188)]
signature: def is_symmetric(self):

Validate whether mesh is symmetric.

Symmetric cylindrical meshes have useful mathematical
properties that allow us to reduce the computational cost
of solving radially symmetric 3D problems.
When constructing cylindrical meshes in discretize, we almost
always use a flag of *1* when defining the discretization in
the azimuthal direction. By doing so, we define a mesh that is
symmetric. In this case, the *is_symmetric* returns a value of
*True* . If the discretization in the azimuthal direction was
defined explicitly, the mesh would not be symmetric and
*is_symmetric* would return a value of *False* .

Returns
-------
bool
    *True* if the mesh is symmetric, *False* otherwise

[docstring: discretize.cylindrical_mesh.CylindricalMesh.includes_zero (discretize/cylindrical_mesh.py, line 210)]
signature: def includes_zero(self):

Whether the radial dimension starts at 0.

Returns
-------
bool

[docstring: discretize.cylindrical_mesh.CylindricalMesh.shape_nodes (discretize/cylindrical_mesh.py, line 220)]
signature: def shape_nodes(self):

Return the number of nodes along each axis.

This property returns a tuple containing the number of nodes along
the :math:`x` (radial), :math:`y` (azimuthal) and :math:`z` (vertical)
directions, respectively.
In the case where the mesh is symmetric, the number of nodes
defining the discretization in the azimuthal direction is *0* ;
see :py:attr:`~.CylindricalMesh.is_symmetric`.

Returns
-------
(dim) tuple of int
    Number of nodes in the :math:`x` (radial),
    :math:`y` (azimuthal) and :math:`z` (vertical) directions, respectively.

[docstring: discretize.cylindrical_mesh.CylindricalMesh.n_nodes (discretize/cylindrical_mesh.py, line 257)]
signature: def n_nodes(self):

Return total number of mesh nodes.

For non-symmetric cylindrical meshes, this property returns
the total number of nodes. For symmetric meshes, this property
returns a value of 0; see :py:attr:`~.CylindricalMesh.is_symmetric`.
The symmetric mesh case is unique because the azimuthal position
of the nodes is undefined.

Returns
-------
int
    Total number of nodes for non-symmetric meshes, 0 for symmetric meshes

[docstring: discretize.cylindrical_mesh.CylindricalMesh._shape_total_faces_x (discretize/cylindrical_mesh.py, line 284)]
signature: def _shape_total_faces_x(self):

Vector number of total Fx (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._n_total_faces_x (discretize/cylindrical_mesh.py, line 289)]
signature: def _n_total_faces_x(self):

Number of total Fx (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._n_hanging_faces_x (discretize/cylindrical_mesh.py, line 294)]
signature: def _n_hanging_faces_x(self):

Number of hanging Fx.

[docstring: discretize.cylindrical_mesh.CylindricalMesh.shape_faces_x (discretize/cylindrical_mesh.py, line 302)]
signature: def shape_faces_x(self):

Number of x-faces along each axis direction.

This property returns the number of x-faces along the
:math:`x` (radial), :math:`y` (azimuthal) and :math:`z` (vertical)
directions, respectively. Note that for symmetric meshes, the number of x-faces along
the azimuthal direction is 1; see :py:attr:`~.CylindricalMesh.is_symmetric`.

Returns
-------
(dim) tuple of int
    Number of x-faces along the :math:`x` (radial),
    :math:`y` (azimuthal) and :math:`z` (vertical) directions, respectively.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._shape_total_faces_y (discretize/cylindrical_mesh.py, line 322)]
signature: def _shape_total_faces_y(self):

Vector number of total Fy (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._n_total_faces_y (discretize/cylindrical_mesh.py, line 328)]
signature: def _n_total_faces_y(self):

Number of total Fy (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._n_hanging_faces_y (discretize/cylindrical_mesh.py, line 333)]
signature: def _n_hanging_faces_y(self):

Number of hanging y-faces.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._shape_total_faces_z (discretize/cylindrical_mesh.py, line 341)]
signature: def _shape_total_faces_z(self):

Vector number of total Fz (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._n_total_faces_z (discretize/cylindrical_mesh.py, line 346)]
signature: def _n_total_faces_z(self):

Number of total Fz (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._n_hanging_faces_z (discretize/cylindrical_mesh.py, line 351)]
signature: def _n_hanging_faces_z(self):

Number of hanging Fz.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._shape_total_edges_x (discretize/cylindrical_mesh.py, line 356)]
signature: def _shape_total_edges_x(self):

Vector number of total Ex (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._n_total_edges_x (discretize/cylindrical_mesh.py, line 361)]
signature: def _n_total_edges_x(self):

Number of total Ex (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._shape_total_edges_y (discretize/cylindrical_mesh.py, line 366)]
signature: def _shape_total_edges_y(self):

Vector number of total Ey (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._n_total_edges_y (discretize/cylindrical_mesh.py, line 372)]
signature: def _n_total_edges_y(self):

Number of total Ey (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.shape_edges_y (discretize/cylindrical_mesh.py, line 377)]
signature: def shape_edges_y(self):

Number of y-edges along each axis direction.

This property returns the number of y-edges along the
:math:`x` (radial), :math:`y` (azimuthal) and :math:`z` (vertical)
directions, respectively. Note that for symmetric meshes, the number of y-edges along
the azimuthal direction is 1; see :py:attr:`~.CylindricalMesh.is_symmetric`.

Returns
-------
(dim) tuple of int
    Number of y-edges along the :math:`x` (radial),
    :math:`y` (azimuthal) and :math:`z` (vertical) directions, respectively.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._shape_total_edges_z (discretize/cylindrical_mesh.py, line 397)]
signature: def _shape_total_edges_z(self):

Vector number of total Ez (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._n_total_edges_z (discretize/cylindrical_mesh.py, line 402)]
signature: def _n_total_edges_z(self):

Number of total Ez (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.shape_edges_z (discretize/cylindrical_mesh.py, line 407)]
signature: def shape_edges_z(self):

Number of z-edges along each axis direction.

This property returns the number of z-edges along the
:math:`x` (radial), :math:`y` (azimuthal) and :math:`z` (vertical)
directions, respectively. Note that for symmetric meshes, the number of z-edges along
the azimuthal direction is 0; see :py:attr:`~.CylindricalMesh.is_symmetric`.
The symmetric mesh case is unique because the azimuthal position
of the z-edges is undefined.

Returns
-------
(dim) tuple of int
    Number of z-edges along the :math:`x` (radial),
    :math:`y` (azimuthal) and :math:`z` (vertical) direction, respectively.

[docstring: discretize.cylindrical_mesh.CylindricalMesh.n_edges_z (discretize/cylindrical_mesh.py, line 426)]
signature: def n_edges_z(self):

Total number of z-edges in the mesh.

This property returns the total number of z-edges for
non-symmetric cyindrical meshes; see :py:attr:`~.CylindricalMesh.is_symmetric`.
If the mesh is symmetric, the property returns *0* because the azimuthal
position of the z-edges is undefined.

Returns
-------
int
    Number of z-edges for non-symmetric meshes and *0* for symmetric meshes

[docstring: discretize.cylindrical_mesh.CylindricalMesh.cell_centers_x (discretize/cylindrical_mesh.py, line 451)]
signature: def cell_centers_x(self):

Return the x-positions of cell centers along the x-direction.

This property returns a 1D vector containing the x-position values
of the cell centers along the x-direction (radial). The length of the vector
is equal to the number of cells in the x-direction.

Returns
-------
(n_cells_x) numpy.ndarray
    x-positions of cell centers along the x-direction

[docstring: discretize.cylindrical_mesh.CylindricalMesh.cell_centers_y (discretize/cylindrical_mesh.py, line 471)]
signature: def cell_centers_y(self):

Return the y-positions of cell centers along the y-direction (azimuthal).

This property returns a 1D vector containing the y-position values
of the cell centers along the y-direction (azimuthal). The length of the vector
is equal to the number of cells in the y-direction. If the mesh is symmetric,
this property returns a numpy array with a single entry of *0* ;
indicating all cell-centers have a y-position of 0.
see :py:attr:`~.CylindricalMesh.is_symmetric`.

Returns
-------
(n_cells_y) numpy.ndarray
    y-positions of cell centers along the y-direction

[docstring: discretize.cylindrical_mesh.CylindricalMesh.nodes_x (discretize/cylindrical_mesh.py, line 492)]
signature: def nodes_x(self):

Return the x-positions of nodes along the x-direction (radial).

This property returns a 1D vector containing the x-position values
of the nodes along the x-direction (radial). The length of the vector
is equal to the number of nodes in the x-direction.

Returns
-------
(n_nodes_x) numpy.ndarray
    x-positions of nodes along the x-direction

[docstring: discretize.cylindrical_mesh.CylindricalMesh._nodes_y_full (discretize/cylindrical_mesh.py, line 510)]
signature: def _nodes_y_full(self):

Full nodal y vector (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.nodes_y (discretize/cylindrical_mesh.py, line 517)]
signature: def nodes_y(self):

Return the y-positions of nodes along the y-direction (azimuthal).

This property returns a 1D vector containing the y-position values
of the nodes along the y-direction (azimuthal). If the mesh is symmetric,
this property returns a numpy array with a single entry of *0* ;
indicating all nodes have a y-position of 0. See :py:attr:`~.CylindricalMesh.is_symmetric`.

Returns
-------
(n_nodes_y) numpy.ndarray
    y-positions of nodes along the y-direction

[docstring: discretize.cylindrical_mesh.CylindricalMesh._edge_x_lengths_full (discretize/cylindrical_mesh.py, line 535)]
signature: def _edge_x_lengths_full(self):

Full x-edge lengths (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.edge_x_lengths (discretize/cylindrical_mesh.py, line 541)]
signature: def edge_x_lengths(self):

Lengths of each x edge for the entire mesh.

If the mesh is not symmetric, this property returns a 1D vector
containing the lengths of all x-edges in the mesh. If the mesh
is symmetric, this property returns an empty numpy array since
there are no x-edges;
see :py:attr:`~CylindricalMesh.is_symmetric`.

Returns
-------
(n_edges_x) numpy.ndarray
    A 1D array containing the x-edge lengths for the entire mesh

[docstring: discretize.cylindrical_mesh.CylindricalMesh._edge_y_lengths_full (discretize/cylindrical_mesh.py, line 560)]
signature: def _edge_y_lengths_full(self):

Full vector of y-edge lengths (prior to deflating).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.edge_y_lengths (discretize/cylindrical_mesh.py, line 569)]
signature: def edge_y_lengths(self):

Arc-lengths of each y-edge for the entire mesh.

This property returns a 1D vector containing the arc-lengths
of all y-edges in the mesh. For a single y-edge at radial location
:math:`r` with azimuthal width :math:`\\Delta \\phi`, the arc-length
is given by:

.. math::
    \Delta y = r \Delta \phi

Returns
-------
(n_edges_y) numpy.ndarray
    A 1D array containing the y-edge arc-lengths for the entire mesh

[docstring: discretize.cylindrical_mesh.CylindricalMesh._edge_z_lengths_full (discretize/cylindrical_mesh.py, line 595)]
signature: def _edge_z_lengths_full(self):

Full z-edge lengths (prior to deflation).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.edge_z_lengths (discretize/cylindrical_mesh.py, line 601)]
signature: def edge_z_lengths(self):

Lengths of each z-edges for the entire mesh.

If the mesh is not symmetric, this property returns a 1D vector
containing the lengths of all z-edges in the mesh. If the mesh
is symmetric, this property returns an empty numpy array
since there are no z-edges; see :py:attr:`~CylindricalMesh.is_symmetric`.

Returns
-------
(n_edges_z) numpy.ndarray
    A 1D array containing the z-edge lengths for the entire mesh

[docstring: discretize.cylindrical_mesh.CylindricalMesh._edge_lengths_full (discretize/cylindrical_mesh.py, line 619)]
signature: def _edge_lengths_full(self):

Full edge lengths [r-edges, theta-edges z-edges] (prior to deflation).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.edge_lengths (discretize/cylindrical_mesh.py, line 631)]
signature: def edge_lengths(self):

Lengths of all mesh edges.

This property returns a 1D vector containing the lengths
of all edges in the mesh organized by x-edges, y-edges, then z-edges;
i.e. radial, azimuthal, then vertical. However if the mesh
is symmetric, there are no x or z-edges and calling the property
returns the y-edge lengths; see :py:attr:`~CylindricalMesh.is_symmetric`.
Note that y-edge lengths take curvature into account; see
:py:attr:`~.CylindricalMesh.edge_y_lengths`.

Returns
-------
(n_edges) numpy.ndarray
    Edge lengths of all mesh edges organized x (radial), y (azimuthal), then z (vertical)

[docstring: discretize.cylindrical_mesh.CylindricalMesh._face_x_areas_full (discretize/cylindrical_mesh.py, line 653)]
signature: def _face_x_areas_full(self):

Areas of x-faces prior to deflation.

[docstring: discretize.cylindrical_mesh.CylindricalMesh.face_x_areas (discretize/cylindrical_mesh.py, line 660)]
signature: def face_x_areas(self):

Areas of each x-face for the entire mesh.

This property returns a 1D vector containing the areas of the
x-faces of the mesh. The surface area takes into account curvature.
For a single x-face at radial location
:math:`r` with azimuthal width :math:`\Delta \phi` and vertical
width :math:`h_z`, the area is given by:

.. math::
    A_x = r \Delta \phi h_z

Returns
-------
(n_faces_x) numpy.ndarray
    A 1D array containing the x-face areas for the entire mesh

[docstring: discretize.cylindrical_mesh.CylindricalMesh._face_y_areas_full (discretize/cylindrical_mesh.py, line 685)]
signature: def _face_y_areas_full(self):

Area of y-faces (Azimuthal faces), prior to deflation.

[docstring: discretize.cylindrical_mesh.CylindricalMesh.face_y_areas (discretize/cylindrical_mesh.py, line 692)]
signature: def face_y_areas(self):

Areas of each y-face for the entire mesh.

This property returns a 1D vector containing the areas of the
y-faces of the mesh. For a single y-face with edge lengths
:math:`h_x` and :math:`h_z`, the area is given by:

.. math::
    A_y = h_x h_z

*Note that for symmetric meshes* , there are no y-faces and calling
this property will return an error.

Returns
-------
(n_faces_y) numpy.ndarray
    A 1D array containing the y-face areas in the case of non-symmetric meshes.
    Returns an error for symmetric meshes.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._face_z_areas_full (discretize/cylindrical_mesh.py, line 718)]
signature: def _face_z_areas_full(self):

Area of z-faces prior to deflation.

[docstring: discretize.cylindrical_mesh.CylindricalMesh.face_z_areas (discretize/cylindrical_mesh.py, line 734)]
signature: def face_z_areas(self):

Areas of each z-face for the entire mesh.

This property returns a 1D vector containing the areas of the
z-faces of the mesh. The surface area takes into account curvature.
For a single z-face at between :math:`r_1` and :math:`r_2`
with azimuthal width :math:`\Delta \phi`, the area is given by:

.. math::
    A_z = \frac{\Delta \phi}{2} (r_2^2 - r_1^2)

Returns
-------
(n_faces_z) numpy.ndarray
    A 1D array containing the z-face areas for the entire mesh

[docstring: discretize.cylindrical_mesh.CylindricalMesh._face_areas_full (discretize/cylindrical_mesh.py, line 758)]
signature: def _face_areas_full(self):

Area of all faces (prior to deflation).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.face_areas (discretize/cylindrical_mesh.py, line 765)]
signature: def face_areas(self):

Face areas for the entire mesh.

This property returns a 1D vector containing the areas of all
mesh faces organized by x-faces, y-faces, then z-faces;
i.e. faces normal to the radial, azimuthal, then vertical direction.
Note that for symmetric meshes, there are no y-faces and calling the
property will return only the x and z-faces. To see how the face
areas corresponding to each component are computed, see
:py:attr:`~.CylindricalMesh.face_x_areas`,
:py:attr:`~.CylindricalMesh.face_y_areas` and
:py:attr:`~.CylindricalMesh.face_z_areas`.

Returns
-------
(n_faces) numpy.ndarray
    Areas of all faces in the mesh

[docstring: discretize.cylindrical_mesh.CylindricalMesh.cell_volumes (discretize/cylindrical_mesh.py, line 790)]
signature: def cell_volumes(self):

Volumes of all mesh cells.

This property returns a 1D vector containing the volumes of
all cells in the mesh. When computing the volume of each cell,
we take into account curvature. Thus a cell lying within
radial distance :math:`r_1` and :math:`r_2`, with height
:math:`h_z` and with azimuthal width :math:`\Delta \phi`,
the volume is given by:

.. math::
    V = \frac{\Delta \phi \, h_z}{2} (r_2^2 - r_1^2)

Returns
-------
(n_cells numpy.ndarray
    Volumes of all mesh cells

[docstring: discretize.cylindrical_mesh.CylindricalMesh._ishanging_faces_x (discretize/cylindrical_mesh.py, line 823)]
signature: def _ishanging_faces_x(self):

Boolean vector indicating if an x-face is hanging or not.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._hanging_faces_x (discretize/cylindrical_mesh.py, line 833)]
signature: def _hanging_faces_x(self):

Hanging x-faces dictionary mapping.

Dictionary of the indices of the hanging x-faces (keys) and a list
of indices that the eliminated faces map to (if applicable)

[docstring: discretize.cylindrical_mesh.CylindricalMesh._ishanging_faces_y (discretize/cylindrical_mesh.py, line 850)]
signature: def _ishanging_faces_y(self):

Boolean vector indicating if a y-face is hanging or not.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._hanging_faces_y (discretize/cylindrical_mesh.py, line 860)]
signature: def _hanging_faces_y(self):

Hanging y-faces dictionary mapping.

Dictionary of the indices of the hanging y-faces (keys) and a list
of indices that the eliminated faces map to (if applicable).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._ishanging_faces_z (discretize/cylindrical_mesh.py, line 878)]
signature: def _ishanging_faces_z(self):

Boolean vector indicating if a z-face is hanging or not.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._hanging_faces_z (discretize/cylindrical_mesh.py, line 885)]
signature: def _hanging_faces_z(self):

Hanging z-faces dictionary mapping.

Dictionary of the indices of the hanging z-faces (keys) and a list
of indices that the eliminated faces map to (if applicable).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._ishanging_edges_x (discretize/cylindrical_mesh.py, line 894)]
signature: def _ishanging_edges_x(self):

Boolean vector indicating if a x-edge is hanging or not.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._hanging_edges_x (discretize/cylindrical_mesh.py, line 904)]
signature: def _hanging_edges_x(self):

Hanging x-edges dictionary mapping.

Dictionary of the indices of the hanging x-edges (keys) and a list
of indices that the eliminated faces map to (if applicable).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._ishanging_edges_y (discretize/cylindrical_mesh.py, line 922)]
signature: def _ishanging_edges_y(self):

Boolean vector indicating if a y-edge is hanging or not.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._hanging_edges_y (discretize/cylindrical_mesh.py, line 932)]
signature: def _hanging_edges_y(self):

Hanging y-edges dictionary mapping.

Dictionary of the indices of the hanging y-edges (keys) and a list
of indices that the eliminated faces map to (if applicable).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._ishanging_edges_z (discretize/cylindrical_mesh.py, line 960)]
signature: def _ishanging_edges_z(self):

Boolean vector indicating if a z-edge is hanging or not.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._hanging_edges_z (discretize/cylindrical_mesh.py, line 983)]
signature: def _hanging_edges_z(self):

Hanging z-edges dictionary mapping.

Dictionary of the indices of the hanging z-edges (keys) and a list
of indices that the eliminated faces map to (if applicable).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._ishanging_nodes (discretize/cylindrical_mesh.py, line 1010)]
signature: def _ishanging_nodes(self):

Boolean vector indicating if a node is hanging or not.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._hanging_nodes (discretize/cylindrical_mesh.py, line 1028)]
signature: def _hanging_nodes(self):

Hanging nodes dictionary mapping.

Dictionary of the indices of the hanging nodes (keys) and a list
of indices that the eliminated nodes map to (if applicable).

[docstring: discretize.cylindrical_mesh.CylindricalMesh._nodes_full (discretize/cylindrical_mesh.py, line 1060)]
signature: def _nodes_full(self):

Full Nodal grid (including hanging nodes).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.nodes (discretize/cylindrical_mesh.py, line 1065)]
signature: def nodes(self):

Gridded node locations.

This property outputs a numpy array containing the gridded
locations of all mesh nodes in cylindrical ccordinates;
i.e. :math:`(r, \phi, z)`. Note that for symmetric meshes, the azimuthal
position of all nodes is set to :math:`\phi = 0`.

Returns
-------
(n_nodes, dim) numpy.ndarray
    gridded node locations

[docstring: discretize.cylindrical_mesh.CylindricalMesh._faces_x_full (discretize/cylindrical_mesh.py, line 1085)]
signature: def _faces_x_full(self):

Full Fx grid (including hanging faces).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.faces_x (discretize/cylindrical_mesh.py, line 1090)]
signature: def faces_x(self):

Gridded x-face (radial face) locations.

This property outputs a numpy array containing the gridded
locations of all x-faces (radial faces) in cylindrical coordinates;
i.e. the :math:`(r, \phi, z)` position of the center of each face.
The shape of the array is (n_faces_x, 3). Note that for symmetric meshes,
the azimuthal position of all x-faces is set to :math:`\phi = 0`.

Returns
-------
(n_faces_x, dim) numpy.ndarray
    gridded x-face (radial face) locations

[docstring: discretize.cylindrical_mesh.CylindricalMesh._edges_y_full (discretize/cylindrical_mesh.py, line 1112)]
signature: def _edges_y_full(self):

Full grid of y-edges (including eliminated edges).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.edges_y (discretize/cylindrical_mesh.py, line 1117)]
signature: def edges_y(self):

Gridded y-edge (azimuthal edge) locations.

This property outputs a numpy array containing the gridded
locations of all y-edges (azimuthal edges) in cylindrical coordinates;
i.e. the :math:`(r, \phi, z)` position of the middle of each y-edge.
The shape of the array is (n_edges_y, 3). Note that for symmetric meshes,
the azimuthal position of all y-edges is set to :math:`\phi = 0`.

Returns
-------
(n_edges_y, dim) numpy.ndarray
    gridded y-edge (azimuthal edge) locations

[docstring: discretize.cylindrical_mesh.CylindricalMesh._edges_z_full (discretize/cylindrical_mesh.py, line 1139)]
signature: def _edges_z_full(self):

Full z-edge grid (including hanging edges).

[docstring: discretize.cylindrical_mesh.CylindricalMesh.edges_z (discretize/cylindrical_mesh.py, line 1144)]
signature: def edges_z(self):

Gridded z-edge (vertical edge) locations.

This property outputs a numpy array containing the gridded
locations of all z-edges (vertical edges) in cylindrical coordinates;
i.e. the :math:`(r, \phi, z)` position of the middle of each z-edge.
The shape of the array is (n_edges_z, 3). In the case of symmetric
meshes, there are no z-edges and this property returns *None*.

Returns
-------
(n_edges_z, dim) numpy.ndarray or None
    gridded z-edge (vertical edge) locations. Returns *None* for symmetric meshes.

[docstring: discretize.cylindrical_mesh.CylindricalMesh._deflation_matrix (discretize/cylindrical_mesh.py, line 1693)]
signature: def _deflation_matrix(self, location, as_ones=False):

Construct the deflation matrix.

Construct the deflation matrix to remove hanging edges / faces / nodes
from the operators.

[docstring: discretize.cylindrical_mesh.CylindricalMesh.get_interpolation_matrix (discretize/cylindrical_mesh.py, line 1766)]
signature: def get_interpolation_matrix(self, loc, location_type='cell_centers', zeros_outside=False, **kwargs):

Construct interpolation matrix from mesh.

This method allows the user to construct a sparse linear-interpolation
matrix which interpolates discrete quantities from mesh centers, nodes,
edges or faces to an arbitrary set of locations in 3D space.
Locations are defined in cylindrical coordinates; i.e. :math:`(r, \phi, z)`.

Parameters
----------
loc : (n_pts, dim) numpy.ndarray
    Location of points to interpolate to in cylindrical coordinates ; i.e.
    :math:`(r, \phi, z)`
location_type : str
    What discrete quantity on the mesh you are interpolating from. Options are:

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

zeros_outside : bool
    If *False* , nearest neighbour is used to compute the value for
    locations outside the mesh. If *True* , values outside the mesh
    will be equal to zero.

Returns
-------
(n_pts, n_loc_type) scipy.sparse.csr_matrix
    The interpolation matrix

[docstring: discretize.cylindrical_mesh.CylindricalMesh.cartesian_grid (discretize/cylindrical_mesh.py, line 2022)]
signature: def cartesian_grid(self, location_type='cell_centers', theta_shift=None, **kwargs):

Return the specified grid in cartesian coordinates.

Takes a grid location ('CC', 'N', 'Ex', 'Ey', 'Ez', 'Fx', 'Fy', 'Fz')
and returns that grid in cartesian coordinates

Parameters
----------
location_type : {'CC', 'N', 'Ex', 'Ey', 'Ez', 'Fx', 'Fy', 'Fz'}
    grid location
theta_shift : float, optional
    shift for theta

Returns
-------
(n_items, dim) numpy.ndarray
    cartesian coordinates for the cylindrical grid

[docstring: discretize.cylindrical_mesh.CylindricalMesh.get_interpolation_matrix_cartesian_mesh (discretize/cylindrical_mesh.py, line 2053)]
signature: def get_interpolation_matrix_cartesian_mesh(self, Mrect, location_type='cell_centers', location_type_to=None, **kwargs):

Construct projection matrix from ``CylindricalMesh`` to other mesh.

This method is used to construct a sparse linear interpolation matrix from gridded
locations on the cylindrical mesh to gridded locations on a different mesh
type. That is, an interpolation from the centers, nodes, faces or edges of the
cylindrical mesh to the centers, nodes, faces or edges of another mesh.
This method is generally used to interpolate from cylindrical meshes to meshes
defined in Cartesian coordinates; e.g. :class:`~discretize.TensorMesh`,
:class:`~discretize.TreeMesh` or :class:`~discretize.CurvilinearMesh`.

Parameters
----------
Mrect : discretize.base.BaseMesh
    the mesh we are interpolating onto
location_type : {'CC', 'N', 'Ex', 'Ey', 'Ez', 'Fx', 'Fy', 'Fz'}
    gridded locations of the cylindrical mesh.
location_type_to : {None, 'CC', 'N', 'Ex', 'Ey', 'Ez', 'Fx', 'Fy', 'Fz'}
    gridded locations being interpolated to on the other mesh.
    If *None*, this method will use the same type as *location_type*.

Returns
-------
scipy.sparse.csr_matrix
    interpolation matrix from gridded locations on cylindrical mesh to gridded locations
    on another mesh

[docstring: discretize.cylindrical_mesh.CylMesh (discretize/cylindrical_mesh.py, line 2209)]
signature: class CylMesh(CylindricalMesh):

Deprecated calling of `discretize.CylindricalMesh`.
