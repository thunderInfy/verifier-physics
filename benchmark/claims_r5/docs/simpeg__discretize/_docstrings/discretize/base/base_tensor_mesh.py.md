# Docstrings from discretize/base/base_tensor_mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.base.base_tensor_mesh (discretize/base/base_tensor_mesh.py, line 1)]
signature: module discretize.base.base_tensor_mesh

Base class for tensor-product style meshes.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh (discretize/base/base_tensor_mesh.py, line 24)]
signature: class BaseTensorMesh(BaseRegularMesh):

Base class for tensor-product style meshes.

This class contains properites and methods that are common to Cartesian
and cylindrical meshes. That is, meshes whose cell centers, nodes, faces
and edges can be constructed with tensor-products of vectors.

Do not use this class directly! Practical tensor meshes supported in
discretize will inherit this class; i.e. :class:`discretize.TensorMesh`
and :class:`~discretize.CylindricalMesh`. Inherit this class if you plan
to develop a new tensor-style mesh class (e.g. a spherical mesh).

Parameters
----------
h : (dim) iterable of int, numpy.ndarray, or tuple
    Defines the cell widths along each axis. The length of the iterable object is
    equal to the dimension of the mesh (1, 2 or 3). For a 3D mesh, the list would
    have the form *[hx, hy, hz]* .

    Along each axis, the user has 3 choices for defining the cells widths:

    - :class:`int` -> A unit interval is equally discretized into `N` cells.
    - :class:`numpy.ndarray` -> The widths are explicity given for each cell
    - the widths are defined as a :class:`list` of :class:`tuple` of the form *(dh, nc, [npad])*
      where *dh* is the cell width, *nc* is the number of cells, and *npad* (optional)
      is a padding factor denoting exponential increase/decrease in the cell width
      for each cell; e.g. *[(2., 10, -1.3), (2., 50), (2., 10, 1.3)]*

origin : (dim) iterable, default: 0
    Define the origin or 'anchor point' of the mesh; i.e. the bottom-left-frontmost
    corner. By default, the mesh is anchored such that its origin is at
    ``[0, 0, 0]``.

    For each dimension (x, y or z), The user may set the origin 2 ways:

    - a ``scalar`` which explicitly defines origin along that dimension.
    - **{'0', 'C', 'N'}** a :class:`str` specifying whether the zero coordinate along
      each axis is the first node location ('0'), in the center ('C') or the last
      node location ('N').

See Also
--------
utils.unpack_widths :
    The function used to expand a ``list`` or ``tuple`` to generate widths.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.h (discretize/base/base_tensor_mesh.py, line 117)]
signature: def h(self):

Cell widths along each axis direction.

The widths of the cells along each axis direction are returned
as a tuple of 1D arrays; e.g. (hx, hy, hz) for a 3D mesh.
The lengths of the 1D arrays in the tuple are given by
:py:attr:`~discretize.base.BaseRegularMesh.shape_cells`. Ordering
begins at the bottom southwest corner. These are the
cell widths used when creating the mesh.

Returns
-------
(dim) tuple of numpy.ndarray
    Cell widths along each axis direction. This depends on the mesh class:

    - :class:`~discretize.TensorMesh`: cell widths along the *x* , [*y* and *z* ] directions
    - :class:`~discretize.CylindricalMesh`: cell widths along the *r*, :math:`\phi` and *z* directions
    - :class:`~discretize.TreeMesh`: cells widths of the *underlying tensor mesh* along the *x* , *y* [and *z* ] directions

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.nodes_x (discretize/base/base_tensor_mesh.py, line 156)]
signature: def nodes_x(self):

Return x-coordinates of the nodes along the x-direction.

This property returns a vector containing the x-coordinate values of
the nodes along the x-direction. For instances of
:class:`~discretize.TensorMesh` or :class:`~discretize.CylindricalMesh`,
this is equivalent to the node positions which define the tensor along
the x-axis. For instances of :class:`~discretize.TreeMesh` however, this
property returns the x-coordinate values of the nodes along the x-direction
for the underlying tensor mesh.

Returns
-------
(n_nodes_x) numpy.ndarray of float
    A 1D array containing the x-coordinates of the nodes along
    the x-direction.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.nodes_y (discretize/base/base_tensor_mesh.py, line 177)]
signature: def nodes_y(self):

Return y-coordinates of the nodes along the y-direction.

For 2D and 3D meshes, this property returns a vector
containing the y-coordinate values of the nodes along the
y-direction. For instances of :class:`~discretize.TensorMesh` or
:class:`~discretize.CylindricalMesh`, this is equivalent to
the node positions which define the tensor along the y-axis.
For instances of :class:`~discretize.TreeMesh` however, this property
returns the y-coordinate values of the nodes along the y-direction
for the underlying tensor mesh.

Returns
-------
(n_nodes_y) numpy.ndarray of float or None
    A 1D array containing the y-coordinates of the nodes along
    the y-direction. Returns *None* for 1D meshes.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.nodes_z (discretize/base/base_tensor_mesh.py, line 199)]
signature: def nodes_z(self):

Return z-coordinates of the nodes along the z-direction.

For 3D meshes, this property returns a 1D vector
containing the z-coordinate values of the nodes along the
z-direction. For instances of :class:`~discretize.TensorMesh` or
:class:`~discretize.CylindricalMesh`, this is equivalent to
the node positions which define the tensor along the z-axis.
For instances of :class:`~discretize.TreeMesh` however, this property
returns the z-coordinate values of the nodes along the z-direction
for the underlying tensor mesh.

Returns
-------
(n_nodes_z) numpy.ndarray of float or None
    A 1D array containing the z-coordinates of the nodes along
    the z-direction. Returns *None* for 1D and 2D meshes.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.cell_centers_x (discretize/base/base_tensor_mesh.py, line 221)]
signature: def cell_centers_x(self):

Return x-coordinates of the cell centers along the x-direction.

For 1D, 2D and 3D meshes, this property returns a 1D vector
containing the x-coordinate values of the cell centers along the
x-direction. For instances of :class:`~discretize.TensorMesh` or
:class:`~discretize.CylindricalMesh`, this is equivalent to
the cell center positions which define the tensor along the x-axis.
For instances of :class:`~discretize.TreeMesh` however, this property
returns the x-coordinate values of the cell centers along the x-direction
for the underlying tensor mesh.

Returns
-------
(n_cells_x) numpy.ndarray of float
    A 1D array containing the x-coordinates of the cell centers along
    the x-direction.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.cell_centers_y (discretize/base/base_tensor_mesh.py, line 243)]
signature: def cell_centers_y(self):

Return y-coordinates of the cell centers along the y-direction.

For 2D and 3D meshes, this property returns a 1D vector
containing the y-coordinate values of the cell centers along the
y-direction. For instances of :class:`~discretize.TensorMesh` or
:class:`~discretize.CylindricalMesh`, this is equivalent to
the cell center positions which define the tensor along the y-axis.
For instances of :class:`~discretize.TreeMesh` however, this property
returns the y-coordinate values of the cell centers along the y-direction
for the underlying tensor mesh .

Returns
-------
(n_cells_y) numpy.ndarray of float or None
    A 1D array containing the y-coordinates of the cell centers along
    the y-direction. Returns *None* for 1D meshes.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.cell_centers_z (discretize/base/base_tensor_mesh.py, line 268)]
signature: def cell_centers_z(self):

Return z-coordinates of the cell centers along the z-direction.

For 3D meshes, this property returns a 1D vector
containing the z-coordinate values of the cell centers along the
z-direction. For instances of :class:`~discretize.TensorMesh` or
:class:`~discretize.CylindricalMesh`, this is equivalent to
the cell center positions which define the tensor along the z-axis.
For instances of :class:`~discretize.TreeMesh` however, this property
returns the z-coordinate values of the cell centers along the z-direction
for the underlying tensor mesh .

Returns
-------
(n_cells_z) numpy.ndarray of float or None
    A 1D array containing the z-coordinates of the cell centers along
    the z-direction. Returns *None* for 1D and 2D meshes.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.h_gridded (discretize/base/base_tensor_mesh.py, line 311)]
signature: def h_gridded(self):

Return dimensions of all mesh cells as staggered grid.

This property returns a numpy array of shape (n_cells, dim)
containing gridded x, (y and z) dimensions for all cells in the mesh.
The first row corresponds to the bottom-front-leftmost cell.
The cells are ordered along the x, then y, then z directions.

Returns
-------
(n_cells, dim) numpy.ndarray of float
    Dimensions of all mesh cells as staggered grid

Examples
--------
The following is a 1D example.

>>> from discretize import TensorMesh
>>> hx = np.ones(5)
>>> mesh_1D = TensorMesh([hx])
>>> mesh_1D.h_gridded
array([[1.],
       [1.],
       [1.],
       [1.],
       [1.]])

The following is a 3D example.

>>> hx, hy, hz = np.ones(2), 2*np.ones(2), 3*np.ones(2)
>>> mesh_3D = TensorMesh([hx, hy, hz])
>>> mesh_3D.h_gridded
array([[1., 2., 3.],
       [1., 2., 3.],
       [1., 2., 3.],
       [1., 2., 3.],
       [1., 2., 3.],
       [1., 2., 3.],
       [1., 2., 3.],
       [1., 2., 3.]])

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.faces_x (discretize/base/base_tensor_mesh.py, line 358)]
signature: def faces_x(self):

Gridded x-face locations.

This property returns a numpy array of shape (n_faces_x, dim)
containing gridded locations for all x-faces in the
mesh. The first row corresponds to the bottom-front-leftmost x-face.
The x-faces are ordered along the x, then y, then z directions.

Returns
-------
(n_faces_x, dim) numpy.ndarray of float
    Gridded x-face locations

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.faces_y (discretize/base/base_tensor_mesh.py, line 376)]
signature: def faces_y(self):

Gridded y-face locations.

This property returns a numpy array of shape (n_faces_y, dim)
containing gridded locations for all y-faces in the
mesh. The first row corresponds to the bottom-front-leftmost y-face.
The y-faces are ordered along the x, then y, then z directions.

Returns
-------
n_faces_y, dim) numpy.ndarray of float or None
    Gridded y-face locations for 2D and 3D mesh. Returns *None* for 1D meshes.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.faces_z (discretize/base/base_tensor_mesh.py, line 394)]
signature: def faces_z(self):

Gridded z-face locations.

This property returns a numpy array of shape (n_faces_z, dim)
containing gridded locations for all z-faces in the
mesh. The first row corresponds to the bottom-front-leftmost z-face.
The z-faces are ordered along the x, then y, then z directions.

Returns
-------
(n_faces_z, dim) numpy.ndarray of float or None
    Gridded z-face locations for 3D mesh. Returns *None* for 1D and 2D meshes.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.edges_x (discretize/base/base_tensor_mesh.py, line 469)]
signature: def edges_x(self):

Gridded x-edge locations.

This property returns a numpy array of shape (n_edges_x, dim)
containing gridded locations for all x-edges in the mesh.
The first row corresponds to the bottom-front-leftmost x-edge.
The x-edges are ordered along the x, then y, then z directions.

Returns
-------
(n_edges_x, dim) numpy.ndarray of float or None
    Gridded x-edge locations. Returns *None* if `shape_edges_x[0]` is 0.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.edges_y (discretize/base/base_tensor_mesh.py, line 487)]
signature: def edges_y(self):

Gridded y-edge locations.

This property returns a numpy array of shape (n_edges_y, dim)
containing gridded locations for all y-edges in the mesh.
The first row corresponds to the bottom-front-leftmost y-edge.
The y-edges are ordered along the x, then y, then z directions.

Returns
-------
(n_edges_y, dim) numpy.ndarray of float
    Gridded y-edge locations. Returns *None* for 1D meshes.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.edges_z (discretize/base/base_tensor_mesh.py, line 505)]
signature: def edges_z(self):

Gridded z-edge locations.

This property returns a numpy array of shape (n_edges_z, dim)
containing gridded locations for all z-edges in the mesh.
The first row corresponds to the bottom-front-leftmost z-edge.
The z-edges are ordered along the x, then y, then z directions.

Returns
-------
(n_edges_z, dim) numpy.ndarray of float
    Gridded z-edge locations. Returns *None* for 1D and 2D meshes.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.boundary_edges (discretize/base/base_tensor_mesh.py, line 536)]
signature: def boundary_edges(self):

Boundary edge locations.

This property returns the locations of the edges on
the boundary of the mesh as a numpy array. The shape
of the numpy array is the number of boundary edges by
the dimension of the mesh.

Returns
-------
(n_boundary_edges, dim) numpy.ndarray of float
    Boundary edge locations

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.get_tensor (discretize/base/base_tensor_mesh.py, line 567)]
signature: def get_tensor(self, key):

Return the base 1D arrays for a specified mesh tensor.

The cell-centers, nodes, x-faces, z-edges, etc... of a tensor mesh
can be constructed by applying tensor products to the set of base
1D arrays; i.e. (vx, vy, vz). These 1D arrays define the gridded
locations for the mesh tensor along each axis. For a given mesh tensor
(i.e. cell centers, nodes, x/y/z faces or x/y/z edges),
**get_tensor** returns a list containing the base 1D arrays.

Parameters
----------
key : str
    Specifies the tensor being returned. Please choose from::

        'CC', 'cell_centers' -> location of cell centers
        'N', 'nodes'         -> location of nodes
        'Fx', 'faces_x'      -> location of faces with an x normal
        'Fy', 'faces_y'      -> location of faces with an y normal
        'Fz', 'faces_z'      -> location of faces with an z normal
        'Ex', 'edges_x'      -> location of edges with an x tangent
        'Ey', 'edges_y'      -> location of edges with an y tangent
        'Ez', 'edges_z'      -> location of edges with an z tangent

Returns
-------
(dim) list of 1D numpy.ndarray
    list of base 1D arrays for the tensor.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.is_inside (discretize/base/base_tensor_mesh.py, line 638)]
signature: def is_inside(self, pts, location_type='nodes', **kwargs):

Determine which points lie within the mesh.

For an arbitrary set of points, **is_indside** returns a
boolean array identifying which points lie within the mesh.

Parameters
----------
pts : (n_pts, dim) numpy.ndarray
    Locations of input points. Must have same dimension as the mesh.
location_type : str, optional
    Use *N* to determine points lying within the cluster of mesh
    nodes. Use *CC* to determine points lying within the cluster
    of mesh cell centers.

Returns
-------
(n_pts) numpy.ndarray of bool
    Boolean array identifying points which lie within the mesh

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh._get_interpolation_matrix (discretize/base/base_tensor_mesh.py, line 684)]
signature: def _get_interpolation_matrix(self, loc, location_type='cell_centers', zeros_outside=False):

Produce an interpolation matrix.

Parameters
----------
loc : numpy.ndarray
    Location of points to interpolate to

location_type: str, optional
    What to interpolate

    location_type can be::

        'Ex', 'edges_x'           -> x-component of field defined on x edges
        'Ey', 'edges_y'           -> y-component of field defined on y edges
        'Ez', 'edges_z'           -> z-component of field defined on z edges
        'Fx', 'faces_x'           -> x-component of field defined on x faces
        'Fy', 'faces_y'           -> y-component of field defined on y faces
        'Fz', 'faces_z'           -> z-component of field defined on z faces
        'N', 'nodes'              -> scalar field defined on nodes
        'CC', 'cell_centers'      -> scalar field defined on cell centers
        'CCVx', 'cell_centers_x'  -> x-component of vector field defined on cell centers
        'CCVy', 'cell_centers_y'  -> y-component of vector field defined on cell centers
        'CCVz', 'cell_centers_z'  -> z-component of vector field defined on cell centers

Returns
-------
scipy.sparse.csr_matrix
    M, the interpolation matrix

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh._fastInnerProduct (discretize/base/base_tensor_mesh.py, line 792)]
signature: def _fastInnerProduct(self, projection_type, model=None, invert_model=False, invert_matrix=False):

Fast version of get_face_inner_product_deriv.

This does not handle the case of a full tensor property.

Parameters
----------
projection_type : str
    'edges' or 'faces'
model : numpy.ndarray
    material property (tensor properties are possible) at each cell center (nC, (1, 3, or 6))
invert_model : bool
    inverts the material property
invert_matrix : bool
    inverts the matrix

Returns
-------
(n_faces, n_faces) scipy.sparse.csr_matrix
    M, the inner product matrix

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh._fastInnerProductDeriv (discretize/base/base_tensor_mesh.py, line 865)]
signature: def _fastInnerProductDeriv(self, projection_type, model, invert_model=False, invert_matrix=False):

Faster function for inner product derivatives on tensor meshes.

Parameters
----------
projection_type : str
    'edges' or 'faces'
model : numpy.ndarray
    material property (tensor properties are possible) at each cell center (nC, (1, 3, or 6))
invert_model : bool
    inverts the material property
invert_matrix : bool
    inverts the matrix

Returns
-------
function
    dMdmu, the derivative of the inner product matrix

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.hx (discretize/base/base_tensor_mesh.py, line 992)]
signature: def hx(self):

Width of cells in the x direction.

`hx` will be removed in discretize 1.0.0, it is replaced by
`mesh.h[0]` to reduce namespace clutter.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.hy (discretize/base/base_tensor_mesh.py, line 1004)]
signature: def hy(self):

Width of cells in the y direction.

`hy` will be removed in discretize 1.0.0, it is replaced by
`mesh.h[1]` to reduce namespace clutter.

[docstring: discretize.base.base_tensor_mesh.BaseTensorMesh.hz (discretize/base/base_tensor_mesh.py, line 1016)]
signature: def hz(self):

Width of cells in the z direction.

`hz` will be removed in discretize 1.0.0, it is replaced by
`mesh.h[2]` to reduce namespace clutter.
