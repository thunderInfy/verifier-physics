# Docstrings from anuga/abstract_2d_finite_volumes/basic_mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.abstract_2d_finite_volumes.basic_mesh (anuga/abstract_2d_finite_volumes/basic_mesh.py, line 1)]
signature: module anuga.abstract_2d_finite_volumes.basic_mesh

Basic_mesh -- minimal mesh for partitioning and parallel distribution.

Stores only nodes, triangles, boundary tags, and geo_reference.
All geometric arrays needed by the finite-volume solver (normals,
edge lengths, areas, radii, vertex_coordinates) are NOT computed here --
they are deferred to when each rank constructs its Parallel_domain from
the distributed submesh.

The neighbours array and centroid_coordinates are computed lazily on
first access, since they are needed by the partitioning algorithms.

[docstring: anuga.abstract_2d_finite_volumes.basic_mesh.Basic_mesh (anuga/abstract_2d_finite_volumes/basic_mesh.py, line 17)]
signature: class Basic_mesh:

Minimal mesh for partitioning and parallel distribution.

Unlike the full Mesh class (neighbour_mesh.Mesh), Basic_mesh skips
computation of normals, edge lengths, areas, radii, vertex_coordinates,
and edge_midpoint_coordinates at construction time.  Those arrays are
only needed by the finite-volume solver and will be computed later when
each MPI rank constructs its Parallel_domain from the distributed submesh.

neighbours and centroid_coordinates are computed lazily on first access
(needed by the partitioning algorithms).

If the triangulation was produced by the triangle library (via
create_mesh_from_regions / pmesh_to_basic_mesh), the pre-computed
triangle_neighbours array can be passed directly and the neighbour
structure is not recomputed from scratch.

Parameters
----------
nodes : array_like, shape (M, 2)
    Node x, y coordinates (relative to geo_reference).
triangles : array_like, shape (N, 3)
    Triangle vertex indices into nodes.
boundary : dict, optional
    Boundary tag dict mapping (triangle_id, edge_index) -> tag string.
    If None an empty dict is used.
geo_reference : Geo_reference, optional
    Coordinate origin and zone.  Defaults to Geo_reference().
triangle_neighbours : array_like, shape (N, 3), optional
    Pre-computed neighbour array (-1 for boundary edges), as produced
    by the triangle library.  If supplied the neighbour structure is
    assigned directly rather than recomputed.

[docstring: anuga.abstract_2d_finite_volumes.basic_mesh.Basic_mesh.neighbours (anuga/abstract_2d_finite_volumes/basic_mesh.py, line 91)]
signature: def neighbours(self):

(N, 3) int array of neighbour triangle indices (-1 = boundary).

[docstring: anuga.abstract_2d_finite_volumes.basic_mesh.Basic_mesh.centroid_coordinates (anuga/abstract_2d_finite_volumes/basic_mesh.py, line 116)]
signature: def centroid_coordinates(self):

(N, 2) float array of triangle centroid x, y coordinates.

[docstring: anuga.abstract_2d_finite_volumes.basic_mesh.Basic_mesh.reorder (anuga/abstract_2d_finite_volumes/basic_mesh.py, line 132)]
signature: def reorder(self, new_order, in_place=True):

Reorder triangles by a permutation array.

Called by partition_mesh after computing the partition ordering.

Parameters
----------
new_order : array_like of int, length N
    Permutation of 0..N-1 giving the new triangle ordering.
in_place : bool
    If True (default) reorder this mesh in-place and return self.
    If False return a new Basic_mesh sharing the nodes array.

Returns
-------
Basic_mesh

[docstring: anuga.abstract_2d_finite_volumes.basic_mesh.rectangular_basic_mesh (anuga/abstract_2d_finite_volumes/basic_mesh.py, line 200)]
signature: def rectangular_basic_mesh(m, n, len1=1.0, len2=1.0, origin=(0.0, 0.0)):

Create a Basic_mesh from a rectangular grid (2*m*n triangles).

Parameters
----------
m, n : int
    Number of cells in x and y directions.
len1, len2 : float
    Physical dimensions in x and y.
origin : (float, float)
    Bottom-left corner coordinates.

Returns
-------
Basic_mesh with 2*m*n triangles and (m+1)*(n+1) nodes.

[docstring: anuga.abstract_2d_finite_volumes.basic_mesh.rectangular_cross_basic_mesh (anuga/abstract_2d_finite_volumes/basic_mesh.py, line 224)]
signature: def rectangular_cross_basic_mesh(m, n, len1=1.0, len2=1.0, origin=(0.0, 0.0)):

Create a Basic_mesh from a rectangular-cross grid (4*m*n triangles).

Parameters
----------
m, n : int
    Number of cells in x and y directions.
len1, len2 : float
    Physical dimensions in x and y.
origin : (float, float)
    Bottom-left corner coordinates.

Returns
-------
Basic_mesh with 4*m*n triangles and (m+1)*(n+1) + m*n nodes.

[docstring: anuga.abstract_2d_finite_volumes.basic_mesh.basic_mesh_from_mesh_file (anuga/abstract_2d_finite_volumes/basic_mesh.py, line 248)]
signature: def basic_mesh_from_mesh_file(mesh_filename, verbose=False):

Read a .tsh or .msh mesh file and return a Basic_mesh.

Vertex attributes and triangle region tags stored in the file are attached
to the returned object as extra instance attributes so the caller does not
need to re-open the file.

Parameters
----------
mesh_filename : str or Path
    Path to the mesh file (.tsh or .msh format).
verbose : bool, optional
    If True, print progress and summary messages. Default False.

Returns
-------
Basic_mesh
    The mesh object, with the following additional instance attributes:

    ``vertex_attributes`` : numpy.ndarray, shape (M, n) or None
        Per-vertex attribute values in the same row order as
        ``bm.nodes``.  None when the file contains no attributes.
    ``vertex_attribute_titles`` : list of str
        Column names for ``vertex_attributes``; empty list when None.
    ``triangle_tags`` : list of str
        Region tag string for each triangle (length N); empty list when
        the file contains no region tags.

Examples
--------
>>> bm = basic_mesh_from_mesh_file('my_mesh.tsh', verbose=True)
>>> elev_idx = bm.vertex_attribute_titles.index('elevation')
>>> elevation = bm.vertex_attributes[:, elev_idx]
