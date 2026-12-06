# Docstrings from discretize/tensor_mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.tensor_mesh (discretize/tensor_mesh.py, line 1)]
signature: module discretize.tensor_mesh

Module housing the TensorMesh implementation.

[docstring: discretize.tensor_mesh.TensorMesh (discretize/tensor_mesh.py, line 15)]
signature: class TensorMesh(DiffOperators, InnerProducts, BaseTensorMesh, BaseRectangularMesh, TensorMeshIO, InterfaceMixins):

Tensor mesh class.

Tensor meshes are numerical grids whose cell centers, nodes, faces, edges, widths,
volumes, etc... can be directly expressed as tensor products. The axes defining
coordinates of the mesh are orthogonal. And cell properties along one axis do
not vary with respect to the position along any other axis.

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
    corner. By default, the mesh is anchored such that its origin is at *[0, 0, 0]* .

    For each dimension (x, y or z), The user may set the origin 2 ways:

    - a ``scalar`` which explicitly defines origin along that dimension.
    - **{'0', 'C', 'N'}** a :class:`str` specifying whether the zero coordinate along
      each axis is the first node location ('0'), in the center ('C') or the last
      node location ('N') (see Examples).

See Also
--------
utils.unpack_widths :
    The function used to expand a tuple to generate widths.

Examples
--------
An example of a 2D tensor mesh is shown below. Here we use a list of tuple to
define the discretization along the x-axis and a numpy array to define the
discretization along the y-axis. We also use a string argument to center the
x-axis about x = 0 and set the top of the mesh to y = 0.

>>> from discretize import TensorMesh
>>> import matplotlib.pyplot as plt

>>> ncx = 10      # number of core mesh cells in x
>>> dx = 5        # base cell width x
>>> npad_x = 3    # number of padding cells in x
>>> exp_x = 1.25  # expansion rate of padding cells in x
>>> ncy = 24      # total number of mesh cells in y
>>> dy = 5        # base cell width y

>>> hx = [(dx, npad_x, -exp_x), (dx, ncx), (dx, npad_x, exp_x)]
>>> hy = dy * np.ones(ncy)
>>> mesh = TensorMesh([hx, hy], origin='CN')

>>> fig = plt.figure(figsize=(5,5))
>>> ax = fig.add_subplot(111)
>>> mesh.plot_grid(ax=ax)
>>> plt.show()

[docstring: discretize.tensor_mesh.TensorMesh.__repr__ (discretize/tensor_mesh.py, line 97)]
signature: def __repr__(self):

Plain text representation.

[docstring: discretize.tensor_mesh.TensorMesh._repr_html_ (discretize/tensor_mesh.py, line 121)]
signature: def _repr_html_(self):

HTML representation.

[docstring: discretize.tensor_mesh.TensorMesh.__iter__ (discretize/tensor_mesh.py, line 166)]
signature: def __iter__(self):

Iterate over the cells.

[docstring: discretize.tensor_mesh.TensorMesh.__getitem__ (discretize/tensor_mesh.py, line 171)]
signature: def __getitem__(self, indices):

Return the boundaries of a single cell of the mesh.

Parameters
----------
indices : int, slice, or tuple of int and slices
    Indices of a cell in the mesh.
    It can be a single integer or a single slice (for ravelled
    indices), or a tuple combining integers and slices for each
    direction.

Returns
-------
TensorCell or list of TensorCell

[docstring: discretize.tensor_mesh.TensorMesh._sanitize_indices (discretize/tensor_mesh.py, line 228)]
signature: def _sanitize_indices(self, indices, dim=None):

Sanitize integer indices for cell in the mesh.

Convert negative indices into their corresponding positive values
within the mesh. It works with a tuple of indices or with
single int (ravelled indices).

Parameters
----------
indices : int or tuple of int
    Indices of a single mesh cell. It can contain negative indices.
dim : int or None
    Corresponding dimension of ``indices``, if it's a single int. If
    None and ``indices`` is an int, then ``indices`` will be assumed to
    be a ravelled index. If ``indices`` is a tuple, ``dim`` is ignored.

Returns
-------
int or tuple of int

[docstring: discretize.tensor_mesh.TensorMesh._get_cell (discretize/tensor_mesh.py, line 261)]
signature: def _get_cell(self, indices):

Return a single cell in the mesh.

Parameters
----------
indices : tuple of int
    Tuple containing the indices of the cell. Must have the same number
    of elements as the mesh dimensions.

Returns
-------
TensorCell

[docstring: discretize.tensor_mesh.TensorMesh.face_x_areas (discretize/tensor_mesh.py, line 313)]
signature: def face_x_areas(self):

Return the areas of the x-faces.

Calling this property will compute and return the areas of faces
whose normal vector is along the x-axis.

Returns
-------
(n_faces_x) numpy.ndarray
    The quantity returned depends on the dimensions of the mesh:

    - *1D:* Numpy array of ones whose length is equal to the number of nodes
    - *2D:* Areas of x-faces (equivalent to the lengths of y-edges)
    - *3D:* Areas of x-faces

[docstring: discretize.tensor_mesh.TensorMesh.face_y_areas (discretize/tensor_mesh.py, line 344)]
signature: def face_y_areas(self):

Return the areas of the y-faces.

Calling this property will compute and return the areas of faces
whose normal vector is along the y-axis. Note that only 2D and 3D
tensor meshes have z-faces.

Returns
-------
(n_faces_y) numpy.ndarray
    The quantity returned depends on the dimensions of the mesh:

    - *1D:* N/A since 1D meshes do not have y-faces
    - *2D:* Areas of y-faces (equivalent to the lengths of x-edges)
    - *3D:* Areas of y-faces

[docstring: discretize.tensor_mesh.TensorMesh.face_z_areas (discretize/tensor_mesh.py, line 376)]
signature: def face_z_areas(self):

Return the areas of the z-faces.

Calling this property will compute and return the areas of faces
whose normal vector is along the z-axis. Note that only 3D tensor
meshes will have z-faces.

Returns
-------
(n_faces_z) numpy.ndarray
    The quantity returned depends on the dimensions of the mesh:

    - *1D:* N/A since 1D meshes do not have z-faces
    - *2D:* N/A since 2D meshes do not have z-faces
    - *3D:* Areas of z-faces

[docstring: discretize.tensor_mesh.TensorMesh.edge_x_lengths (discretize/tensor_mesh.py, line 416)]
signature: def edge_x_lengths(self):

Return the x-edge lengths.

Calling this property will compute and return the lengths of edges
parallel to the x-axis.

Returns
-------
(n_edges_x) numpy.ndarray
    X-edge lengths

[docstring: discretize.tensor_mesh.TensorMesh.edge_y_lengths (discretize/tensor_mesh.py, line 445)]
signature: def edge_y_lengths(self):

Return the y-edge lengths.

Calling this property will compute and return the lengths of edges
parallel to the y-axis.

Returns
-------
(n_edges_y) numpy.ndarray
    The quantity returned depends on the dimensions of the mesh:

    - *1D:* N/A since 1D meshes do not have y-edges
    - *2D:* Returns y-edge lengths
    - *3D:* Returns y-edge lengths

[docstring: discretize.tensor_mesh.TensorMesh.edge_z_lengths (discretize/tensor_mesh.py, line 478)]
signature: def edge_z_lengths(self):

Return the z-edge lengths.

Calling this property will compute and return the lengths of edges
parallel to the z-axis.

Returns
-------
(n_edges_z) numpy.ndarray
    The quantity returned depends on the dimensions of the mesh:

    - *1D:* N/A since 1D meshes do not have z-edges
    - *2D:* N/A since 2D meshes do not have z-edges
    - *3D:* Returns z-edge lengths

[docstring: discretize.tensor_mesh.TensorMesh.face_boundary_indices (discretize/tensor_mesh.py, line 520)]
signature: def face_boundary_indices(self):

Return the indices of the x, (y and z) boundary faces.

For x, (y and z) faces, this property returns the indices of the faces
on the boundaries. That is, the property returns the indices of the x-faces
that lie on the x-boundary; likewise for y and z. Note that each
Cartesian direction will have both a lower and upper boundary,
and the property will return the indices corresponding to the lower
and upper boundaries separately.

E.g. for a 2D domain, there are 2 x-boundaries and 2 y-boundaries (4 in total).
In this case, the return is a list of length 4 organized
[ind_Bx1, ind_Bx2, ind_By1, ind_By2]::

               By2
        + ------------- +
        |               |
        |               |
    Bx1 |               | Bx2
        |               |
        |               |
        + ------------- +
               By1


Returns
-------
(dim * 2) list of numpy.ndarray of bool
    The length of list returned depends on the dimension of the mesh.
    And the length of each array containing the indices depends on the
    number of faces in each direction. For 1D, 2D and 3D
    tensor meshes, the returns take the following form:

    - *1D:* returns [ind_Bx1, ind_Bx2]
    - *2D:* returns [ind_Bx1, ind_Bx2, ind_By1, ind_By2]
    - *3D:* returns [ind_Bx1, ind_Bx2, ind_By1, ind_By2, ind_Bz1, ind_Bz2]

Examples
--------
Here, we construct a 4 by 3 cell 2D tensor mesh and return the indices
of the x and y-boundary faces. In this case there are 3 x-faces on each
x-boundary, and there are 4 y-faces on each y-boundary.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt

>>> hx = [1, 1, 1, 1]
>>> hy = [2, 2, 2]
>>> mesh = TensorMesh([hx, hy])
>>> ind_Bx1, ind_Bx2, ind_By1, ind_By2 = mesh.face_boundary_indices

>>> ax = plt.subplot(111)
>>> mesh.plot_grid(ax=ax)
>>> ax.scatter(*mesh.faces_x[ind_Bx1].T)
>>> plt.show()

[docstring: discretize.tensor_mesh.TensorMesh.cell_bounds (discretize/tensor_mesh.py, line 597)]
signature: def cell_bounds(self):

The bounds of each cell.

Return a 2D array with the coordinates that define the bounds of each
cell in the mesh. Each row of the array contains the bounds for
a particular cell in the following order: ``x1``, ``x2``, ``y1``,
``y2``, ``z1``, ``z2``, where ``x1 < x2``, ``y1 < y2`` and ``z1 < z2``.

[docstring: discretize.tensor_mesh.TensorMesh.cell_nodes (discretize/tensor_mesh.py, line 617)]
signature: def cell_nodes(self):

The index of all nodes for each cell.

The nodes for each cell are listed following an "F" order: the first
coordinate (``x``) changes faster than the second one (``y``). If the
mesh is 3D, the second coordinate (``y``) changes faster than the third
one (``z``).

Returns
-------
numpy.ndarray of int
    Index array of shape (n_cells, 4) if 2D, or (n_cells, 8) if 3D

Notes
-----
For a 2D mesh, the nodes indices for a single cell are returned in the
following order:

.. code::

    2 -- 3
    |    |
    0 -- 1

For a 3D mesh, the nodes indices for a single cell are returned in the
following order:

.. code::

      6-----7
     /|    /|
    4-----5 |
    | |   | |
    | 2---|-3
    |/    |/
    0-----1

[docstring: discretize.tensor_mesh.TensorMesh.cell_boundary_indices (discretize/tensor_mesh.py, line 684)]
signature: def cell_boundary_indices(self):

Return the indices of the x, (y and z) boundary cells.

This property returns the indices of the cells on the x, (y and z)
boundaries, respectively. Note that each axis direction will
have both a lower and upper boundary. The property will
return the indices corresponding to the lower and upper
boundaries separately.

E.g. for a 2D domain, there are 2 x-boundaries and 2 y-boundaries (4 in total).
In this case, the return is a list of length 4 organized
[ind_Bx1, ind_Bx2, ind_By1, ind_By2]::

               By2
        + ------------- +
        |               |
        |               |
    Bx1 |               | Bx2
        |               |
        |               |
        + ------------- +
               By1


Returns
-------
(2 * dim) list of numpy.ndarray of bool
    The length of list returned depends on the dimension of the mesh (= 2 x dim).
    And the length of each array containing the indices is equal to
    the number of cells in the mesh. For 1D, 2D and 3D
    tensor meshes, the returns take the following form:

    - *1D:* returns [ind_Bx1, ind_Bx2]
    - *2D:* returns [ind_Bx1, ind_Bx2, ind_By1, ind_By2]
    - *3D:* returns [ind_Bx1, ind_Bx2, ind_By1, ind_By2, ind_Bz1, ind_Bz2]

Examples
--------
Here, we construct a 4 by 3 cell 2D tensor mesh and return the indices
of the x and y-boundary cells. In this case there are 3 cells touching
each x-boundary, and there are 4 cells touching each y-boundary.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt

>>> hx = [1, 1, 1, 1]
>>> hy = [2, 2, 2]
>>> mesh = TensorMesh([hx, hy])
>>> ind_Bx1, ind_Bx2, ind_By1, ind_By2 = mesh.cell_boundary_indices

>>> ax = plt.subplot(111)
>>> mesh.plot_grid(ax=ax)
>>> ax.scatter(*mesh.cell_centers[ind_Bx1].T)
>>> plt.show()

[docstring: discretize.tensor_mesh.TensorMesh._repr_attributes (discretize/tensor_mesh.py, line 786)]
signature: def _repr_attributes(self):

Represent attributes of the mesh.

[docstring: discretize.tensor_mesh._slice_to_index (discretize/tensor_mesh.py, line 852)]
signature: def _slice_to_index(index_slice, end):

Generate indices from a slice.

Parameters
----------
index_slice : slice
    Slice for cell indices along a single dimension
end : int
    End of the slice. Will use this value as the stop in case the
    `index_slice.stop` is None.

Returns
-------
Generator
