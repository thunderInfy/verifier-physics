# Docstrings from discretize/tensor_cell.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.tensor_cell (discretize/tensor_cell.py, line 1)]
signature: module discretize.tensor_cell

Cell class for TensorMesh.

[docstring: discretize.tensor_cell.TensorCell (discretize/tensor_cell.py, line 7)]
signature: class TensorCell:

Representation of a cell in a TensorMesh.

Parameters
----------
h : (dim) numpy.ndarray
    Array with the cell widths along each direction. For a 2D mesh, it
    must have two elements (``hx``, ``hy``). For a 3D mesh it must have
    three elements (``hx``, ``hy``, ``hz``).
origin : (dim) numpy.ndarray
    Array with the coordinates of the origin of the cell, i.e. the
    bottom-left-frontmost corner.
index_unraveled : (dim) tuple
    Array with the unraveled indices of the cell in its parent mesh.
mesh_shape : (dim) tuple
    Shape of the parent mesh.

Examples
--------
Define a simple :class:`discretize.TensorMesh`.

>>> from discretize import TensorMesh
>>> mesh = TensorMesh([5, 8, 10])

We can obtain a particular cell in the mesh by its index:

>>> cell = mesh[3]
>>> cell
TensorCell(h=[0.2   0.125 0.1  ], origin=[0.6 0.  0. ], index=3, mesh_shape=(5, 8, 10))

And then obtain information about it, like its
:attr:`discretize.tensor_cell.TensorCell.origin`:

>>> cell.origin
array([0.6, 0. , 0. ])

Or its
:attr:`discretize.tensor_cell.TensorCell.bounds`:

>>> cell.bounds
array([0.6  , 0.8  , 0.   , 0.125, 0.   , 0.1  ])

We can also get its neighboring cells:

[code block removed]


Alternatively, we can iterate over all cells in the mesh with a simple
*for loop* or list comprehension:

>>> cells = [cell for cell in mesh]
>>> len(cells)
400

[docstring: discretize.tensor_cell.TensorCell.__repr__ (discretize/tensor_cell.py, line 76)]
signature: def __repr__(self):

Represent a TensorCell.

[docstring: discretize.tensor_cell.TensorCell.__eq__ (discretize/tensor_cell.py, line 86)]
signature: def __eq__(self, other):

Check if this cell is the same as other one.

[docstring: discretize.tensor_cell.TensorCell.h (discretize/tensor_cell.py, line 102)]
signature: def h(self):

Cell widths.

[docstring: discretize.tensor_cell.TensorCell.origin (discretize/tensor_cell.py, line 107)]
signature: def origin(self):

Coordinates of the origin of the cell.

[docstring: discretize.tensor_cell.TensorCell.index (discretize/tensor_cell.py, line 112)]
signature: def index(self):

Index of the cell in a TensorMesh.

[docstring: discretize.tensor_cell.TensorCell.index_unraveled (discretize/tensor_cell.py, line 119)]
signature: def index_unraveled(self):

Unraveled index of the cell in a TensorMesh.

[docstring: discretize.tensor_cell.TensorCell.mesh_shape (discretize/tensor_cell.py, line 124)]
signature: def mesh_shape(self):

Shape of the parent mesh.

[docstring: discretize.tensor_cell.TensorCell.dim (discretize/tensor_cell.py, line 129)]
signature: def dim(self):

Dimensions of the cell (1, 2 or 3).

[docstring: discretize.tensor_cell.TensorCell.center (discretize/tensor_cell.py, line 134)]
signature: def center(self):

Coordinates of the cell center.

Returns
-------
center : (dim) array
    Array with the coordinates of the cell center.

[docstring: discretize.tensor_cell.TensorCell.bounds (discretize/tensor_cell.py, line 147)]
signature: def bounds(self):

Bounds of the cell.

Coordinates that define the bounds of the cell. Bounds are returned in
the following order: ``x1``, ``x2``, ``y1``, ``y2``, ``z1``, ``z2``.

Returns
-------
bounds : (2 * dim) array
    Array with the cell bounds.

[docstring: discretize.tensor_cell.TensorCell.neighbors (discretize/tensor_cell.py, line 169)]
signature: def neighbors(self):

Indices for this cell's neighbors within its parent mesh.

Returns
-------
list of list of int

[docstring: discretize.tensor_cell.TensorCell.nodes (discretize/tensor_cell.py, line 189)]
signature: def nodes(self):

Indices for this cell's nodes within its parent mesh.

Returns
-------
list of int

[docstring: discretize.tensor_cell.TensorCell.edges (discretize/tensor_cell.py, line 213)]
signature: def edges(self):

Indices for this cell's edges within its parent mesh.

Returns
-------
list of int

[docstring: discretize.tensor_cell.TensorCell.faces (discretize/tensor_cell.py, line 309)]
signature: def faces(self):

Indices for cell's faces within its parent mesh.

Returns
-------
list of int

[docstring: discretize.tensor_cell.TensorCell.get_neighbors (discretize/tensor_cell.py, line 403)]
signature: def get_neighbors(self, mesh):

Return the neighboring cells in the mesh.

Parameters
----------
mesh : TensorMesh
    TensorMesh where the current cell lives.

Returns
-------
list of TensorCell
