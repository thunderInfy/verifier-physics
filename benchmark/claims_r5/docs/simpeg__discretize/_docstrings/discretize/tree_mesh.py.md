# Docstrings from discretize/tree_mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.tree_mesh (discretize/tree_mesh.py, line 1)]
signature: module discretize.tree_mesh

Module containing the TreeMesh implementation.

[docstring: discretize.tree_mesh.TreeMesh (discretize/tree_mesh.py, line 107)]
signature: class TreeMesh(_TreeMesh, InnerProducts, DiffOperators, BaseTensorMesh, TreeMeshIO, InterfaceMixins):

Class for QuadTree (2D) and OcTree (3D) meshes.

Tree meshes are numerical grids where the dimensions of each cell are powers of 2
larger than some base cell dimension. Unlike the :class:`~discretize.TensorMesh`
class, gridded locations and numerical operators for instances of ``TreeMesh``
cannot be simply constructed using tensor products. Furthermore, each cell
is an instance of :class:`~discretize.tree_mesh.TreeCell` .

Each cell of a `TreeMesh` has a certain level associated with it which describes its
height in the structure of the tree. The tree mesh is refined by specifying what
level you want in a given location. They start at level 0, defining the largest
possible cell on the mesh, and go to a level of `max_level` describing the
finest possible cell on the mesh. TreeMesh` contains several refinement functions
used to design the mesh, starting with a general purpose refinement function, along
with several faster specialized refinement functions based on fundamental geometric
entities:

- `refine` -> The general purpose refinement function supporting arbitrary defined functions
- `insert_cells`
- `refine_ball`
- `refine_line`
- `refine_triangle`
- `refine_box`
- `refine_tetrahedron`
- `refine_vertical_trianglular_prism`
- `refine_bounding_box`
- `refine_points`
- `refine_surface`

Like array indexing in python, you can also supply negative indices as a level
arguments to these functions to index levels in a reveresed order (i.e. -1 is
equivalent to `max_level`).

Parameters
----------
h : (dim) iterable of int, numpy.ndarray, or tuple
    Defines the cell widths of the *underlying tensor mesh* along each axis. The
    length of the iterable object is equal to the dimension of the mesh (2 or 3).
    For a 3D mesh, the list would have the form *[hx, hy, hz]*. The number of cells
    along each axis **must be a power of 2** .

    Along each axis, the user has 3 choices for defining the cells widths for the
    underlying tensor mesh:

    - :class:`int` -> A unit interval is equally discretized into `N` cells.
    - :class:`numpy.ndarray` -> The widths are explicity given for each cell
    - the widths are defined as a :class:`list` of :class:`tuple` of the form *(dh, nc, [npad])*
      where *dh* is the cell width, *nc* is the number of cells, and *npad* (optional)
      is a padding factor denoting exponential increase/decrease in the cell width
      for each cell; e.g. *[(2., 10, -1.3), (2., 50), (2., 10, 1.3)]*

origin : (dim) iterable, default: 0
    Define the origin or 'anchor point' of the mesh; i.e. the bottom-left-frontmost
    corner. By default, the mesh is anchored such that its origin is at [0, 0, 0].

    For each dimension (x, y or z), The user may set the origin 2 ways:

    - a ``scalar`` which explicitly defines origin along that dimension.
    - **{'0', 'C', 'N'}** a :class:`str` specifying whether the zero coordinate along
      each axis is the first node location ('0'), in the center ('C') or the last
      node location ('N') (see Examples).

diagonal_balance : bool, optional
    Whether to balance cells along the diagonal of the tree during construction.
    This will affect all calls to refine the tree.

Examples
--------
Here we generate a basic 2D tree mesh.

>>> from discretize import TreeMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt

Define base mesh (domain and finest discretization),

>>> dh = 5    # minimum cell width (base mesh cell width)
>>> nbc = 64  # number of base mesh cells
>>> h = dh * np.ones(nbc)
>>> mesh = TreeMesh([h, h])

Define corner points for a rectangular box, and subdived the mesh within the box
to the maximum refinement level.

>>> x0s = [120.0, 80.0]
>>> x1s = [240.0, 160.0]
>>> levels = [mesh.max_level]
>>> mesh.refine_box(x0s, x1s, levels)

>>> mesh.plot_grid()
>>> plt.show()

[docstring: discretize.tree_mesh.TreeMesh.__repr__ (discretize/tree_mesh.py, line 273)]
signature: def __repr__(self):

Plain text representation.

[docstring: discretize.tree_mesh.TreeMesh._repr_html_ (discretize/tree_mesh.py, line 325)]
signature: def _repr_html_(self):

HTML representation.

[docstring: discretize.tree_mesh.TreeMesh.refine_bounding_box (discretize/tree_mesh.py, line 444)]
signature: def refine_bounding_box(self, points, level=-1, padding_cells_by_level=None, finalize=True, diagonal_balance=None):

Refine within a bounding box based on the maximum and minimum extent of scattered points.

This function refines the tree mesh based on the bounding box defined by the
maximum and minimum extent of the scattered input `points`. It will refine
the tree mesh for each level given.

It also optionally pads the bounding box at each level based on the number of
padding cells at each dimension.

Parameters
----------
points : (N, dim) array_like
    The bounding box will be the maximum and minimum extent of these points
level : int, optional
    The level of the treemesh to refine the bounding box to.
    Negative values index tree levels backwards, (e.g. `-1` is `max_level`).
padding_cells_by_level : None, int, (n_level) array_like or (n_level, dim) array_like, optional
    The number of cells to pad the bounding box at each level of refinement.
    If a single number, each level below ``level`` will be padded with those
    number of cells. If array_like, `n_level`s below ``level`` will be padded,
    where if a 1D array, each dimension will be padded with the same number of
    cells, or 2D array supports variable padding along each dimension. None
    implies no padding.
finalize : bool, optional
    Whether to finalize the mesh after the call.
diagonal_balance : None or bool, optional
    Whether to balance cells diagonally in the refinement, `None` implies using
    the same setting used to instantiate the TreeMesh`.

See Also
--------
refine_box

Examples
--------
Given a set of points, we want to refine the tree mesh with the bounding box
that surrounds those points. The arbitrary points we use for this example are
uniformly scattered between [3/8, 5/8] in the first and second dimension.

>>> import discretize
>>> import matplotlib.pyplot as plt
>>> import matplotlib.patches as patches
>>> mesh = discretize.TreeMesh([32, 32])
>>> rng = np.random.default_rng(852)
>>> points = rng.random((20, 2)) * 0.25 + 3/8

Now we want to refine to the maximum level, with no padding the in `x`
direction and `2` cells in `y`. At the second highest level we want 2 padding
cells in each direction beyond that.

>>> padding = [[0, 2], [2, 2]]
>>> mesh.refine_bounding_box(points, -1, padding)

For demonstration we, overlay the bounding box to show the effects of padding.

>>> ax = mesh.plot_grid()
>>> rect = patches.Rectangle([3/8, 3/8], 1/4, 1/4, facecolor='none', edgecolor='r', linewidth=3)
>>> ax.add_patch(rect)
>>> plt.show()

[docstring: discretize.tree_mesh.TreeMesh.refine_points (discretize/tree_mesh.py, line 549)]
signature: def refine_points(self, points, level=-1, padding_cells_by_level=None, finalize=True, diagonal_balance=None):

Refine the mesh at given points to the prescribed level.

This function refines the tree mesh around the `points`. It will refine
the tree mesh for each level given. It also optionally radially pads around each
point at each level with the number of padding cells given.

Parameters
----------
points : (N, dim) array_like
    The points to be refined around.
level : int, optional
    The level of the tree mesh to refine to. Negative values index tree levels
    backwards, (e.g. `-1` is `max_level`).
padding_cells_by_level : None, int, (n_level) array_like, optional
    The number of cells to pad the bounding box at each level of refinement.
    If a single number, each level below ``level`` will be padded with those
    number of cells. If array_like, `n_level`s below ``level`` will be padded.
    None implies no padding.
finalize : bool, optional
    Whether to finalize the mesh after the call.
diagonal_balance : None or bool, optional
    Whether to balance cells diagonally in the refinement, `None` implies using
    the same setting used to instantiate the TreeMesh`.

See Also
--------
refine_ball, insert_cells

Examples
--------
Given a set of points, we want to refine the tree mesh around these points to
a prescribed level with a certain amount of padding.

>>> import discretize
>>> import matplotlib.pyplot as plt
>>> import matplotlib.patches as patches
>>> mesh = discretize.TreeMesh([32, 32])

Now we want to refine to the maximum level with 1 cell padding around the point,
and then refine at the second highest level with at least 3 cells beyond that.

>>> points = np.array([[0.1, 0.3], [0.6, 0.8]])
>>> padding = [1, 3]
>>> mesh.refine_points(points, -1, padding)

>>> ax = mesh.plot_grid()
>>> ax.scatter(*points.T, color='C1')
>>> plt.show()

[docstring: discretize.tree_mesh.TreeMesh.refine_surface (discretize/tree_mesh.py, line 639)]
signature: def refine_surface(self, xyz, level=-1, padding_cells_by_level=None, pad_up=False, pad_down=True, finalize=True, diagonal_balance=None, extrapolate_surface=None):

Refine along a surface triangulated from xyz to the prescribed level.

This function refines the mesh based on a triangulated surface from the input
points. Every cell that intersects the surface will be refined to the given
level.

It also optionally pads the surface at each level based on the number of
padding cells at each dimension. Vertically, the surface is shifted down
(and/or up) by the padding amount. Horizontally, the padding is done in one
of two ways, set by ``extrapolate_surface``. If ``False`` (the current
default), the bounding box of the surface is stretched in each dimension. If
``True``, points are added outward from every node along the boundary of the
triangulation, along the outward bisector of the adjacent boundary edges
(equivalent to a nearest neighbor extrapolation of the surface), see
:func:`~discretize.utils.extend_surface_boundary`.

Parameters
----------
xyz : (N, dim) array_like or tuple
    The points defining the surface. Will be triangulated along the horizontal
    dimensions. You are able to supply your own triangulation in 3D by passing
    a tuple of (`xyz`, `triangle_indices`).
level : int, optional
    The level of the tree mesh to refine to. Negative values index tree levels
    backwards, (e.g. `-1` is `max_level`).
padding_cells_by_level : None, int, (n_level) array_like or (n_level, dim) array_like, optional
    The number of cells to pad the bounding box at each level of refinement.
    If a single number, each level below ``level`` will be padded with those
    number of cells. If array_like, `n_level`s below ``level`` will be padded,
    where if a 1D array, each dimension will be padded with the same number of
    cells, or 2D array supports variable padding along each dimension. None
    implies no padding.
pad_up : bool, optional
    Whether to pad above the surface.
pad_down : bool, optional
    Whether to pad below the surface.
finalize : bool, optional
    Whether to finalize the mesh after the call.
diagonal_balance : None or bool, optional
    Whether to balance cells diagonally in the refinement, `None` implies using
    the same setting used to instantiate the TreeMesh`.
extrapolate_surface : None or bool, optional
    Whether to pad horizontally by extrapolating the surface outward from the
    nodes on its boundary, instead of stretching its bounding box. `None`
    implies `False`, but issues a warning if horizontal padding is requested,
    as the default will change to `True` in discretize v1.0. This has no
    effect if there is no horizontal padding.

See Also
--------
refine_triangle, refine_vertical_trianglular_prism, discretize.utils.extend_surface_boundary

Notes
-----
When ``extrapolate_surface=True`` and the surface has a non-convex boundary,
the outward bisectors of different boundary nodes can intersect if the
horizontal padding is large compared to
the size of local features of the boundary (e.g. notches or concavities). In
that case the padded region can fold over itself and the result may be
unreliable. Keep the padding small relative to such features, or use a convex
boundary.

Examples
--------
In 2D we define the surface as a line segment, which we would like to refine
along.

>>> import discretize
>>> import matplotlib.pyplot as plt
>>> import matplotlib.patches as patches
>>> mesh = discretize.TreeMesh([32, 32])

This surface is a simple sine curve, which we would like to pad with at least
2 cells vertically below at the maximum level, and 3 cells below that at the
second highest level.

>>> x = np.linspace(0.2, 0.8, 51)
>>> z = 0.25*np.sin(2*np.pi*x)+0.5
>>> xz = np.c_[x, z]
>>> mesh.refine_surface(xz, -1, [[0, 2], [0, 3]])

>>> ax = mesh.plot_grid()
>>> ax.plot(x, z, color='C1')
>>> plt.show()

In 3D we define a grid of surface locations with there corresponding elevations.
In this example we pad 2 cells at the finest level below the surface, and 3
cells down at the next level.

>>> mesh = discretize.TreeMesh([32, 32, 32])
>>> x, y = np.mgrid[0.2:0.8:21j, 0.2:0.8:21j]
>>> z = 0.125*np.sin(2*np.pi*x) + 0.5 + 0.125 * np.cos(2 * np.pi * y)
>>> points = np.stack([x, y, z], axis=-1).reshape(-1, 3)
>>> mesh.refine_surface(points, -1, [[0, 0, 2], [0, 0, 3]])

>>> v = mesh.cell_levels_by_index(np.arange(mesh.n_cells))
>>> fig, axs = plt.subplots(1, 3, figsize=(12,4))
>>> mesh.plot_slice(v, ax=axs[0], normal='x', grid=True, clim=[2, 5])
>>> mesh.plot_slice(v, ax=axs[1], normal='y', grid=True, clim=[2, 5])
>>> mesh.plot_slice(v, ax=axs[2], normal='z', grid=True, clim=[2, 5])
>>> plt.show()

[docstring: discretize.tree_mesh.TreeMesh.total_nodes (discretize/tree_mesh.py, line 856)]
signature: def total_nodes(self):

Gridded hanging and non-hanging nodes locations.

This property returns a numpy array of shape
``(n_total_nodes, dim)`` containing gridded locations for
all hanging and non-hanging nodes in the mesh.

Returns
-------
(n_total_nodes, dim) numpy.ndarray of float
    Gridded hanging and non-hanging node locations

[docstring: discretize.tree_mesh.TreeMesh.vntF (discretize/tree_mesh.py, line 872)]
signature: def vntF(self):

Vector number of total faces along each axis.

This property returns the total number of hanging and
non-hanging faces along each axis direction. The returned
quantity is a list of integers of the form [nFx,nFy,nFz].

Returns
-------
list of int
    Vector number of total faces along each axis

[docstring: discretize.tree_mesh.TreeMesh.vntE (discretize/tree_mesh.py, line 887)]
signature: def vntE(self):

Vector number of total edges along each axis.

This property returns the total number of hanging and
non-hanging edges along each axis direction. The returned
quantity is a list of integers of the form [nEx,nEy,nEz].

Returns
-------
list of int
    Vector number of total edges along each axis

[docstring: discretize.tree_mesh.TreeMesh.cell_levels_by_index (discretize/tree_mesh.py, line 1043)]
signature: def cell_levels_by_index(self, indices):

Fast function to return a list of levels for the given cell indices.

Parameters
----------
indices: (N) array_like
    Cell indexes to query

Returns
-------
(N) numpy.ndarray of int
    Levels for the cells.

[docstring: discretize.tree_mesh.TreeMesh.permute_cells (discretize/tree_mesh.py, line 1092)]
signature: def permute_cells(self):

Permutation matrix re-ordering of cells sorted by x, then y, then z.

Returns
-------
(n_cells, n_cells) scipy.sparse.csr_matrix

[docstring: discretize.tree_mesh.TreeMesh.permute_faces (discretize/tree_mesh.py, line 1104)]
signature: def permute_faces(self):

Permutation matrix re-ordering of faces sorted by x, then y, then z.

Returns
-------
(n_faces, n_faces) scipy.sparse.csr_matrix

[docstring: discretize.tree_mesh.TreeMesh.permute_edges (discretize/tree_mesh.py, line 1122)]
signature: def permute_edges(self):

Permutation matrix re-ordering of edges sorted by x, then y, then z.

Returns
-------
(n_edges, n_edges) scipy.sparse.csr_matrix

[docstring: discretize.tree_mesh.TreeMesh.cell_state (discretize/tree_mesh.py, line 1140)]
signature: def cell_state(self):

The current state of the cells on the mesh.

This represents the x, y, z indices of the cells in the base tensor mesh, as
well as their levels. It can be used to reconstruct the mesh.

Returns
-------
dict
    dictionary with two entries:

    - ``"indexes"``: the indexes of the cells
    - ``"levels"``: the levels of the cells

[docstring: discretize.tree_mesh.TreeMesh.__reduce__ (discretize/tree_mesh.py, line 1170)]
signature: def __reduce__(self):

Return the necessary items to reconstruct this object's state.
