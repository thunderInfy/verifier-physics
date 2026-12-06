# Docstrings from anuga/abstract_2d_finite_volumes/neighbour_mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1)]
signature: module anuga.abstract_2d_finite_volumes.neighbour_mesh

Classes implementing general 2D triangular mesh with neighbour structure.

This structure is purely geometrical. Anything relating to quantities
or timestepping is implemented in subclass domain.py.

Ole Nielsen, Stephen Roberts, Duncan Gray, Christopher Zoppou
Geoscience Australia, 2004

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 21)]
signature: class Mesh(General_mesh):

Collection of triangular elements (purely geometric)

A triangular element is defined in terms of three vertex ids,
ordered counter clock-wise,
each corresponding to a given coordinate set.
Vertices from different elements can point to the same
coordinate set.

Coordinate sets are implemented as an N x 2 numeric array containing
x and y coordinates.


To instantiate:
   Mesh(coordinates, triangles)

where

  coordinates is either a list of 2-tuples or an Mx2 numeric array of
  floats representing all x, y coordinates in the mesh.

  triangles is either a list of 3-tuples or an Nx3 numeric array of
  integers representing indices of all vertices in the mesh.
  Each vertex is identified by its index i in [0, M-1].


Example:
    a = [0.0, 0.0]
    b = [0.0, 2.0]
    c = [2.0,0.0]
    e = [2.0, 2.0]

    points = [a, b, c, e]
    triangles = [ [1,0,2], [1,2,3] ]   #bac, bce
    mesh = Mesh(points, triangles)

    #creates two triangles: bac and bce


Mesh takes the optional third argument boundary which is a
dictionary mapping from (element_id, edge_id) to boundary tag.
The default value is None which will assign the default_boundary_tag
as specified in config.py to all boundary edges.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.__init__ (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 72)]
signature: def __init__(self, coordinates, triangles, boundary=None, tagged_elements=None, geo_reference=None, use_inscribed_circle=False, triangle_neighbours=None, triangle_neighbour_edges=None, verbose=False):

Build Mesh

    Input x,y coordinates (sequence of 2-tuples or Mx2 numeric array of floats)
    triangles (sequence of 3-tuples or Nx3 numeric array of non-negative integers).

triangle_neighbours: optional (N, 3) integer array of neighbouring triangle
    indices (-1 for boundary edges), as produced by the triangle library
    (available from Pmesh.tri_mesh.triangle_neighbors). If provided,
    the neighbour structure is not recomputed from the triangles.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.build_neighbour_structure_python (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 192)]
signature: def build_neighbour_structure_python(self):

Update all registered triangles to point to their neighbours.

Also, keep a tally of the number of boundaries for each triangle

Postconditions:
  neighbours and neighbour_edges is populated
  number_of_boundaries integer array is defined.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.build_neighbour_structure (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 254)]
signature: def build_neighbour_structure(self, triangle_neighbours=None, triangle_neighbour_edges=None):

Update all registered triangles to point to their neighbours.

Also, keep a tally of the number of boundaries for each triangle

If triangle_neighbours is provided (an (N, 3) integer array of
neighbouring triangle indices, -1 for boundary edges, as produced
by the triangle library or the mesh factory Cython functions), the
neighbour structure is assigned directly rather than recomputed from
the triangles.

If triangle_neighbour_edges is also provided (an (N, 3) integer array
giving, for each edge of each triangle, the edge index of the
corresponding neighbour that connects back — -1 for boundary edges),
it is assigned directly, skipping the reverse-lookup loop entirely.
This is valid for structured meshes where the pattern is known
analytically (e.g. rectangular and rectangular-cross meshes).

Postconditions:
  neighbours and neighbour_edges is populated
  number_of_boundaries integer array is defined.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.build_surrogate_neighbour_structure (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 302)]
signature: def build_surrogate_neighbour_structure(self):

Build structure where each triangle edge points to its neighbours
if they exist. Otherwise point to the triangle itself.

The surrogate neighbour structure is useful for computing gradients
based on centroid values of neighbours.

Precondition: Neighbour structure is defined
Postcondition:
  Surrogate neighbour structure is defined:
  surrogate_neighbours: i0, i1, i2 where all i_k >= 0 point to
  triangles.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.build_boundary_dictionary (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 325)]
signature: def build_boundary_dictionary(self, boundary=None):

Build or check the dictionary of boundary tags.
self.boundary is a dictionary of tags,
keyed by volume id and edge:
{ (id, edge): tag, ... }

Postconditions:
self.boundary is defined.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.build_tagged_elements_dictionary (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 349)]
signature: def build_tagged_elements_dictionary(self, tagged_elements=None):

Build the dictionary of element tags.
self.tagged_elements is a dictionary of element arrays,
keyed by tag:
{ (tag): [e1, e2, e3..] }

Postconditions:
   self.element_tag is defined

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.build_boundary_neighbours (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 374)]
signature: def build_boundary_neighbours(self):

Traverse boundary and
enumerate neighbour indices from -1 and
counting down.

Precondition:
    self.boundary is defined.
Post condition:
    neighbours array has unique negative indices for boundary
    boundary_segments array imposes an ordering on segments
    (not otherwise available from the dictionary)

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_boundary_tags (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 438)]
signature: def get_boundary_tags(self):

Return list of available boundary tags
        

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_boundary_polygon (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 449)]
signature: def get_boundary_polygon(self, verbose=False):

Return bounding polygon for mesh (counter clockwise)

Using the mesh boundary, derive a bounding polygon for this mesh.
If multiple vertex values are present (vertices stored uniquely),
the algorithm will select the path that contains the entire mesh.

All points are in absolute UTM coordinates

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.check_integrity (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 600)]
signature: def check_integrity(self):

Check that triangles are internally consistent e.g.
that area corresponds to edgelengths, that vertices
are arranged in a counter-clockwise order, etc etc
Neighbour structure will be checked by class Mesh

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_lone_vertices (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 831)]
signature: def get_lone_vertices(self):

Return a list of vertices that are not connected to any triangles.

        

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_centroid_coordinates (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 837)]
signature: def get_centroid_coordinates(self, absolute=False):

Return all centroid coordinates.
Return all centroid coordinates for all triangles as an Nx2 array
(ordered as x0, y0 for each triangle)

Boolean keyword argument absolute determines whether coordinates
are to be made absolute by taking georeference into account
Default is False as many parts of ANUGA expects relative coordinates.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_radii (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 855)]
signature: def get_radii(self):

Return all radii.
Return radius of inscribed cirle for all triangles

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.statistics (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 863)]
signature: def statistics(self, nbins=10):

Return a string containing statistics about the mesh such as
number of triangles, extent in x and y, area min/max,
histogram of areas, number of boundary segments and
available boundary tags.

Keyword arguments:
nbins -- number of bins to use for area histogram (default 10)

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_triangle_containing_point (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 946)]
signature: def get_triangle_containing_point(self, point):

Return triangle id for triangle containing specified point (x,y)

If point isn't within mesh, raise exception.

Uses a brute-force O(N) scan for the first few calls.  After
_SPATIAL_INDEX_THRESHOLD calls a MeshQuadtree spatial index is built
and used for all subsequent queries.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_triangle_near_point (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 984)]
signature: def get_triangle_near_point(self, point, tolerance=1e+20):

Function to get the index of the triangle nearest to a point (as measured by distance to
centroid of the triangles).

@param point A single point (absolute units)
@param tolerance Raise an exception if "nearest" point is further that tolerance from the domain

@return The index of the triangle "nearest" to point.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_triangles_inside_polygon (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1008)]
signature: def get_triangles_inside_polygon(self, polygon, verbose=False):

Return triangle ids for triangles whose centroid is inside given polygon
        

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_intersecting_segments (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1025)]
signature: def get_intersecting_segments(self, polyline, use_cache=False, verbose=False):

Find edges intersected by polyline

Input:
    polyline - list of points forming a segmented line
    use_cache
    verbose

Output:
    list of instances of class Triangle_intersection

The polyline may break inside any triangle causing multiple
segments per triangle - consequently the same triangle may
appear in several entries.

If a polyline segment coincides with a triangle edge,
the the entire shared segment will be used.
Onle one of the triangles thus intersected will be used and that
is the first one encountered.

Intersections with single vertices are ignored.

Resulting segments are unsorted

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_triangle_neighbours (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1072)]
signature: def get_triangle_neighbours(self, tri_id):

Given a triangle id, Return an array of the
3 neighbour triangle id's.

Negative returned triangle id's represent a boundary as a neighbour.

If the given triangle id is bad, return an empty list.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.get_interpolation_object (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1087)]
signature: def get_interpolation_object(self):

Get object I that will allow linear interpolation using this mesh

This is a time consuming process but it needs only to be
once for the mesh.

Interpolation can then be done using

result = I.interpolate_block(vertex_values, interpolation_points)

where vertex values have been obtained from a quantity using
vertex_values, triangles = self.get_vertex_values()

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.reorder (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1116)]
signature: def reorder(self, new_order=None, in_place=True, original_method=False, verbose=False):

Reorder the mesh using new_order which is a list or int array of length number of triangles which
defines a permutation of triangle numbering.

param new_order: list or int array of length number of triangles which
defines a permutation of triangle numbering.
param in_place: if True, the original mesh will be modified. Be careful with this as
it will modify the original mesh and all references to it. If False, a new mesh will be
created and returned, and the original mesh will not be modified.
param original_method: if True, the original method of reordering will be used,
which is simpler but less efficient. If False, the new method will be used.
param verbose: if True, print verbose output during reordering.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.save_to_file (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1233)]
signature: def save_to_file(self, filename):

Save the mesh geometry to a TSH or MSH file.

Writes vertices, triangles (with neighbour links and region tags), and
boundary segments.  The outline section (regions, holes, max areas) is
left empty because that information belongs to the mesh generator
(pmesh) and is not retained in the runtime Mesh object.

Parameters
----------
filename : str
    Output path.  Must end in ``.tsh`` (ASCII) or ``.msh`` (NetCDF).

Examples
--------
>>> mesh.save_to_file('my_mesh.tsh')
>>> mesh.save_to_file('my_mesh.msh')

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Mesh.save_mesh_to_tsh (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1291)]
signature: def save_mesh_to_tsh(self, filename):

Deprecated — use :meth:`save_to_file` instead.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.Triangle_intersection (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1300)]
signature: class Triangle_intersection:

Store information about line segments intersecting a triangle

Attributes are

    segment: Line segment intersecting triangle [[x0,y0], [x1, y1]]
    normal: [a,b] right hand normal to segment
    length: Length of intersecting segment
    triangle_id: id (in mesh) of triangle being intersected

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh._get_intersecting_segments (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1336)]
signature: def _get_intersecting_segments(V, N, line, verbose=False):

Find edges intersected by line

Input:
    V: Vertex coordinates as obtained by mesh.get_vertex_coordinates()
    N: Number of triangles in mesh
    line - list of two points forming a segmented line
    verbose
Output:
    list of instances of class Triangle_intersection

This method is used by the public method
get_intersecting_segments(self, polyline) which also contains
more documentation.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.get_intersecting_segments (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1488)]
signature: def get_intersecting_segments(V, N, polyline, verbose=False):

Internal function to find edges intersected by Polyline

Input:
    V: Vertex coordinates as obtained by mesh.get_vertex_coordinates()
    N: Number of triangles in mesh
    polyline - list of points forming a segmented line
    verbose
Output:
    list of instances of class Triangle_intersection

This method is used by the public method
get_intersecting_segments(self, polyline) which also contains
more documentation.

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.segment_midpoints (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1534)]
signature: def segment_midpoints(segments):

Calculate midpoints of all segments

Inputs:
   segments: List of instances of class Segment

Ouputs:
   midpoints: List of points

[docstring: anuga.abstract_2d_finite_volumes.neighbour_mesh.get_boundary_polygon (anuga/abstract_2d_finite_volumes/neighbour_mesh.py, line 1555)]
signature: def get_boundary_polygon(self, verbose=False):

Return bounding polygon for mesh (counter clockwise)

Using the mesh boundary, derive a bounding polygon for this mesh.
If multiple vertex values are present (vertices stored uniquely),
the algorithm will select the path that contains the entire mesh.

All points are in absolute UTM coordinates
