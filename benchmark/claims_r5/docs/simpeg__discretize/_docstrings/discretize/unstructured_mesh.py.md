# Docstrings from discretize/unstructured_mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.unstructured_mesh (discretize/unstructured_mesh.py, line 1)]
signature: module discretize.unstructured_mesh

Module containing unstructured meshes for discretize.

[docstring: discretize.unstructured_mesh.SimplexMesh (discretize/unstructured_mesh.py, line 17)]
signature: class SimplexMesh(BaseMesh, SimplexMeshIO, InterfaceMixins):

Class for traingular (2D) and tetrahedral (3D) meshes.

Simplex is the abstract term for triangular like elements in an arbitrary dimension.
Simplex meshes are subdivided into trianglular (in 2D) or tetrahedral (in 3D)
elements. They are capable of representing abstract geometric surfaces, with widely
variable element sizes.

Parameters
----------
nodes : (n_nodes, dim) array_like of float
    Defines every node of the mesh.

simplices : (n_cells, dim+1) array_like of int
    This array defines the connectivity of nodes to form cells. Each element
    indexes into the `nodes` array. Each row defines which nodes make a given cell.
    This array is sorted along each row and then stored on the mesh.

Notes
-----
Only rudimentary checking of the input nodes and simplices is performed, only
checking for degenerate simplices who have zero volume. There are no checks for
overlapping cells, or for the quality of the mesh.

Examples
--------
Here we generate a basic 2D triangular mesh, by triangulating a rectangular domain.

>>> from discretize import SimplexMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib.tri as tri

First we define the nodes of our mesh

>>> X, Y = np.mgrid[-20:20:21j, -10:10:11j]
>>> nodes = np.c_[X.reshape(-1), Y.reshape(-1)]

Then we triangulate the nodes, here we use matplotlib, but you could also use
scipy's Delaunay, or any other triangular mesh generator. Essentailly we are
creating every node in the mesh, and a list of triangles/tetrahedrals defining which
nodes make of each cell.

>>> triang = tri.Triangulation(nodes[:, 0], nodes[:, 1])
>>> simplices = triang.triangles

Finally we can assemble them into a SimplexMesh

>>> mesh = SimplexMesh(nodes, simplices)
>>> mesh.plot_grid()
>>> plt.show()

[docstring: discretize.unstructured_mesh.SimplexMesh.simplices (discretize/unstructured_mesh.py, line 112)]
signature: def simplices(self):

The node indices for all simplexes of the mesh.

This array defines the connectivity of the mesh. For each simplex this array is
sorted by the node index.

Returns
-------
(n_cells, dim + 1) numpy.ndarray of int

[docstring: discretize.unstructured_mesh.SimplexMesh.neighbors (discretize/unstructured_mesh.py, line 125)]
signature: def neighbors(self):

The adjacancy graph of the mesh.

This array contains the adjacent cell index for each cell of the mesh. For each
cell the i'th neighbor is opposite the i'th node, across the i'th face. If a
cell has no neighbor in a particular direction, then it is listed as having -1.
This also implies that this is a boundary face.

Returns
-------
(n_cells, dim + 1) numpy.ndarray of int

[docstring: discretize.unstructured_mesh.SimplexMesh.transform_and_shift (discretize/unstructured_mesh.py, line 145)]
signature: def transform_and_shift(self):

The barycentric transformation matrix and shift.

Returns
-------
transform : (n_cells, dim, dim) numpy.ndarray
shift : (n_cells) numpy.ndarray

[docstring: discretize.unstructured_mesh.SimplexMesh._get_edge_surf_int_proj_mats (discretize/unstructured_mesh.py, line 717)]
signature: def _get_edge_surf_int_proj_mats(self, only_boundary=False, with_area=True):

Return the projection operators for integrating edges on each face.

Parameters
----------
only_boundary : bool, optional
    Whether to only operate on the boundary faces or not.
with_area : bool, optional
    Whether to include the face area.

Returns
-------
list of (3 * n_faces, n_edges) scipy.sparse.csr_matrix

[docstring: discretize.unstructured_mesh.SimplexMesh.cell_centers_tree (discretize/unstructured_mesh.py, line 790)]
signature: def cell_centers_tree(self):

A KDTree object built from the cell centers.

Returns
-------
scipy.spatial.KDTree

[docstring: discretize.unstructured_mesh.SimplexMesh.average_cell_to_node (discretize/unstructured_mesh.py, line 1044)]
signature: def average_cell_to_node(self):

Averaging matrix from cell centers to nodes.

The averaging operation uses a volume weighting scheme.

Returns
-------
(n_nodes, n_cells) scipy.sparse.csr_matrix

[docstring: discretize.unstructured_mesh.SimplexMesh.boundary_face_list (discretize/unstructured_mesh.py, line 1224)]
signature: def boundary_face_list(self):

Boolean array of faces that lie on the boundary of the mesh.

Returns
-------
(n_faces) numpy.ndarray of bool

[docstring: discretize.unstructured_mesh.SimplexMesh.__reduce__ (discretize/unstructured_mesh.py, line 1356)]
signature: def __reduce__(self):

Return the class and attributes necessary to reconstruct the mesh.
