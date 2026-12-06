# Docstrings from discretize/utils/mesh_utils.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.utils.mesh_utils (discretize/utils/mesh_utils.py, line 1)]
signature: module discretize.utils.mesh_utils

Useful tools for working with meshes.

[docstring: discretize.utils.mesh_utils.random_model (discretize/utils/mesh_utils.py, line 17)]
signature: def random_model(shape, random_seed=None, anisotropy=None, its=100, bounds=None, seed=None):

Create random tensor model.

Creates a random tensor model by convolving a kernel function with a
uniformly distributed model. The user specifies the number of cells
along the x, (y and z) directions with the input argument *shape* and
the function outputs a tensor model with the same shape. Afterwards,
the user may use the :py:func:`~discretize.utils.mkvc` function
to convert the tensor to a vector which can be plotting on a
corresponding tensor mesh.

Parameters
----------
shape : (dim) tuple of int
    shape of the model.
random_seed : numpy.random.Generator, int, optional
    pick which model to produce, prints the seed if you don't choose
anisotropy : numpy.ndarray, optional
    this is the kernel that is convolved with the model
its : int, optional
    number of smoothing iterations
bounds : list, optional
    Lower and upper bounds on the model. Has the form [lower_bound, upper_bound].

Returns
-------
numpy.ndarray
    A random generated model whose shape was specified by the input parameter *shape*

Examples
--------
Here, we generate a random model for a 2D tensor mesh and plot.

>>> from discretize import TensorMesh
>>> from discretize.utils import random_model, mkvc
>>> import matplotlib as mpl
>>> import matplotlib.pyplot as plt

>>> h = [(1., 50)]
>>> vmin, vmax = 0., 1.
>>> mesh = TensorMesh([h, h])

>>> model = random_model(mesh.shape_cells, random_seed=4, bounds=[vmin, vmax])

>>> fig = plt.figure(figsize=(5, 4))
>>> ax = plt.subplot(111)
>>> im, = mesh.plot_image(model, grid=False, ax=ax, clim=[vmin, vmax])
>>> cbar = plt.colorbar(im)
>>> ax.set_title('Random Tensor Model')
>>> plt.show()

[docstring: discretize.utils.mesh_utils.unpack_widths (discretize/utils/mesh_utils.py, line 117)]
signature: def unpack_widths(value):

Unpack a condensed representation of cell widths or time steps.

For a list of numbers, if the same value is repeat or expanded by a constant
factor, it may be represented in a condensed form using list of floats
and/or tuples. **unpack_widths** takes a list of floats and/or tuples in
condensed form, e.g.:

    [ float, (cellSize, numCell), (cellSize, numCell, factor) ]

and expands the representation to a list containing all widths in order. That is:

    [ w1, w2, w3, ..., wn ]

Parameters
----------
value : list of float and/or tuple
    The list of floats and/or tuples that are to be unpacked

Returns
-------
numpy.ndarray
    The unpacked list with all widths in order

Examples
--------
Time stepping for time-domain codes can be represented in condensed form, e.g.:

>>> from discretize.utils import unpack_widths
>>> dt = [ (1e-5, 10), (1e-4, 4), 1e-3 ]

The above means to take 10 steps at a step width of 1e-5 s and then
4 more at 1e-4 s, and then one step of 1e-3 s. When unpacked, the output is
of length 15 and is given by:

>>> unpack_widths(dt)
array([1.e-05, 1.e-05, 1.e-05, 1.e-05, 1.e-05, 1.e-05, 1.e-05, 1.e-05,
       1.e-05, 1.e-05, 1.e-04, 1.e-04, 1.e-04, 1.e-04, 1.e-03])

Each axis of a tensor mesh can also be defined as a condensed list of floats
and/or tuples. When a third number is defined in any tuple, the width value
is successively expanded by that factor, e.g.:

>>> dt = [ 6., 8., (10.0, 3), (8.0, 4, 2.) ]
>>> unpack_widths(dt)
array([  6.,   8.,  10.,  10.,  10.,  16.,  32.,  64., 128.])

[docstring: discretize.utils.mesh_utils.closest_points_index (discretize/utils/mesh_utils.py, line 189)]
signature: def closest_points_index(mesh, pts, grid_loc='CC', **kwargs):

Find the indicies for the nearest grid location for a set of points.

Parameters
----------
mesh : discretize.base.BaseMesh
    An instance of *discretize.base.BaseMesh*
pts : (n, dim) numpy.ndarray
    Points to query.
grid_loc : {'CC', 'N', 'Fx', 'Fy', 'Fz', 'Ex', 'Ex', 'Ey', 'Ez'}
    Specifies the grid on which points are being moved to.

Returns
-------
(n ) numpy.ndarray of int
    Vector of length *n* containing the indicies for the closest
    respective cell center, node, face or edge.

Examples
--------
Here we define a set of random (x, y) locations and find the closest
cell centers and nodes on a mesh.

>>> from discretize import TensorMesh
>>> from discretize.utils import closest_points_index
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> h = 2*np.ones(5)
>>> mesh = TensorMesh([h, h], x0='00')

Define some random locations, grid cell centers and grid nodes,

>>> xy_random = np.random.uniform(0, 10, size=(4,2))
>>> xy_centers = mesh.cell_centers
>>> xy_nodes = mesh.nodes

Find indicies of closest cell centers and nodes,

>>> ind_centers = closest_points_index(mesh, xy_random, 'CC')
>>> ind_nodes = closest_points_index(mesh, xy_random, 'N')

Plot closest cell centers and nodes

>>> fig = plt.figure(figsize=(5, 5))
>>> ax = fig.add_axes([0.1, 0.1, 0.8, 0.8])
>>> mesh.plot_grid(ax=ax)
>>> ax.scatter(xy_random[:, 0], xy_random[:, 1], 50, 'k')
>>> ax.scatter(xy_centers[ind_centers, 0], xy_centers[ind_centers, 1], 50, 'r')
>>> ax.scatter(xy_nodes[ind_nodes, 0], xy_nodes[ind_nodes, 1], 50, 'b')
>>> plt.show()

[docstring: discretize.utils.mesh_utils.extract_core_mesh (discretize/utils/mesh_utils.py, line 255)]
signature: def extract_core_mesh(xyzlim, mesh, mesh_type='tensor'):

Extract the core mesh from a global mesh.

Parameters
----------
xyzlim : (dim, 2) numpy.ndarray
    2D array defining the x, y and z cutoffs for the core mesh region. Each
    row contains the minimum and maximum limit for the x, y and z axis,
    respectively.
mesh : discretize.TensorMesh
    The mesh
mesh_type : str, optional
    Unused currently

Returns
-------
tuple: (**active_index**, **core_mesh**)
    **active_index** is a boolean array that maps from the global the mesh
    to core mesh. **core_mesh** is a *discretize.base.BaseMesh* object representing
    the core mesh.

Examples
--------
Here, we define a 2D tensor mesh that has both a core region and padding.
We use the function **extract_core_mesh** to return a mesh which contains
only the core region.

>>> from discretize.utils import extract_core_mesh
>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl
>>> mpl.rcParams.update({"font.size": 14})

Form a mesh of a uniform cube

>>> h = [(1., 5, -1.5), (1., 20), (1., 5, 1.5)]
>>> mesh = TensorMesh([h, h], origin='CC')

Plot original mesh

>>> fig = plt.figure(figsize=(7, 7))
>>> ax = fig.add_subplot(111)
>>> mesh.plot_grid(ax=ax)
>>> ax.set_title('Original Tensor Mesh')
>>> plt.show()

Set the limits for the cutoff of the core mesh (dim, 2)

>>> xlim = np.c_[-10., 10]
>>> ylim = np.c_[-10., 10]
>>> core_limits = np.r_[xlim, ylim]

Extract indices of core mesh cells and the core mesh, then plot

>>> core_ind, core_mesh = extract_core_mesh(core_limits, mesh)
>>> fig = plt.figure(figsize=(4, 4))
>>> ax = fig.add_subplot(111)
>>> core_mesh.plot_grid(ax=ax)
>>> ax.set_title('Core Mesh')
>>> plt.show()

[docstring: discretize.utils.mesh_utils.mesh_builder_xyz (discretize/utils/mesh_utils.py, line 396)]
signature: def mesh_builder_xyz(xyz, h, padding_distance=None, base_mesh=None, depth_core=None, expansion_factor=1.3, mesh_type='tensor', tree_diagonal_balance=None):

Generate a tensor or tree mesh using a cloud of points.

For a cloud of (x,y[,z]) locations and specified minimum cell widths
(hx,hy,[hz]), this function creates a tensor or a tree mesh.
The lateral extent of the core region is determine by the cloud of points.
Other properties of the mesh can be defined automatically or by the user.
If *base_mesh* is an instance of :class:`~discretize.TensorMesh` or
:class:`~discretize.TreeMesh`, the core cells will be centered
on the underlying mesh to reduce interpolation errors.

Parameters
----------
xyz : (n, dim) numpy.ndarray
    Location points
h : (dim ) list
    Cell size(s) for the core mesh
padding_distance : list, optional
    Padding distances [[W,E], [N,S], [Down,Up]], default is no padding.
base_mesh : discretize.TensorMesh or discretize.TreeMesh, optional
    discretize mesh used to center the core mesh
depth_core : float, optional
    Depth of core mesh below xyz
expansion_factor : float. optional
    Expansion factor for padding cells. Ignored if *mesh_type* = *tree*
mesh_type : {'tensor', 'tree'}
    Specify output mesh type
tree_diagonal_balance : bool, optional
    Whether to diagonally balance the tree mesh, `None` will use the `TreeMesh`
    default behavoir.

Returns
-------
discretize.TensorMesh or discretize.TreeMesh
    Mesh of type specified by *mesh_type*

Examples
--------
>>> import discretize
>>> import matplotlib.pyplot as plt
>>> import numpy as np
>>> rng = np.random.default_rng(87142)

>>> xy_loc = rng.standard_normal((8,2))
>>> mesh = discretize.utils.mesh_builder_xyz(
...     xy_loc, [0.1, 0.1], depth_core=0.5,
...     padding_distance=[[1,2], [1,0]],
...     mesh_type='tensor',
... )

>>> axs = plt.subplot()
>>> mesh.plot_image(mesh.cell_volumes, grid=True, ax=axs)
>>> axs.scatter(xy_loc[:,0], xy_loc[:,1], 15, c='w', zorder=3)
>>> axs.set_aspect('equal')
>>> plt.show()

[docstring: discretize.utils.mesh_utils.refine_tree_xyz (discretize/utils/mesh_utils.py, line 567)]
signature: def refine_tree_xyz(mesh, xyz, method='radial', octree_levels=(1, 1, 1), octree_levels_padding=None, finalize=False, min_level=0, max_distance=np.inf):

Refine region within a :class:`~discretize.TreeMesh`.

This function refines the specified region of a tree mesh using
one of several methods. These are summarized below:

**radial:** refines based on radial distances from a set of xy[z] locations.
Consider a tree mesh whose smallest cell size has a width of *h* . And
*octree_levels = [nc1, nc2, nc3, ...]* . Within a distance of *nc1 x h*
from any of the points supplied, the smallest cell size is used. Within a distance of
*nc2 x (2h)* , the cells will have a width of *2h* . Within a distance of *nc3 x (4h)* ,
the cells will have a width of *4h* . Etc...

**surface:** refines downward from a triangulated surface.
Consider a tree mesh whose smallest cell size has a width of *h*. And
*octree_levels = [nc1, nc2, nc3, ...]* . Within a downward distance of *nc1 x h*
from the topography (*xy[z]* ) supplied, the smallest cell size is used. The
topography is triangulated if the points supplied are coarser than the cell
size. No refinement is done above the topography. Within a vertical distance of
*nc2 x (2h)* , the cells will have a width of *2h* . Within a vertical distance
of *nc3 x (4h)* , the cells will have a width of *4h* . Etc...

**box:** refines inside the convex hull defined by the xy[z] locations.
Consider a tree mesh whose smallest cell size has a width of *h*. And
*octree_levels = [nc1, nc2, nc3, ...]* . Within the convex hull defined by *xyz* ,
the smallest cell size is used. Within a distance of *nc2 x (2h)* from that convex
hull, the cells will have a width of *2h* . Within a distance of *nc3 x (4h)* ,
the cells will have a width of *4h* . Etc...

.. deprecated:: 0.9.0
      `refine_tree_xyz` will be removed in a future version of discretize. It is
      replaced by `discretize.TreeMesh.refine_surface`, `discretize.TreeMesh.refine_bounding_box`,
      and `discretize.TreeMesh.refine_points`, to separate the calling convetions,
      and improve the individual documentation. Those methods are more explicit
      about which levels of the TreeMesh you are refining, and provide more
      flexibility for padding cells in each dimension.

Parameters
----------
mesh : discretize.TreeMesh
    The tree mesh object to be refined
xyz : numpy.ndarray
    2D array of points (n, dim)
method : {'radial', 'surface', 'box'}
    Method used to refine the mesh based on xyz locations.

    - *radial:* Based on radial distance xy[z] and cell centers
    - *surface:* Refines downward from a triangulated surface
    - *box:* Inside limits defined by outer xy[z] locations

octree_levels : list of int, optional
    Minimum number of cells around points in each *k* octree level
    starting from the smallest cells size; i.e. *[nc(k), nc(k-1), ...]* .
    Note that you *can* set entries to 0; e.g. you don't want to discretize
    using the smallest cell size.
octree_levels_padding : list of int, optional
    Padding cells added to extend the region of refinement at each level.
    Used for *method = surface* and *box*. Has the form *[nc(k), nc(k-1), ...]*
finalize : bool, optional
    Finalize the tree mesh.
min_level : int, optional
    Sets the largest cell size allowed in the mesh. The default (*0*),
    allows the largest cell size to be used.
max_distance : float
    Maximum refinement distance from xy[z] locations.
    Used if *method* = "surface" to reduce interpolation distance

Returns
-------
discretize.TreeMesh
    The refined tree mesh

See Also
--------
discretize.TreeMesh.refine_surface
    Recommended to use instead of this function for the `surface` option.
discretize.TreeMesh.refine_bounding_box
    Recommended to use instead of this function for the `box` option.
discretize.TreeMesh.refine_points
    Recommended to use instead of this function for the `radial` option.

Examples
--------
Here we use the **refine_tree_xyz** function refine a tree mesh
based on topography as well as a cluster of points.

>>> from discretize import TreeMesh
>>> from discretize.utils import mkvc, refine_tree_xyz
>>> import matplotlib.pyplot as plt
>>> import numpy as np

>>> dx = 5  # minimum cell width (base mesh cell width) in x
>>> dy = 5  # minimum cell width (base mesh cell width) in y
>>> x_length = 300.0  # domain width in x
>>> y_length = 300.0  # domain width in y

Compute number of base mesh cells required in x and y

>>> nbcx = 2 ** int(np.round(np.log(x_length / dx) / np.log(2.0)))
>>> nbcy = 2 ** int(np.round(np.log(y_length / dy) / np.log(2.0)))

Define the base mesh

>>> hx = [(dx, nbcx)]
>>> hy = [(dy, nbcy)]
>>> mesh = TreeMesh([hx, hy], x0="CC")

Refine surface topography

>>> xx = mesh.nodes_x
>>> yy = -3 * np.exp((xx ** 2) / 100 ** 2) + 50.0
>>> pts = np.c_[mkvc(xx), mkvc(yy)]
>>> mesh = refine_tree_xyz(
...     mesh, pts, octree_levels=[2, 4], method="surface", finalize=False
... )

Refine mesh near points

>>> xx = np.array([-10.0, 10.0, 10.0, -10.0])
>>> yy = np.array([-40.0, -40.0, -60.0, -60.0])
>>> pts = np.c_[mkvc(xx), mkvc(yy)]
>>> mesh = refine_tree_xyz(
...     mesh, pts, octree_levels=[4, 2], method="radial", finalize=True
... )

Plot the mesh

>>> fig = plt.figure(figsize=(6, 6))
>>> ax = fig.add_subplot(111)
>>> mesh.plot_grid(ax=ax)
>>> ax.set_xbound(mesh.x0[0], mesh.x0[0] + np.sum(mesh.h[0]))
>>> ax.set_ybound(mesh.x0[1], mesh.x0[1] + np.sum(mesh.h[1]))
>>> ax.set_title("QuadTree Mesh")
>>> plt.show()

[docstring: discretize.utils.mesh_utils.active_from_xyz (discretize/utils/mesh_utils.py, line 940)]
signature: def active_from_xyz(mesh, xyz, grid_reference='CC', method='linear'):

Return boolean array indicating which cells are below surface.

For a set of locations defining a surface, **active_from_xyz** outputs a
boolean array indicating which mesh cells like below the surface points.
This method uses SciPy's interpolation routine to interpolate between
location points defining the surface. Nearest neighbour interpolation
is used for cells outside the convex hull of the surface points.

Parameters
----------
mesh : discretize.TensorMesh or discretize.TreeMesh or discretize.CylindricalMesh
    Mesh object. If *mesh* is a cylindrical mesh, it must be symmetric
xyz : (N, dim) numpy.ndarray
    Points defining the surface topography.
grid_reference : {'CC', 'N'}
    Define where the cell is defined relative to surface. Choose between {'CC','N'}

    - If 'CC' is used, cells are active if their centers are below the surface.
    - If 'N' is used, cells are active if they lie entirely below the surface.

method : {'linear', 'nearest'}
    Interpolation method for locations between the xyz points.

Returns
-------
(n_cells) numpy.ndarray of bool
    1D mask array of *bool* for the active cells below xyz.

Examples
--------
Here we define the active cells below a parabola. We demonstrate the differences
that appear when using the 'CC' and 'N' options for *reference_grid*.

>>> import matplotlib.pyplot as plt
>>> import numpy as np
>>> from discretize import TensorMesh
>>> from discretize.utils import active_from_xyz

Determine active cells for a given mesh and topography

[code block removed]

Plot visual representation

>>> ax = plt.subplot(121)
>>> mesh.plot_image(active_cc, ax=ax)
>>> mesh.plot_grid(centers=True, ax=ax)
>>> ax.plot(np.linspace(0,1), topo_func(np.linspace(0,1)), color='C3')
>>> ax.set_title("CC")
>>> ax = plt.subplot(122)
>>> mesh.plot_image(active_n, ax=ax)
>>> mesh.plot_grid(nodes=True, ax=ax)
>>> ax.plot(np.linspace(0,1), topo_func(np.linspace(0,1)), color='C3')
>>> ax.set_title("N")
>>> plt.show()

[docstring: discretize.utils.mesh_utils.slice_mesh (discretize/utils/mesh_utils.py, line 1114)]
signature: def slice_mesh(mesh, normal='Z', location=None, return_indices=False):

Extract an axis-aligned 2D slice of a 3D TensorMesh or TreeMesh.

The cells of a 3D tensor mesh or octree that intersect an axis-aligned
plane form a 2D mesh of the same type. This builds that mesh, with one 2D
cell for each 3D cell cut by the plane, and can also return which 3D cell
each 2D cell came from.

Parameters
----------
mesh : discretize.TensorMesh or discretize.TreeMesh
    A 3D tensor or tree mesh.
normal : {"X", "Y", "Z"} or int
    The axis normal to the slicing plane.
location : float, optional
    The coordinate of the plane along `normal`. Defaults to the center of
    the middle base cell along `normal`, as used by ``plot_slice``. If the
    plane lies on cell faces, the cells on the high side of the plane are
    used, or the cells on the low side if the plane is the high boundary
    of the mesh.
return_indices : bool, default: False
    Whether to also return the index of the 3D cell each 2D cell lies in.

Returns
-------
mesh_2d : discretize.TensorMesh or discretize.TreeMesh
    The 2D mesh of the slice, of the same type as `mesh`. Its first and
    second dimensions are the remaining axes in increasing order (e.g.
    ``(x, z)`` for a ``"Y"`` normal).
indices : (mesh_2d.n_cells,) numpy.ndarray of int
    Only returned if `return_indices` is ``True``. The index of the 3D cell
    containing each 2D cell, so that ``values_2d = values_3d[indices]``
    takes cell values from the 3D mesh to the slice.

Examples
--------
Slice a 3D tree mesh refined around a point, and take a model to the slice.

>>> import numpy as np
>>> import discretize
>>> from discretize.utils import slice_mesh
>>> mesh = discretize.TreeMesh([16, 16, 16], diagonal_balance=True)
>>> mesh.refine_ball([0.5, 0.5, 0.5], 0.2, levels=-1)
>>> model = mesh.cell_centers[:, 2]
>>> mesh_2d, indices = slice_mesh(mesh, "Y", 0.51, return_indices=True)
>>> mesh_2d.dim
2
>>> model_2d = model[indices]
>>> np.allclose(model_2d, mesh_2d.cell_centers[:, 1])
True

Tensor meshes slice the same way, giving a 2D tensor mesh.

>>> mesh = discretize.TensorMesh([4, 5, 6])
>>> mesh_2d = slice_mesh(mesh, "X", 0.3)
>>> mesh_2d.shape_cells
(5, 6)

[docstring: discretize.utils.mesh_utils._slice_tensor_mesh (discretize/utils/mesh_utils.py, line 1204)]
signature: def _slice_tensor_mesh(mesh, axis, location, nodes, return_indices):

Slice a 3D TensorMesh, see :func:`slice_mesh`.

[docstring: discretize.utils.mesh_utils._slice_tree_mesh (discretize/utils/mesh_utils.py, line 1219)]
signature: def _slice_tree_mesh(mesh, axis, location, nodes, return_indices):

Slice a 3D TreeMesh, see :func:`slice_mesh`.

[docstring: discretize.utils.mesh_utils.example_simplex_mesh (discretize/utils/mesh_utils.py, line 1249)]
signature: def example_simplex_mesh(rect_shape):

Create a simple tetrahedral mesh on a unit cube in 2D or 3D.

Returns the nodes and connectivity of a triangulated domain on the [0, 1] cube.
This is not necessarily a good triangulation, just a complete one. This is mostly
used for testing purposes. In 2D, this discretizes each rectangle into two triangles.
In 3D, each cube is broken into 6 tetrahedrons.

Parameters
----------
rect_shape : (dim) array_like of int
    For each dimension, create n+1 nodes along that axis.

Returns
-------
points : (n_points, dim) numpy.ndarray
    array of created nodes
simplics : (n_cells, dim + 1) numpy.ndarray
    connectivity of nodes for each cell.

Examples
--------
>>> from discretize import SimplexMesh
>>> from discretize.utils import example_simplex_mesh
>>> from matplotlib import pyplot as plt
>>> nodes, simplices = example_simplex_mesh((5, 6))
>>> mesh = SimplexMesh(nodes, simplices)
>>> mesh.plot_grid()
>>> plt.show()

[docstring: discretize.utils.mesh_utils._outward_boundary_directions (discretize/utils/mesh_utils.py, line 1367)]
signature: def _outward_boundary_directions(xy, simps, max_miter=5.0):

Outward offset directions for every boundary node of a 2D triangulation.

Parameters
----------
xy : (n_points, 2) numpy.ndarray
    The horizontal locations of the points.
simps : (n_simplices, 3) numpy.ndarray
    The triangles of the triangulation.
max_miter : float
    Maximum allowed length of the offset direction, (for very sharp corners).

Returns
-------
nodes : (n_boundary,) numpy.ndarray
    Indices of the nodes on the boundary.
directions : (n_boundary, 2) numpy.ndarray
    Outward directions such that offsetting a node by ``d * directions`` moves
    the adjacent boundary edges out by a perpendicular distance ``d`` (a miter).
edges : (n_edges, 2) numpy.ndarray
    The boundary edges (as node indices).

[docstring: discretize.utils.mesh_utils.extend_surface_boundary (discretize/utils/mesh_utils.py, line 1431)]
signature: def extend_surface_boundary(xyz, max_miter=5.0):

Extend a triangulated surface outward from every node on its boundary.

A new point is added for every node along the boundary of the triangulation
(not just the convex hull). Each new point starts at the same location as the
node it comes from, and is offset horizontally along the outward bisector of the
boundary edges adjacent to that node. The new points are triangulated with the
original ones once, so extending the surface by a distance ``d`` (a nearest
neighbor extrapolation of the surface) is just a scaling of the returned
directions.

Parameters
----------
xyz : (n_points, dim) array_like or tuple
    Surface points, where ``dim`` is 2 or 3. The last column is the vertical
    coordinate. A point cloud is triangulated (Delaunay) along the horizontal
    dimensions (in 2D it is sorted along x and connected as a line). Alternatively
    supply your own connectivity as a tuple of ``(xyz, simplices)``, where
    ``simplices`` are line segments (2D) or triangles (3D) indexing ``xyz``.
max_miter : float, optional
    Maximum length of the offset direction, which limits how far the extension
    of very sharp boundary corners can reach.

Returns
-------
xyz_ext : (n_points + n_new, dim) numpy.ndarray
    The original (sorted, in 2D) points followed by the new points, which have
    the vertical coordinate of the node they extend.
simplices_ext : (n_simplices + n_new_simplices, dim) numpy.ndarray
    The simplices connecting the original and new points.
directions : (n_points + n_new, dim - 1) numpy.ndarray
    Horizontal offset directions, which are zero for the original points. The
    extended surface for a distance ``d`` (a scalar, or one value per horizontal
    dimension) is ``xyz_ext[:, :-1] + d * directions``. The directions are
    scaled such that boundary edges move out by a perpendicular distance ``d``.

Raises
------
ValueError
    If ``xyz`` has 2 columns and all of its points have the same x location.

Notes
-----
For surfaces with a non-convex boundary, the outward bisectors of different
boundary nodes can intersect if the distance is large compared to the size of
local features of the boundary (e.g. notches or concavities). The extended
surface can then fold over itself and be unreliable.

Examples
--------
>>> import numpy as np
>>> from discretize.utils import extend_surface_boundary
>>> x, y = np.mgrid[0:1:3j, 0:1:3j]
>>> xyz = np.stack([x, y, x + y], axis=-1).reshape(-1, 3)
>>> xyz_ext, simps, dirs = extend_surface_boundary(xyz)
>>> padded = xyz_ext[:, :-1] + 0.1 * dirs
>>> padded.shape
(17, 2)
