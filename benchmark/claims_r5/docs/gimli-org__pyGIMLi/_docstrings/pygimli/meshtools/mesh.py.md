# Docstrings from pygimli/meshtools/mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.meshtools.mesh (pygimli/meshtools/mesh.py, line 1)]
signature: module pygimli.meshtools.mesh

General mesh generation and maintenance.

[docstring: pygimli.meshtools.mesh.createMesh (pygimli/meshtools/mesh.py, line 8)]
signature: def createMesh(poly, quality=32, area=0.0, smooth=None, switches=None, verbose=False, **kwargs):

Create a mesh for a given PLC or point list.

The mesh is created by :term:`triangle` or :term:`tetgen` if the
pgGIMLi support for these mesh generators is installed.
A PLC needs to contain nodes and boundaries and should be valid
in the sense that the boundaries are non-intersecting.

If poly is a list of coordinates, a simple Delaunay mesh with a convex hull
will be created. Quality and area arguments are ignored for this case to
create a mesh with one node for each coordinate position.

Parameters
----------
poly: :gimliapi:`GIMLI::Mesh` or list or ndarray
    * 2D or 3D GIMli mesh that contains the PLC.
    * 2D mesh needs edges
    * 3D mesh needs a plc and tetgen as system component
    * List of x y pairs [[x0, y0], ... ,[xN, yN]]
    * ndarray [x_i, y_i]
    * PLC or list of PLCs

quality: float
    2D triangle quality sets a minimum angle constraint.
    Be careful with values above 34 degrees.
    3D tetgen quality. Be careful with values below 1.12.

area: float
    Maximum element size (global). 2D maximum triangle size in m*²,
    3D maximum tetrahedral size in m³.

smooth: tuple
    [smoothing algorithm, number of iterations]
    0: no smoothing
    1: node center
    2: weighted node center

    If smooth is just set to True then [1, 4] is chosen.

switches: str
    Set additional triangle command switches.
    https://www.cs.cmu.edu/~quake/triangle.switch.html

Additional Args
---------------
preserveBoundary: bool
    Preserver boundary nodes, no more nodes on boundaries.
syscall: bool [None]
    If None, try system call to tetgen first,
    then fall back to pv-python tetgen wrapper.
    If True or False, only try system call to tetgen
    or pv-python tetgen wrapper, respectively.

Returns
-------
mesh: :gimliapi:`GIMLI::Mesh`

Examples
--------
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> rect = mt.createRectangle(start=[0, 0], end=[4, 1])
>>> ax, _ = pg.show(mt.createMesh(rect, quality=10))
>>> ax, _ = pg.show(mt.createMesh(rect, quality=33))
>>> ax, _ = pg.show(mt.createMesh(rect, quality=33, area=0.01))
>>> pg.wait()

[docstring: pygimli.meshtools.mesh.createMeshTetgen (pygimli/meshtools/mesh.py, line 166)]
signature: def createMeshTetgen(plc, quality=1.5, area=0, preserveBoundary=False, syscall=True, verbose=False, **kwargs):

Create a tetgen wrapper.

Arguments
---------
plc: :gimliapi:`GIMLI::Mesh`
    Input mesh containing the PLC. Needs to contain nodes and boundaries.
quality: float
    Tetgen quality. Be careful with values below 1.12.
area: float
    Maximum volume of tetrahedra.
preserveBoundary: bool
    If True, preserves the boundary of the input mesh.
syscall: bool
    If True, uses the system call to tetgen.
    If False, uses the tetgen Python wrapper.
verbose: bool
    If True, enables verbose output.

TODO
----
    * translate default params -> kwargs to superseed switches for
    python wrapper
    * direct conversion of PLC to tetgen input format
    for direct python wrapper without file usage. Need to be implemented
    in the tetgen python wrapper first.

[docstring: pygimli.meshtools.mesh.checkMeshConsistency (pygimli/meshtools/mesh.py, line 266)]
signature: def checkMeshConsistency(mesh):

Check mesh for consistency.

* Checks if all nodes are used in cells.
* Checks if all outer boundaries have only a left cell.
* Checks if all outer boundaries normal vector points outward.

Arguments
---------
mesh: :gimliapi:`GIMLI::Mesh`
    Mesh to be checked.

Returns
-------
bool
    True if mesh is consistent, False otherwise.

[docstring: pygimli.meshtools.mesh.createMeshFromHull (pygimli/meshtools/mesh.py, line 307)]
signature: def createMeshFromHull(mesh, fixNodes=None, **kwargs):

Create a new 2D triangular mesh from the boundaries of mesh.

Parameters
----------
mesh: :gimliapi:`GIMLI::Mesh`
    Input mesh.
fixNodes: iterable (int)
    Nodes (IDs) from the input mesh that should be part of the new mesh.

Keyword Arguments
-----------------
**kwargs: dict
    Forwarded to :py:mod:`pygimli:meshtools:createMesh`.

Returns
-------
mesh: :gimliapi:`GIMLI::Mesh`, List of fixed nodes
    Returning mesh. If fixed nodes are requested,
    a list of the new IDs are returned in advance.

[docstring: pygimli.meshtools.mesh.refineQuad2Tri (pygimli/meshtools/mesh.py, line 353)]
signature: def refineQuad2Tri(mesh, style=1):

Refine mesh of quadrangles into a mesh of triangle cells.

    TODO mixed meshes

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    Mesh containing quadrangle cells.

style: int [1]
    * 1 bisect each quadrangle into 2 triangles
    * 2 cross-sect each quadrangle into 4 triangles

Returns
-------
ret : :gimliapi:`GIMLI::Mesh`
    Mesh containing triangle cells.

Examples
--------
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> quads = pg.createGrid(range(10), range(10))
>>> ax, _ = pg.show(quads)
>>> ax, _ = pg.show(mt.refineQuad2Tri(quads, style=1))
>>> ax, _ = pg.show(mt.refineQuad2Tri(quads, style=2))
>>> pg.wait()

[docstring: pygimli.meshtools.mesh.refineHex2Tet (pygimli/meshtools/mesh.py, line 448)]
signature: def refineHex2Tet(mesh, style=1):

Refine mesh of hexahedra into a mesh of tetrahedra.

TODO
----
* mixed meshes (needed to ensure consistent face diagonal for
    nonstructured hex grids .. if such exists)

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    Mesh containing hexrahedron cells, e.g., from a grid.

style: int [1]
    * 1 bisect each hexahedron int 6 tetrahedrons
        (less numerical quality but no problems due to diagonal face split)
    * 2 bisect each hexahedron int 5 tetrahedrons
        (leads to inconsistent meshes. Neighboring cell have different face
        split diagonal. Might be fixable by rotating the split order
        depending on coordinates for every 2nd split)

Returns
-------
ret : :gimliapi:`GIMLI::Mesh`
    Mesh containing tetrahedrons cells.

Examples
--------
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> hex = pg.createGrid(2, 2, 2)
>>> print(hex)
Mesh: Nodes: 8 Cells: 1 Boundaries: 6
>>> tet = mt.refineHex2Tet(hex, style=1)
>>> print(tet)
Mesh: Nodes: 8 Cells: 6 Boundaries: 12
>>> tet = mt.refineHex2Tet(hex, style=2)
>>> print(tet)
Mesh: Nodes: 8 Cells: 5 Boundaries: 12

[docstring: pygimli.meshtools.mesh.extrudeMesh (pygimli/meshtools/mesh.py, line 566)]
signature: def extrudeMesh(mesh, a, **kwargs):

Extrude mesh to a higher dimension.

Generates a 2D mesh by extruding a 1D mesh along y-coordinate using quads.
We assume a 2D mesh here consisting of nodes and edges.
The marker of nodes are extruded as edges with the same marker.
The marker of the edges are extruded as cells with same marker.
Optionally all y-coordinates can be adjusted to become equal at the end

Generates a three-dimensional mesh by extruding a two-dimensional mesh
along the z-coordinate transforming triangles into triangular prisms or
quads into hexahedrons.
3D cell markers are set from 2D cell marker.
The boundary marker for the side boundaries are set from edge markers.

TODO
----
    * document and test marker setting from the core

Parameters
----------
mesh: :gimliapi:`GIMLI::Mesh`
    Input mesh
a: iterable (float)
    Additional coordinate to extrude into.

Keyword Arguments
-----------------
adjustBottom: bool [False]
    Adjust all nodes such that the bottom of the mesh has a constant depth
    (only 2D)

Returns
-------
mesh: :gimliapi:`GIMLI::Mesh`
    Returning mesh of +1 dimension

Examples
--------
>>> import numpy as np
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> topo = [[x, 1.0 + np.cos(2 * np.pi * 1/30 * x)] for x in range(31)]
>>> m1 = mt.createPolygon(topo)
>>> m1.setBoundaryMarkers(range(m1.boundaryCount()))

>>> m = mt.extrudeMesh(m1, a=-(np.geomspace(1, 5, 8)-1.0))
>>> _ = pg.show(m, m.cellMarkers(), showMesh=True)
>>> m = mt.extrudeMesh(m1, a=-(np.geomspace(1, 5, 8)-1.0),
...                    adjustBottom=True)
>>> _ = pg.show(m, m.cellMarkers(), showMesh=True)

[docstring: pygimli.meshtools.mesh.convert (pygimli/meshtools/mesh.py, line 642)]
signature: def convert(mesh, verbose=False):

Convert mesh from foreign formats.
    

[docstring: pygimli.meshtools.mesh.convertMeshioMesh (pygimli/meshtools/mesh.py, line 653)]
signature: def convertMeshioMesh(mesh, verbose=False):

Convert mesh from meshio object.

See https://pypi.org/project/meshio/1.8.9/

TODO
    * test for 3D mesh
    * test and improve if needed

[docstring: pygimli.meshtools.mesh.fromSubsurface (pygimli/meshtools/mesh.py, line 701)]
signature: def fromSubsurface(obj, order='C', verbose=False):

Convert subsurface object to pygimli mesh.

See more: https://github.com/softwareunderground/subsurface

Order refers to np.flatten(order) strategy for structured cell data
arrangement, e.g., use 'F' (Fortran style) for gempy meshes.
Default is 'C'-Style.

Testet objects so far:

* TriSurf
* UnstructuredData (3D Boundary from TriSurf)
* StructuredData (3D cell centered voxel)

TODO
----
    * more testing
    * 2D
    * other Objects that are not tested before or known to be not working

Args
----
obj: obj
    Subsurface obj, mesh object

order: str ['C']
    Flatten style for structured data attributes. See above.

verbose: boolean [False]
    Be verbose during import.

Returns
-------
mesh: :gimliapi:`GIMLI::Mesh`

[docstring: pygimli.meshtools.mesh.toSubsurface (pygimli/meshtools/mesh.py, line 784)]
signature: def toSubsurface(mesh, verbose=False):

Create a subsurface object from pygimli mesh.

Testet objects so far:

Creates Subsurface.TriSurf from 3D triangle boundaries

TODO
----
    * more testing
    * 2D
    * other Objects that are not tested before or known to be not working

Args
----
mesh: :gimliapi:`GIMLI::Mesh`

verbose: boolean [False]
    Be verbose during import.

Returns
-------
Subsurface object depending on input mesh

[docstring: pygimli.meshtools.mesh.readGmsh (pygimli/meshtools/mesh.py, line 842)]
signature: def readGmsh(fName, verbose=False, precision=None):

Read :term:`Gmsh` ASCII file and return instance of GIMLI::Mesh class.

Parameters
----------
fName : string
    Filename of the file to read (\\*.msh). The file must conform
    to the `MSH ASCII file version 2
    <https://gmsh.info/doc/texinfo/gmsh.html#MSH-file-format-version-2-_0028Legacy_0029>`_ format
verbose : boolean, optional
    Be verbose during import. Default: False
precision : None|int, optional
    If not None, then round off node coordinates to the provided number of
    digits using numpy.round. This is useful in case that nodes are
    accessed using their coordinates, in which case numerical discrepancies
    can occur.

Notes
-----
Physical groups specified in Gmsh are interpreted as follows:

- Points with the physical number 99 are interpreted as sensors. Note that
  physical point groups are ordered with respect to the node tag. E.g.
  "Physical Point (99) = {50, 34};" and "Physical Point (99) = {34, 50};"
  will yield the same mesh. This must be taken into account when
  defining measurement configurations using electrodes defined in GMSH
  using marker 99.
- ERT only: Points with markers 999 and 1000 are used to mark calibration
  and reference nodes.
- Physical Lines and Surfaces define boundaries in 2D and 3D, respectively.
    - Physical Number 1: Homogeneous Neumann condition
    - Physical Number 2: Mixed boundary condition
    - Physical Number 3: Homogeneous Dirichlet condition
    - Physical Number 4: Dirichlet condition
- Physical Surfaces and Volumes define regions in 2D and 3D, respectively.
    - Physical Number 1: No inversion region
    - Physical Number >= 2: Inversion region

Examples
--------
>>> import tempfile, os
>>> from pygimli.meshtools import readGmsh
>>> gmsh = '''
... $MeshFormat
... 2.2 0 8
... $EndMeshFormat
... $Nodes
... 3
... 1 0 0 0
... 2 0 1 0
... 3 1 1 0
... $EndNodes
... $Elements
... 7
... 1 15 2 0 1 1
... 2 15 2 0 2 2
... 3 15 2 0 3 3
... 4 1 2 0 1 2 3
... 5 1 2 0 2 3 1
... 6 1 2 0 3 1 2
... 7 2 2 0 5 1 2 3
... $EndElements
... '''
>>> fName = tempfile.mktemp()
>>> with open(fName, "w") as f:
...     f.writelines(gmsh)
>>> mesh = readGmsh(fName)
>>> print(mesh)
Mesh: Nodes: 3 Cells: 1 Boundaries: 3
>>> os.remove(fName)

[docstring: pygimli.meshtools.mesh.readTriangle (pygimli/meshtools/mesh.py, line 1081)]
signature: def readTriangle(fName, verbose=False):

Read :term:`Triangle` :cite:`Shewchuk96b` mesh.

Read :term:`Triangle` :cite:`Shewchuk96b` ASCII mesh files and return an
instance of GIMLI::Mesh class.
See: ://www.cs.cmu.edu/~quake/triangle.html

Parameters
----------
fName : string
    Filename of the file to read (\\*.n, \\*.e)

verbose : boolean, optional
    Be verbose during import.

[docstring: pygimli.meshtools.mesh.readTetgen (pygimli/meshtools/mesh.py, line 1102)]
signature: def readTetgen(fName, comment='#', verbose=False, defaultCellMarker=0, loadFaces=True, quadratic=False):

Read and convert a mesh from the basic :term:`Tetgen` output.

Read :term:`Tetgen` :cite:`Si2004` ASCII files and return instance
of :gimliapi:`GIMLI::Mesh` class.
See: http://tetgen.org/

Parameters
----------

fName: str
    Base name of the tetgen output, without ending. All additional files
    (.node, .ele and .face) need to have the same basename.

comment: str ('#')
    String consisting of all symbols indicating a comment in the input
    files. Standard for tetgen files is the '#'.

verbose: boolean (True)
    Enables console output during the import process.

defaultCellMarker: int (0)
    :term:`Tetgen` files can contain cell markers, but do not have to.
    If no markers are found, the given integer is used.

loadFaces:
    Optional decision whether the faces of :term:`Tetgen` output (.face)
    are loaded or not. Note that without the -f in during the tetgen call,
    the faces in the .face file will only contain the faces of the original
    input poly file and not all faces. If only a part of the faces are
    imported, a createNeighborInfos call of the mesh will fail.

quadratic: boolean (False)
    Returns a P2 (quadratic) refined mesh when True (to be removed, as soon
    as direct import of quadratic meshes is possible).

Returns
-------
mesh: :gimliapi:`GIMLI::Mesh`

[docstring: pygimli.meshtools.mesh.readHydrus2dMesh (pygimli/meshtools/mesh.py, line 1240)]
signature: def readHydrus2dMesh(fileName='MESHTRIA.TXT'):

Import mesh from Hydrus2D.

Parameters
----------
fName : str, optional
    Filename of Hydrus output file.

See Also
--------
readHydrus3dMesh : Similar routine for three-dimensional meshes.

References
----------
.. http://www.pc-progress.com/en/Default.aspx?h3d-description

[docstring: pygimli.meshtools.mesh.readHydrus3dMesh (pygimli/meshtools/mesh.py, line 1289)]
signature: def readHydrus3dMesh(fileName='MESHTRIA.TXT'):

Import mesh from Hydrus3D.

Parameters
----------
fName : str, optional
    Filename of Hydrus output file.

See Also
--------
readHydrus2dMesh : Similar routine for two-dimensional meshes.

References
----------
.. http://www.pc-progress.com/en/Default.aspx?h3d-description

[docstring: pygimli.meshtools.mesh.readHydrusMeshV3 (pygimli/meshtools/mesh.py, line 1343)]
signature: def readHydrusMeshV3(fileName):

Import mesh from Hydrus3D. File Version 3.

TODO:
----
* 3D

Parameters
----------
fileName : str
    Filename of Hydrus output file.

[docstring: pygimli.meshtools.mesh.readGambitNeutral (pygimli/meshtools/mesh.py, line 1447)]
signature: def readGambitNeutral(fileName, verbose=False):

Import Gambit Neutral meshes *.neu.

See. https://www.sharcnet.ca/Software/Gambit/html/users_guide/ug01.htm

Not fully implemented. If needed, we can improve this importer just send us
an example file.

Parameters
----------
fName : string
    Filename of the file to read (\\*.n, \\*.e \\*.f)

verbose : boolean, optional
    Be verbose during import.

[docstring: pygimli.meshtools.mesh.readMeshIO (pygimli/meshtools/mesh.py, line 1505)]
signature: def readMeshIO(fileName, verbose=False):

Generic mesh read using meshio. (https://github.com/nschloe/meshio)
    

[docstring: pygimli.meshtools.mesh.convertHDF5Mesh (pygimli/meshtools/mesh.py, line 1516)]
signature: def convertHDF5Mesh(h5Mesh, group='mesh', indices='cell_indices', pos='coordinates', cells='topology', marker='values', marker_default=0, dimension=3, verbose=True, useFenicsIndices=False):

Converts instance of a hdf5 mesh to a :gimliapi:`GIMLI::Mesh`.

For full documentation please see :py:mod:`pygimli:meshtools:readHDF5Mesh`.

[docstring: pygimli.meshtools.mesh.readHDF5Mesh (pygimli/meshtools/mesh.py, line 1574)]
signature: def readHDF5Mesh(fileName, group='mesh', indices='cell_indices', pos='coordinates', cells='topology', marker='values', marker_default=0, dimension=3, verbose=True, useFenicsIndices=False):

Function for loading a mesh from HDF5 file format.

Returns an instance of :gimliapi:`GIMLI::Mesh` class.
Default values for keywords are suited for :term:`FEniCS` syntax
.h5 meshes.

Requirements: h5py module

TODO:
    * Fenics hdf5 meshes do not have boundary markers.

Parameters
----------

fileName: string
    Name of the mesh to be transformed into :term:`pyGIMLi` format.

group: string ['domains']
    hdf group that contains the mesh information (see other keyword
    arguments). Default is 'domains' for :term:`FEniCS` compatibility.

indices: string ['cell_indices']
    Key for the part of the hdf file containing the indices of the cells.

pos: string ['coordinates']
    Key for the part of the hdf file containing the nodepositions.

cells: string ['topology']
    Key for the part of the hdf file containing the array which defies the
    cells. Usually of shape (cellCount, 3) for 2D meshes or (cellCount, 4)
    for 3D tetrahedra meshes. For each cell the indices of the
    corresponding node indices is given.

marker: string ['values']
    If marker is part of the hdf data container, the corresponding array
    is used as identifier for the cell markers. If not found, the cell
    markers will be set to marker_default.

marker_default: int or array [0]
    Default marker if no markers are found in the hdf file. If array, size
    has to match the cellCount of the mesh.

dimension: int [3]
    Dimension of the input/output mesh, no own check for dimensions yet.
    Fixed on 3 for now.

Returns
-------

mesh:
    :gimliapi:`GIMLI::Mesh`

[docstring: pygimli.meshtools.mesh.readFenicsHDF5Mesh (pygimli/meshtools/mesh.py, line 1646)]
signature: def readFenicsHDF5Mesh(fileName, verbose=True, **kwargs):

Read :term:`FEniCS` mesh from file format .h5 and return a
:gimliapi:`GIMLI::Mesh`.

Parameters
----------
fileName : str
    Path to the HDF5 file.
verbose : bool [True]
    Print information during import.

Keyword Arguments
-----------------
group : str ['mesh']
    HDF5 group name containing the mesh data.
indices : str ['cell_indices']
    Dataset name for cell indices inside the group.
pos : str ['coordinates']
    Dataset name for node coordinates inside the group.
cells : str ['topology']
    Dataset name for cell topology inside the group.
marker : str ['values']
    Dataset name for cell markers inside the group.
marker_default : int [0]
    Default marker value assigned to cells without an explicit marker.

Returns
-------
mesh : :gimliapi:`GIMLI::Mesh`

[docstring: pygimli.meshtools.mesh.exportHDF5Mesh (pygimli/meshtools/mesh.py, line 1688)]
signature: def exportHDF5Mesh(mesh, exportname, group='mesh', indices='cell_indices', pos='coordinates', cells='topology', marker='values'):

Writes given :gimliapi:`GIMLI::Mesh` in a hdf5 format file.

3D tetrahedral meshes only! Boundary markers are ignored.

Keywords are explained in :py:mod:`pygimli.meshtools.readHDFS`

[docstring: pygimli.meshtools.mesh.exportFenicsHDF5Mesh (pygimli/meshtools/mesh.py, line 1733)]
signature: def exportFenicsHDF5Mesh(mesh, exportname):

Exports Gimli mesh in HDF5 format suitable for Fenics.

Equivalent to calling the function
:py:mod:`pygimli.meshtools.exportHDF5Mesh(mesh, exportname, group=['mesh',
'domains'], indices='cell_indices', pos='coordinates', cells='topology',
marker='values')`.

Parameters
----------

mesh: :gimliapi:GIMLI::Mesh`
    Mesh to be saved.

exportname: string
    Name under which the mesh is saved.

[docstring: pygimli.meshtools.mesh.readEIDORSMesh (pygimli/meshtools/mesh.py, line 1755)]
signature: def readEIDORSMesh(fileName, matlabVarname, verbose=False):

Reads finite element model in EIDORS format and returns pygimli mesh.

Parameters
----------
fileName : str
    name of the .mat file containing the EIDORS model
matlabVarname : str
    variable name of .mat file in MATLAB workspace

[docstring: pygimli.meshtools.mesh.readSTL (pygimli/meshtools/mesh.py, line 1891)]
signature: def readSTL(fileName, binary=False):

Read :term:`STL` surface mesh and returns a :gimliapi:`GIMLI::Mesh`.

Read :term:`STL` surface mesh and returns a :gimliapi:`GIMLI::Mesh`
of triangle boundary faces. Multiple solids are supported with increasing
boundary marker.

TODO: ASCII=False, read binary STL

Parameters
----------

fileName : str
    name of the .stl file containing the STL surface mesh

binary : bool [False]
    STL Binary format

[docstring: pygimli.meshtools.mesh.exportSTL (pygimli/meshtools/mesh.py, line 1914)]
signature: def exportSTL(mesh, fileName, binary=False):

Write :term:`STL` surface mesh and returns a :gimliapi:`GIMLI::Mesh`.

Export a three dimensional boundary :gimliapi:`GIMLI::Mesh` into a
:term:`STL` surface mesh. Boundaries with different marker
will be separated into different STL solids.

TODO:
    * ASCII=False, write binary STL
    * QuadrangleFace Boundaries
    * p2 Boundaries

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    Mesh to be exported. Only Boundaries of type TriangleFace will be
    exported.

fileName : str
    name of the .stl file containing the STL surface mesh

binary : bool [False]
    Write STL binary format. TODO

[docstring: pygimli.meshtools.mesh.transform2DMeshTo3D (pygimli/meshtools/mesh.py, line 1970)]
signature: def transform2DMeshTo3D(mesh, x, y, z=None):

2D mesh into 3D coordinates.

Transform a 2D mesh into 3D coordinates using a point list (e.g. from GPS)

Parameters
----------
mesh: :gimliapi:`GIMLI::Mesh`

x,y: [float]
    array of x/y positions along 2d profile

z: [float]
    optional height to add (topographical correction on top of flat earth)

See Also
--------

References
----------

[docstring: pygimli.meshtools.mesh.rot2DGridToWorld (pygimli/meshtools/mesh.py, line 2009)]
signature: def rot2DGridToWorld(mesh, start, end):

Rotate a 2D mesh into 3D world coordinates.

todo:: Complete Documentation. ...rotate a given 2D grid in...

[docstring: pygimli.meshtools.mesh.merge2Meshes (pygimli/meshtools/mesh.py, line 2025)]
signature: def merge2Meshes(m1, m2):

Merge two meshes into one new mesh and return the combined mesh.

Merge two meshes into a new mesh and return the combined mesh.
Note that there is a duplicate check for all nodes which should reuse
existing node but NO cells or boundaries.

Parameters
----------
m1: :gimliapi:`GIMLI::Mesh`
    First mesh.
m2: :gimliapi:`GIMLI::Mesh`
    Second mesh.

Returns
-------
mesh: :gimliapi:`GIMLI::Mesh`
    Resulting mesh.

[docstring: pygimli.meshtools.mesh.mergeMeshes (pygimli/meshtools/mesh.py, line 2068)]
signature: def mergeMeshes(meshList, verbose=False):

Merge several meshes into one new mesh and return the new mesh.

Merge several meshes into one new mesh and return the new mesh.

Parameters
----------
meshList : [:gimliapi:`GIMLI::Mesh`, ...] | [str, ...]
    List of at least two meshes (or filenames to meshes) to be merged.

verbose : bool
    Give some output

See Also
--------
merge2Meshes

[docstring: pygimli.meshtools.mesh.createParaMesh (pygimli/meshtools/mesh.py, line 2122)]
signature: def createParaMesh(data, **kwargs):

Create parameter mesh from list of sensor positions.

Create parameter mesh from list of sensor positions.
Uses `:py:func:pygimli.meshtools.createParaMeshPLC` and
`:py:func:pygimli.meshtools.createMesh` and forwards keyword arguments.

Args
----
data: DataContainer
    Data container to read sensors positions from.

Keyword Args
------------
    Forwarded to `:py:func:pygimli.meshtools.createParaMeshPLC`

Returns
-------
poly: :gimliapi:`GIMLI::Mesh`

[docstring: pygimli.meshtools.mesh.createParaMesh2dGrid (pygimli/meshtools/mesh.py, line 2150)]
signature: def createParaMesh2dGrid(*args, **kwargs):

API change here .. use createParaMesh2DGrid instead.

[docstring: pygimli.meshtools.mesh.createParaMesh2DGrid (pygimli/meshtools/mesh.py, line 2156)]
signature: def createParaMesh2DGrid(sensors, paraDX=1, paraDZ=1, paraDepth=0, nLayers=11, boundary=-1, paraBoundary=2, **kwargs):

Create a grid-style mesh for an inversion parameter mesh.

Create a grid-style mesh for an inversion parameter mesh.
Return parameter grid for a given list of sensor positions.
Uses and forwards arguments to
:py:mod:`pygimli.meshtools.appendTriangleBoundary`.

Parameters
----------
sensors : list of RVector3 objects or data container with sensorPositions
    Sensor positions. Must be sorted in positive x direction
paraDX : float, optional
    Horizontal distance between sensors, relative regarding sensor
    distance. Value must be greater than 0 otherwise 1 is assumed.
paraDZ : float, optional
    Vertical distance to the first depth layer, relative regarding sensor
    distance. Value must be greater than 0 otherwise 1 is assumed.
paraDepth : float, optional
    Maximum depth for parametric domain, 0 (default) means 0.4 * maximum
    sensor range.
nLayers : int, optional [11]
    Number of depth layers.
boundary : int, optional [-1]
    Boundary width to be appended for domain prolongation in absolute
    para domain width.
    Values lower than 0 force the boundary to be 4 times para domain width.
paraBoundary : int, optional [2]
    Offset to the parameter domain boundary in absolute sensor spacing.

Returns
-------
mesh: :gimliapi:`GIMLI::Mesh`

Examples
--------
>>> import pygimli as pg
>>> import matplotlib.pyplot as plt
>>>
>>> from pygimli.meshtools import createParaMesh2DGrid
>>> mesh = createParaMesh2DGrid(sensors=pg.Vector(range(10)),
...                             boundary=5, paraDX=1,
...                             paraDZ=1, paraDepth=5)
>>> ax, _ = pg.show(mesh, markers=True, showMesh=True)

[docstring: pygimli.meshtools.mesh.extractUpperSurface2dMesh (pygimli/meshtools/mesh.py, line 2252)]
signature: def extractUpperSurface2dMesh(mesh, zCut=None):

Extract 2d mesh from the upper surface of a 3D mesh.

Useful for showing a quick 2D plot of a 3D parameter distribution
All cell-based parameters are copied to the new mesh

Parameters
----------
mesh: :gimliapi:`GIMLI::Mesh`
    Input mesh (3D)
zCut: float
    z value to distinguish between top and bottom

Returns
-------
mesh2d: :gimliapi:`GIMLI::Mesh`
    output 2D mesh consisting of triangles or quadrangles

Examples
--------
>>> import pygimli as pg
>>> from pygimli.meshtools import extractUpperSurface2dMesh
>>> mesh3d = pg.createGrid(5, 4, 3)
>>> mesh3d["val"] = pg.utils.grange(0, mesh3d.cellCount(), 1)
>>> mesh2d = extractUpperSurface2dMesh(mesh3d)
>>> ax, _ = pg.show(mesh2d, "val")
