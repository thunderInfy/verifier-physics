# Docstrings from pygimli/core/mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.core.mesh (pygimli/core/mesh.py, line 1)]
signature: module pygimli.core.mesh

Import and extensions of the core Mesh class.

[docstring: pygimli.core.mesh.__Mesh_unique_dataKeys (pygimli/core/mesh.py, line 14)]
signature: def __Mesh_unique_dataKeys(self):

Return unique data keys.

[docstring: pygimli.core.mesh.__Mesh_str (pygimli/core/mesh.py, line 38)]
signature: def __Mesh_str(self):

Return string representation for mesh.

[docstring: pygimli.core.mesh.__Mesh_createNodes__ (pygimli/core/mesh.py, line 66)]
signature: def __Mesh_createNodes__(self, posList):

Create nodes for all pos in posList.

[docstring: pygimli.core.mesh.__Mesh_createCells__ (pygimli/core/mesh.py, line 75)]
signature: def __Mesh_createCells__(self, cellList, marker=0):

Create cells for all cell in cellList.

[docstring: pygimli.core.mesh.__Mesh_createBoundaries__ (pygimli/core/mesh.py, line 91)]
signature: def __Mesh_createBoundaries__(self, boundaryList, marker=0):

Create boundaries for all boundary in boundaryList.

[docstring: pygimli.core.mesh.__addPLCs__ (pygimli/core/mesh.py, line 104)]
signature: def __addPLCs__(self, other):

Add another mesh or a list of points as a new PLC.

[docstring: pygimli.core.mesh.__MeshEntity_str (pygimli/core/mesh.py, line 120)]
signature: def __MeshEntity_str(self):

Return string representation for mesh entity.

[docstring: pygimli.core.mesh.__Node_str (pygimli/core/mesh.py, line 137)]
signature: def __Node_str(self):

Return string representation for node.

[docstring: pygimli.core.mesh.__Mesh_setVal (pygimli/core/mesh.py, line 146)]
signature: def __Mesh_setVal(self, key, val):

Index access to the mesh data.

Multiple arrays via matrix will be saved too.

[docstring: pygimli.core.mesh.__Mesh_getVal (pygimli/core/mesh.py, line 178)]
signature: def __Mesh_getVal(self, key):

Index access to the mesh data.

[docstring: pygimli.core.mesh.__MeshHoleMarkers__ (pygimli/core/mesh.py, line 241)]
signature: def __MeshHoleMarkers__(self):

Return list of hole markers.

[docstring: pygimli.core.mesh.__createSecondaryNodes__ (pygimli/core/mesh.py, line 250)]
signature: def __createSecondaryNodes__(self, n=3, verbose=False):

Create `n` equally distributed secondary nodes on the mesh boundaries.

This is useful to increase the accuracy of traveltime calculations.

Parameters
----------
n : int
    Number of secondary nodes (the default is 3).
verbose : bool
    Optionally output number of added nodes.

Returns
-------
pg.Mesh
    Copy of the given mesh with secondary nodes.

[docstring: pygimli.core.mesh.__Boundary_outside__ (pygimli/core/mesh.py, line 394)]
signature: def __Boundary_outside__(self):

Is the boundary is on the outside of the mesh.

[docstring: pygimli.core.mesh.__Mesh_findPaths__ (pygimli/core/mesh.py, line 407)]
signature: def __Mesh_findPaths__(self, bounds):

Find paths of connected boundaries.

Returns
-------
List of list of ids of connected nodes

[docstring: pygimli.core.mesh.__Mesh_cutBoundary__ (pygimli/core/mesh.py, line 491)]
signature: def __Mesh_cutBoundary__(self, marker, boundaryMarker=None):

Cut the mesh along a given inner boundary.

Cut the mesh along a given boundary and convert this inner boundary
to an outer. There will be new nodes to cut the connection between
neighbouring cells. The new boundary can have an optional boundaryMarker.

Restrictions
------------
    * 2D p1
    * one connected path at once
    * starting node need to be on an outer boundary
    * end node needs to be inside the mesh

TODO
----
    * remove restrictions

Arguments
---------
mesh: :gimliapi:`GIMLI::Mesh`
    2D
marker: int
    Marker for the boundary to be cut.
boundaryMarker: None
    If set to None, boundaryMarker set to marker.

Example
-------
[code block removed]

[docstring: pygimli.core.mesh.__Mesh__align__ (pygimli/core/mesh.py, line 652)]
signature: def __Mesh__align__(self, pnts):

Align 2D mesh along 3D coordinates.

Align a xy-mesh along xyz-coordinates.
x and y coordinates of the 2D mesh will be interpolated to x and y of pnts,
where depth y from the mesh will become z and preserves its values.

TODO
....
    * handle z coordinate if pnts contain z

Args
....
mesh: :gimliapi:`GIMLI::Mesh`
    2D mesh, assumed to be aligned along x-axis. Depth is y-axis.
pnts: [[x,y],] | [[dx, x, y],]
    * `shape[1] == 2`: Points that will be interpreted as xyz coordinates.
    * `shape[1] == 3`: interpreted as dx, x, y.
        Dx should start with <=0 max dx should be larger than
        `mesh.xmax() - mesh.xmin()`

[docstring: pygimli.core.mesh.__Mesh__swapOrientation__ (pygimli/core/mesh.py, line 709)]
signature: def __Mesh__swapOrientation__(self):

Swap orientation from one right-hand-side type into another.

- xyz (right, up, up) with z pointing upwards
- NED (North, East, Down) with z pointing downwards

[docstring: pygimli.core.mesh.__Mesh__copy (pygimli/core/mesh.py, line 721)]
signature: def __Mesh__copy(self):

Return copy of a mesh.

[docstring: pygimli.core.mesh.__Mesh__NED__ (pygimli/core/mesh.py, line 728)]
signature: def __Mesh__NED__(self):

Return NED copy of mesh.

[docstring: pygimli.core.mesh.__Mesh__midpoint__ (pygimli/core/mesh.py, line 737)]
signature: def __Mesh__midpoint__(self):

Return midpoint.

[docstring: pygimli.core.mesh.__Mesh__extent__ (pygimli/core/mesh.py, line 744)]
signature: def __Mesh__extent__(self, axis=None):

Return extent of mesh.

Parameters
----------
axis : str|int
    axis along to measure the extent
    0|'x' : x direction
    1|'y' : y direction
    2|'z' : z direction
    None|'max' : maximum of x, y, z
    -1|'d' : diagonal

Example
-------
>>> import numpy as np
>>> import pygimli.meshtools as mt
>>> m = mt.createGrid(3, 4, 2)
>>> print(m.extent())
3.0
>>> print(m.extent('x'))
2.0
>>> print(m.extent(2))
1.0
>>> print(np.round(m.extent('d'), 2))
3.74

[docstring: pygimli.core.mesh.__Mesh__populate__ (pygimli/core/mesh.py, line 787)]
signature: def __Mesh__populate__(self, prop: str, value):

Fill property of mesh with values from map or vector.

Arguments
---------
prop : str
    property to be filled, i.e. mesh[prop]
value : array|dict|map
    values to be sorted into field
    * full length (cellCount) array
    * array indexing into cell markers
    * map like [[1, 100], [2, 1000]]
    * dict like {1: 100, 2: 1000}
Return
------
field : array (length cellCount)

[docstring: pygimli.core.mesh.__Mesh__submesh__ (pygimli/core/mesh.py, line 823)]
signature: def __Mesh__submesh__(self, relation='=', **kwargs):

Select submesh according to keywords.

Parameters
----------
relation : str
    logical operation ["=", ">", "<"]
kwargs
    key:val pairs satisfying self[key] OP val

[docstring: pygimli.core.mesh.__Mesh__innerBoundaryCenters__ (pygimli/core/mesh.py, line 858)]
signature: def __Mesh__innerBoundaryCenters__(self):

Center of all inner boundaries (C1-constraints).

[docstring: pygimli.core.mesh.__Mesh__createH2__ (pygimli/core/mesh.py, line 871)]
signature: def __Mesh__createH2__(self):

Create a new refined mesh according to H2 criteria.
