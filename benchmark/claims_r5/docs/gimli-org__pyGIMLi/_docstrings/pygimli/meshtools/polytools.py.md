# Docstrings from pygimli/meshtools/polytools.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.meshtools.polytools (pygimli/meshtools/polytools.py, line 1)]
signature: module pygimli.meshtools.polytools

Tools to create or manage PLC.

Please note there is currently no collision or intersection check at all.

Volunteers welcome to help creating, adapting or interfacing a basic
geometry system. A lot of things are needed:

    * 2D
    * 3D
    * More geometric primitives
    * Boolean operations (union, intersection, difference)
    * Collision recognizing
    * Cubic spline interpolation for polygons (partly done)
    * GUI .. interactive creation
    *

[docstring: pygimli.meshtools.polytools._polyCreateDefaultEdges (pygimli/meshtools/polytools.py, line 28)]
signature: def _polyCreateDefaultEdges(poly, boundaryMarker=1, isClosed=True, **kwargs):

INTERNAL.

[docstring: pygimli.meshtools.polytools.setPolyRegionMarker (pygimli/meshtools/polytools.py, line 48)]
signature: def setPolyRegionMarker(poly, marker=1, area=0.0, markerPosition=None, isHole=False, **kwargs):

Internal to set region markers to single elementary geometry.

Internal to set region markers.
If no absolute marker position is given.
The region marker is placed 1mm beside the first node in direction to the
geometry center.

Parameters
----------
poly : :gimliapi:`GIMLI::Mesh`
    The Polygon that will get a marker
marker : int[1]
    The region marker, every resulting mesh cell will get this marker.
area : float[0]
    The region max cell size, every resulting mesh cell will get a cell
    size lower than area in m² or m³ for 3D, respectively.
markerPosition : pg.Pos
    Absolute marker position if you don't want the marker in the center of
    the geometry.
isHole : bool [False]
    Marks the geometry as a hole and will be cut in any merge mesh.

Keyword Arguments
-----------------
**kwargs
    Additional kwargs

[docstring: pygimli.meshtools.polytools.createRectangle (pygimli/meshtools/polytools.py, line 93)]
signature: def createRectangle(start=None, end=None, pos=None, size=None, **kwargs):

Create rectangle polygon.

Create rectangle with start position and a given size.
Give either start and end OR pos and size.

Parameters
----------
start : [x, y]
    Left upper corner. Default [-0.5, 0.5]
end : [x, y]
    Right lower corner. Default [0.5, -0.5]
pos : [x, y]
    Center position. The rectangle will be moved.
size : [x, y]
    Factors for x and y by which the rectangle, defined by **start** and
    **width**, are scaled.

Keyword Arguments
-----------------
**kwargs
    Additional kwargs

    marker : int [1]
        Marker for the resulting triangle cells after mesh generation
    markerPosition : floats [x, y] [pos + (end - start) * 0.2]
        Absolute position of the marker (works for both regions and
        holes).
    area : float [0]
        Maximum cell size for resulting triangles after mesh generation
    isHole : bool [False]
        The polygon will become a hole instead of a triangulation
    boundaryMarker : int [1]
        Marker for the resulting boundary edges
    leftDirection : bool [True]
        TODO Rotational direction
    pnts: [[x, y],]
        Return squared rectangle of origin-aligned boundingbox for pnts.
    minBB: False
        Return squared rectangle of non-origin-aligned minimum bounding box
        for pnts.
    minBBOffset: [1.0, 1.0]
        Offset for minimal boundingbox in x and y direction in relative
        extent .. whatever that means for non-aligned boxes.

Returns
-------
poly : :gimliapi:`GIMLI::Mesh`
    The resulting polygon is a :gimliapi:`GIMLI::Mesh`.

Examples
--------
>>> # no need to import matplotlib, pygimli show does.
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> r1 = mt.createRectangle(pos=[1, -1], size=[4.0, 4.0],
...                      marker=1, area=0.1, markerPosition=[0, -2])
>>> r2 = mt.createRectangle(start=[0.5, -0.5], end=[2, -2],
...                      marker=2, area=1.1)
>>> pnts3 = [[-0.5, 0], [0, 0.2], [-0.2, 0.5], [-0.3, 0.25]]
>>> r3 = mt.createRectangle(pnts=pnts3, marker=3, area=0.2)
>>> pnts4 = [[1.5, 0], [2.0, 0.2], [1.8, 0.5], [1.7, 0.25]]
>>> r4 = mt.createRectangle(pnts=pnts4, marker=4, minBB=True)
>>> pnts5 = [[-0.5, -1], [0, -0.8], [-0.2, -0.5], [-0.3, -0.75]]
>>> r5 = mt.createRectangle(pnts=pnts5, marker=5,
...                         minBB=True, minBBOffset=[1.2, 1.2])
>>> ax, _ = pg.show(mt.mergePLC([r1, r2, r3, r4, r5]))
>>> pg.viewer.mpl.drawSensors(ax, pnts3)
>>> pg.viewer.mpl.drawSensors(ax, pnts4)
>>> pg.viewer.mpl.drawSensors(ax, pnts5)

[docstring: pygimli.meshtools.polytools.createWorld (pygimli/meshtools/polytools.py, line 295)]
signature: def createWorld(start, end, marker=1, area=0.0, layers=None, worldMarker=True, **kwargs):

Create simple rectangular 2D or 3D world.

Create simple rectangular [hexagonal] world with appropriate boundary
conditions. Surface boundary is set  pg.core.MARKER_BOUND_HOMOGEN_NEUMANN,
and inner subsurface is set to pg.core.MARKER_BOUND_MIXED, i.e., -2 OR
Numbered: 1, 2, 3, 4, 5, 6 for left, right, bottom, top, front and back,
if worldMarker is set to false and no layers are given. With layers, it is
numbered in ascending order.

TODO
----
    * 3D with layers

Parameters
----------
start: [x, y, [z]]
    Upper/Left/[Front] Corner
end: [x, y, [z]]
    Lower/Right/[Back] Corner
marker: int
    Marker for the resulting triangle cells after mesh generation.
area: float | list
    Maximum cell size for resulting triangles after mesh generation.
    If area is a float set it global, if area is a list set it per layer.
layers: [float] [None]
    List of depth coordinates for some layers.
worldMarker: bool [True]
    Specify boundary markers:
    True: [-1, -2] for [surface, subsurface] boundaries
    False: ascending order [1, 2, 3, 4 ..]

Other Parameters
----------------
Forwarded to createCube

Returns
-------
poly : :gimliapi:`GIMLI::Mesh`
    The resulting polygon is a :gimliapi:`GIMLI::Mesh`.

Examples
--------
>>> from pygimli.meshtools import createWorld
>>> from pygimli.viewer.mpl import drawMesh
>>> import matplotlib.pyplot as plt
>>> world = createWorld(start=[-5, 0], end=[5, -5], layers=[-1,-2,-3])
>>>
>>> fig, ax = plt.subplots()
>>> drawMesh(ax, world)
>>> plt.show()

[docstring: pygimli.meshtools.polytools.createCircle (pygimli/meshtools/polytools.py, line 441)]
signature: def createCircle(pos=None, radius=1, nSegments=12, start=0, end=2.0 * math.pi, **kwargs):

Create simple circle polygon.

Create simple circle polygon with given attributes.

Parameters
----------
pos : [x, y] [[0.0, 0.0]]
    Center position
radius : float | [a,b] [1]
    radius or halfaxes of the circle
nSegments : int [12]
    Discrete amount of segments for the circle.
start : double [0]
    Starting angle in radians
end : double [2*pi]
    Ending angle in radians

**kwargs:

    marker: int [1]
        Marker for the resulting triangle cells after mesh generation
    markerPosition : floats [x, y] [0.0, 0.0]
        Position of the marker (works for both regions and holes)
    area: float [0]
        Maximum cell size for resulting triangles after mesh generation
    isHole: bool [False]
        The polygon will become a hole instead of a triangulation
    boundaryMarker: int [1]
        Marker for the resulting boundary edges
    leftDirection: bool [True]
        Rotational direction
    isClosed: bool [True]
        Add closing edge between last and first node.

Returns
-------
poly : :gimliapi:`GIMLI::Mesh`
    The resulting polygon is a :gimliapi:`GIMLI::Mesh`.

Examples
--------
>>>  # no need to import matplotlib. pygimli's show does
>>> import math
>>> import pygimli as pg
>>> from pygimli.viewer.mpl import drawMesh
>>> import pygimli.meshtools as mt
>>> c0 = mt.createCircle(pos=(-5.0, 0.0), radius=2, nSegments=6)
>>> c1 = mt.createCircle(pos=(-2.0, 2.0), radius=1, area=0.01, marker=2)
>>> c2 = mt.createCircle(pos=(0.0, 0.0), nSegments=5, start=0, end=math.pi)
>>> c3 = mt.createCircle(pos=(5.0, 0.0), nSegments=3, start=math.pi,
...                      end=1.5*math.pi, isClosed=False)
>>> plc = mt.mergePLC([c0, c1, c2, c3])
>>> fig, ax = pg.plt.subplots()
>>> drawMesh(ax, plc, fillRegion=False)
>>> pg.wait()

[docstring: pygimli.meshtools.polytools.createLine (pygimli/meshtools/polytools.py, line 541)]
signature: def createLine(start, end, nSegments=1, **kwargs):

Create simple line polygon.

Create simple line polygon from start to end.

Parameters
----------
start : [x, y]
    start position
end : [x, y]
    end position
nSegments : int
    Discrete amount of segments for the line

Keyword Arguments
-----------------
boundaryMarker : int [1]
    Marker for the resulting boundary edges
leftDirection : bool [True]
    Rotational direction

Returns
-------
poly : :gimliapi:`GIMLI::Mesh`
    The resulting polygon is a :gimliapi:`GIMLI::Mesh`.

Examples
--------
>>>  # no need to import matplotlib. pygimli's show does
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>>
>>> w = mt.createWorld(start=[0, 0], end=[3, 3])
>>> l1 = mt.createLine(start=[1, 1], end=[1, 2], nSegments=1,
...                    leftDirection=False)
>>> l2 = mt.createLine(start=[1, 1], end=[2, 1], nSegments=20,
...                    leftDirection=True)
>>>
>>> ax, _ = pg.show(mt.createMesh([w, l1, l2,]))
>>> ax, _ = pg.show([w, l1, l2,], ax=ax, fillRegion=False)
>>> pg.wait()

[docstring: pygimli.meshtools.polytools.createPolygon (pygimli/meshtools/polytools.py, line 607)]
signature: def createPolygon(verts, isClosed=False, addNodes=0, interpolate='linear', **kwargs):

Create a polygon from a list of vertices.

All vertices need to be unique and duplicate vertices will be ignored.
If you want the polygon be a closed region you can set the 'isClosed' flag.
Closed region can be attributed by assigning a region marker.
The automatic region marker is placed in the center of all vertices.

Parameters
----------
verts : []
    * List of x y pairs [[x0, y0], ... ,[xN, yN]]

isClosed : bool [True]
    Add closing edge between last and first node.

addNodes : int [1], iterable
    Constant or (for each) Number of additional nodes to be added,
    equidistant between sensors.

interpolate : str ['linear']
    Interpolation rule for addNodes. 'linear' or 'spline'. TODO 'harmfit'

**kwargs:

    marker : int [None]
        Marker for the resulting triangle cells after mesh generation.
    markerPosition : floats [x, y] [0.0, 0.0]
        Position (absolute) of the marker (works for both regions and
        holes)
    area : float [0]
        Maximum cell size for resulting triangles after mesh generation
    isHole : bool [False]
        The polygon will become a hole instead of a triangulation
    boundaryMarker : int [1]
        Marker for the resulting boundary edges
    leftDirection : bool [True]
        Rotational direction

Returns
-------
poly : :gimliapi:`GIMLI::Mesh`
    The resulting polygon is a :gimliapi:`GIMLI::Mesh`.

Examples
--------
>>> # no need to import matplotlib, pygimli show does.
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> p1 = mt.createPolygon([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0]],
...                       isClosed=True, marker=3, area=0.1)
>>> p2 = mt.createPolygon([[0.3, 0.15], [0.85, 0.15], [0.85, 0.7]],
...                       isClosed=True, isHole=True)
>>> p3 = mt.createPolygon([[-0.1, 0.2], [-1.1, 0.2], [-1.1, 1.2], [-0.1, 1.2]],
...                       isClosed=True, addNodes=3, marker=2)
>>> p4 = mt.createPolygon([[-0.1, 0.2], [-1.1, 0.2], [-1.1, 1.2], [-0.1, 1.2]],
...                       isClosed=True, addNodes=5, interpolate='spline',
...                       marker=4)
>>> ax, _ = pg.show(mt.mergePLC([p1, p2, p3, p4]), showNodes=True)
>>> pg.wait()

[docstring: pygimli.meshtools.polytools.merge (pygimli/meshtools/polytools.py, line 723)]
signature: def merge(*args, **kwargs):

Little syntactic sugar to merge.

All args are forwarded to mergeMeshes if isGeometry is not set.
Otherwise it considers the mesh as PLC to merge.

Args
----
List of meshes or comma separated list of meshes that will be forwarded to
mergeMeshes or meshPLC.

[docstring: pygimli.meshtools.polytools.mergePLC (pygimli/meshtools/polytools.py, line 745)]
signature: def mergePLC(plcs, tol=0.001):

Merge multiply polygons.

Merge multiply polygons into a single polygon.
Common nodes and common edges will be checked and removed.
When a node touches an edge, the edge will be split.

3D only OOC with polytools.

TODO
----
* Crossing or Node/Edge intersections will NOT be recognized yet.
* Edge on Node touch


Parameters
----------
plcs: [:gimliapi:`GIMLI::Mesh`,]
    List of PLC that want to be merged into one new PLC

tol: double
    Tolerance to check for duplicated nodes. [1e-3]

Returns
-------
plc: :gimliapi:`GIMLI::Mesh`
    The resulting polygon is a :gimliapi:`GIMLI::Mesh`.

Examples
--------
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> from pygimli.viewer.mpl import drawMesh
>>> world = mt.createWorld(start=[-10, 0], end=[10, -10], marker=1)
>>> c1 = mt.createCircle([-1, -4], radius=1.5, area=0.1,
...                       marker=2, nSegments=5)
>>> c2 = mt.createCircle([-6, -5], radius=[1.5, 3.5], isHole=1)
>>> r1 = mt.createRectangle(pos=[3, -5], size=[2, 2], marker=3)
>>> r2 = mt.createRectangle(start=[4, -4], end=[6, -6],
...                          marker=4, area=0.1)
>>> plc = mt.mergePLC([world, c1, c2, r1, r2])
>>> fig, ax = pg.plt.subplots()
>>> drawMesh(ax, plc)
>>> drawMesh(ax, mt.createMesh(plc))
>>> pg.wait()

[docstring: pygimli.meshtools.polytools.mergePLC3D (pygimli/meshtools/polytools.py, line 844)]
signature: def mergePLC3D(plcs, tol=0.001):

Merge a list of 3D PLC into one.

Experimental replacement for polyMerge. Don't expect too much.

Works if:
    * all plcs are free and does not have any contact to each other
    * contact of two facets if the second is completely within the first

[docstring: pygimli.meshtools.polytools.createParaDomain2D (pygimli/meshtools/polytools.py, line 876)]
signature: def createParaDomain2D(*args, **kwargs):

API change here .. use createParaMeshPLC instead.

[docstring: pygimli.meshtools.polytools.createParaMeshPLC (pygimli/meshtools/polytools.py, line 882)]
signature: def createParaMeshPLC(sensors, paraDX=1, paraDepth=-1, paraBoundary=2, paraMaxCellSize=0.0, boundary=-1, boundaryMaxCellSize=0, balanceDepth=True, isClosed=False, addNodes=1, **kwargs):

Create a geometry (PLC) for an inversion parameter mesh.

Create an inversion mesh geometry (PLC) for a given list of
sensor positions. Sensor positions are assumed to be on the surface and
must be unique and sorted along x coordinate.

You can create a parameter mesh without sensors if you just set [xMin,
xMax] as sensors.

The PLC is a :gimliapi:`GIMLI::Mesh` and contain nodes, edges and two
region markers, one for the parameters domain (marker=2) and a larger
boundary around the outside (marker=1).

TODO:
    * additional topographic points
    * spline interpolation between sensorpoints or addpoints for non closed
    * subsurface sensors (partly .. see example)

Parameters
----------
sensors : [RVector3] | DataContainer with sensorPositions() | [xMin, xMax]
    Sensor positions. Must be sorted and unique in positive x direction.
    Depth need to be y-coordinate.

paraDX : float [1]
    Relative distance for refinement nodes between two sensors (1=none),
    e.g., 0.5 means 1 additional node between two neighboring sensors
    e.g., 0.33 means 2 additional equidistant nodes between two sensors

paraDepth : float[-1], optional
    Maximum depth in m for parametric domain.
    Automatic (<=0) results in 0.4 * maximum sensor span range in m

balanceDepth: bool [True]
    Equal depth for the parametric domain.

paraBoundary : float, optional
    Margin for parameter domain in absolute sensor distances. 2 (default).

paraMaxCellSize: double, optional
    Maximum cell size for parametric region in m²

boundaryMaxCellSize: double, optional
    Maximum cells size in the boundary region in m²

boundary : float, optional
    Boundary width to be appended for domain prolongation in absolute
    para domain width.
    Values lover 0 force the boundary to be 4 times para domain width.

isClosed : bool [False]
    Create a closed geometry from sensor positions.
    Region marker is 1. Boundary marker is -1 (homogeneous Neumann)

addNodes : int [1]
    Number of additional nodes to be added equidistant between sensors.

trapRatio : float [0]
    Form a trapezoidal shape instead of a rectangle.
    The value is a ratio of the total length to put inside at depth.

Returns
-------
poly: :gimliapi:`GIMLI::Mesh`
    Piecewise linear complex (PLC) containing nodes and edges

Examples
--------
>>> # no need to import matplotlib, pygimli show does.
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> # Create the simplest paramesh PLC with a para box of 10 m without
>>> # sensors
>>> p = mt.createParaMeshPLC([0,10])
>>> # you can add subsurface sensors now with
>>> for z in range(1,4):
...     n = p.createNode((5,-z), -99)
>>> ax,_ = pg.show(p)

[docstring: pygimli.meshtools.polytools.createParaMeshSurface (pygimli/meshtools/polytools.py, line 1109)]
signature: def createParaMeshSurface(sensors, paraBoundary=None, boundary=-1, surfaceMeshQuality=30, surfaceMeshArea=0, addTopo=None):

Create surface mesh for an 3D inversion parameter mesh.

    Topographic information (non-zero z-coodinate) can be from sensors
    together with addTopo, or in addTopo alone if provided.
    Outside boundary corners are set to median of all topography.

Args
----
sensors: DataContainer with sensorPositions()
    Sensor positions.

paraBoundary: [float, float] [1.1, 1.1]
    Margin for parameter domain in relative extend.

boundary: [float, float] [10., 10.]
    Boundary width to be appended for domain prolongation in relative
    para domain size.

surfaceMeshQuality: float [30]
    Quality of the surface mesh.

surfaceMeshArea: float [0]
    Max cell Size for parametric domain.

addTopo: [[x,y,z],]
    Number of additional nodes for topography.

Returns
-------
surface: :gimliapi:`GIMLI::Mesh`
    3D Surface mesh

Examples
--------
>>> # no need to import matplotlib, pygimli show does.
>>> import numpy as np
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> # very simple design: 10 sensors on 1D profile in 3D topography
>>> x = np.linspace(-10, 10, 10)
>>> topo = [[15, -15, 10], [-15, 15, -10]]
>>> surface = mt.createParaMeshSurface(np.asarray([x, x, x*0]).T,
...                                    paraBoundary=[1.2, 1.2],
...                                    boundary=[2, 2],
...                                    surfaceMeshQuality=30,
...                                    addTopo=topo)
>>> _ = pg.show(surface, showMesh=True, color='white')

[docstring: pygimli.meshtools.polytools.createParaMeshPLC3D (pygimli/meshtools/polytools.py, line 1232)]
signature: def createParaMeshPLC3D(sensors, paraDX=0, paraDepth=-1, paraBoundary=None, paraMaxCellSize=0.0, boundary=None, boundaryMaxCellSize=0, surfaceMeshQuality=30, surfaceMeshArea=0, addTopo=None, isClosed=False, **kwargs):

Create a geometry (PLC) for an 3D inversion parameter mesh.

Todo
----
    * 3D without TOPO
    * better paraBoundary scale for with and height

Args
----
sensors: Sensor list or pg.DataContainer with .sensors()
    Sensor positions.

paraDX : float [1]
    Absolute distance for node refinement (0=none).
    Refinement node will be placed below the surface.

paraDepth : float[-1], optional
    Maximum depth in m for parametric domain.
    Automatic (<=0) results in 0.4 * maximum sensor span range in m.
    Depth is set to median sensors depth + paraDepth.

paraBoundary: [float, float] | float [1.1, 1.1]
    Margin for parameter domain in relative extend.

paraMaxCellSize: double, optional
    Maximum cell size for parametric region in m³

boundaryMaxCellSize: double, optional
    Maximum cells size in the boundary region in m³

boundary: [float, float] | float [10., 10.]
    Boundary width to be appended for domain prolongation in relative
    para domain size.

surfaceMeshQuality: float [30]
    Quality of the surface mesh.

surfaceMeshArea: float [0]
    Max boundary size for surface area in parametric region.

addTopo: [[x,y,z],]
    Number of additional nodes for topography.

Returns
-------
poly: :gimliapi:`GIMLI::Mesh`
    Piecewise linear complex (PLC) containing nodes and edges

[docstring: pygimli.meshtools.polytools.readPLC (pygimli/meshtools/polytools.py, line 1398)]
signature: def readPLC(filename: str, comment: str='#', correctIdx=0):

Read in a piece-wise linear complex object (PLC) from .poly file.

Read 2D :term:`Triangle` or 3D :term:`Tetgen` PLC files.

Arguments
---------
filename: string
    Filename `*.poly`

comment: string
    String containing all characters that define a comment line.
    Identified lines will be ignored during import.

Returns
-------
poly:
    :gimliapi:`GIMLI::Mesh`

See Also
--------
exportPLC

[docstring: pygimli.meshtools.polytools.exportPLC (pygimli/meshtools/polytools.py, line 1575)]
signature: def exportPLC(poly, fname, **kwargs):

Export a piece-wise linear complex (PLC) to a .poly file (2D or 3D).

Chooses from poly.dimension() and forwards accordingly to
`poly.exportAsTetgenPolyFile`
or :py:mod:`pygimli.meshtools.writeTrianglePoly`

Parameters
----------
poly : :gimliapi:`GIMLI::Mesh`
    The polygon to be written.

fname : string
    Filename of the file to write (\\*.n, \\*.e).

Examples
--------
>>> import pygimli as pg
>>> import tempfile, os
>>> fname = tempfile.mktemp() + '.poly' # Create temporary filename.
>>> world2d = pg.meshtools.createWorld(start=[-10, 0], end=[20, -10])
>>> pg.meshtools.exportPLC(world2d, fname)
>>> read2d = pg.meshtools.readPLC(fname)
>>> print(read2d)
Mesh: Nodes: 4 Cells: 0 Boundaries: 4
>>> world3d = pg.createGrid([0, 1], [0, 1], [-1, 0])
>>> pg.meshtools.exportPLC(world3d, fname)
>>> os.remove(fname)

See Also
--------
readPLC

[docstring: pygimli.meshtools.polytools.exportTrianglePoly (pygimli/meshtools/polytools.py, line 1614)]
signature: def exportTrianglePoly(poly, fname, float_format='.15e'):

Write :term:`Triangle` poly.

Write :term:`Triangle` :cite:`Shewchuk96b` ASCII file.
See: ://www.cs.cmu.edu/~quake/triangle.html

Parameters
----------
poly : :gimliapi:`GIMLI::Mesh`
    mesh PLC holding nodes, edges, holes & regions

fname : string
    Target filename *.poly

float_format : string
    format string for floats according to str.format()

verbose : boolean [False]
    Be verbose during import.

[docstring: pygimli.meshtools.polytools.writeTrianglePoly (pygimli/meshtools/polytools.py, line 1668)]
signature: def writeTrianglePoly(*args, **kwargs):

Backward compatibility.

Please use :py:mod:`pygimli.meshtools.exportTrianglePoly`.

[docstring: pygimli.meshtools.polytools.exportTetgenPoly (pygimli/meshtools/polytools.py, line 1676)]
signature: def exportTetgenPoly(poly, filename, float_format='.12e', **kwargs):

Export PLC as tetgen poly file.

Write given piecewise linear complex (mesh/poly) into Ascii file in
:term:`Tetgen` .poly format.

Parameters
----------
filename: string
    Name in which the result will be written. The recommended file
    ending is '.poly'.

poly: :gimliapi:`GIMLI::Mesh`
    Piecewise linear complex as :gimliapi:`GIMLI::Mesh` to be exported.

float_format: format string ('.12e')
    Format that will be used to write float values in the Ascii file.
    Default is the exponential float form with a precision of 12 digits.

kwargs:
    * extraBoundaries:
        Add additional polygons (#c42 still needed?)

[docstring: pygimli.meshtools.polytools.syscallTetgen (pygimli/meshtools/polytools.py, line 1846)]
signature: def syscallTetgen(filename, switches, verbose=False, tetgen='tetgen'):

Create a mesh from a PLC by system-calling :term:`Tetgen`.

Create a :term:`Tetgen` :cite:`Si2004` mesh from a PLC.

Parameters
----------
filename: str

switches: str
    Switches for tetgen, e.g. 'pazVACq1.2'

verbose: bool [False]
    be verbose

tetgen: str | path ['tetgen']
    Binary for tetgen. Given as complete path or simple the binary name
    if its known in the system path.

Returns
-------
mesh : :gimliapi:`GIMLI::Mesh`

[docstring: pygimli.meshtools.polytools.polyCreateWorld (pygimli/meshtools/polytools.py, line 1901)]
signature: def polyCreateWorld(filename, x=None, depth=None, y=None, marker=0, maxCellSize=0, verbose=True):

Create the PLC of a default world.

Out-of-core wrapper for dcfemlib::polytools::polyCreateWorld

Todo
* needs to be converted to the Python-only tools.

Parameters
----------
filename : str
    file name
x : float
    x dimension
y : float
    y dimension
depth : float
    z dimension
marker : int
    region marker
maxCellSize : float
    maximum cell size
verbose : bool
    be verbose

[docstring: pygimli.meshtools.polytools.createSurface (pygimli/meshtools/polytools.py, line 1958)]
signature: def createSurface(mesh, boundaryMarker=None, verbose=True):

Convert a 2D mesh into a 3D surface mesh.

Parameters
----------
mesh: :gimliapi:`GIMLI::Mesh`
    The 2D input mesh.
boundaryMarker: int[0]
    Boundary marker for the resulting faces.
    If None the cell markers of the mesh are taken.

Returns
-------
:gimliapi:`GIMLI::Mesh`
    The 3D surface mesh.

[docstring: pygimli.meshtools.polytools.createFacet (pygimli/meshtools/polytools.py, line 1996)]
signature: def createFacet(mesh, boundaryMarker=None):

Create coplanar PLC from a 2d mesh or PLC.

Parameters
----------
mesh : pg.Mesh
    2D mesh or PLC to be converted to a 3D facet
boundaryMarker : int
    boundary marker for the facet, otherwise taken from 2d region markers

Returns
-------
plc : pyGIMLi mesh
    plc of the created facet

Todo
----
* mesh with cell into plc with boundaries
* poly account for inner edges

[docstring: pygimli.meshtools.polytools.createCube (pygimli/meshtools/polytools.py, line 2039)]
signature: def createCube(size=None, pos=None, start=None, end=None, rot=None, boundaryMarker=0, **kwargs):

Create cube PLC as geometry definition.

Create cube PLC as geometry definition.
You can either give size and center position or start and end position.

Parameters
----------
size: [x, y, z]
    x, y, and z-size of the cube. Default = [1.0, 1.0, 1.0] in m
pos: [x, y, z]
    The center position, default is at the origin.
start: [x, y, z]
    Left Front Bottom corner.
end: [x, y, z]
    Right Back Top corner.
rot: pg.Pos [None]
    Rotate on the center.
boundaryMarker: int[0]
    Boundary marker for the resulting faces.

** kwargs:
    Marker related arguments:
    See :py:mod:`pygimli.meshtools.polytools.setPolyRegionMarker`

Examples
--------
>>> import pygimli.meshtools as mt
>>> cube = mt.createCube()
>>> print(cube)
Mesh: Nodes: 8 Cells: 0 Boundaries: 6
>>> cube = mt.createCube([10, 10, 1])
>>> print(cube.bb())
[RVector3: (-5.0, -5.0, -0.5), RVector3: (5.0, 5.0, 0.5)]
>>> cube = mt.createCube([10, 10, 1], pos=[-4.0, 0.0, 0.0])
>>> print(pg.center(cube.positions()))
RVector3: (-4.0, 0.0, 0.0)

Returns
-------
poly : :gimliapi:`GIMLI::Mesh`
    The resulting polygon is a :gimliapi:`GIMLI::Mesh`.

[docstring: pygimli.meshtools.polytools.createSphere (pygimli/meshtools/polytools.py, line 2125)]
signature: def createSphere(size=None, pos=None, nSegments=20, nRings=10, rot=None, boundaryMarker=0, var='uvsphere', triFaces=True, **kwargs):

Create sphere PLC as geometry definition.

Create sphere PLC as geometry definition.
You can either give size and center position.

Arguments
---------
size: [x, y, z]
    x, y, and z-size of the cube. Default = [1.0, 1.0, 1.0] in m
pos: [x, y, z]
    The center position, default is at the origin.
nSegments: int[0]
    Discrete number of segments along the horizontal axis
nRings: int[0]
    Discrete number of segments along the vertical axis
rot: pg.Pos [None]
    Rotate on the center.
boundaryMarker: int[0]
    Boundary marker for the resulting faces.
var: str='uvsphere'
    Variance of sphere: 'uvsphere', 'qsphere' or 'icosphere'.
triFaces: bool [True]
    Output triangular faces instead of quadrilateral faces. Only for qsphere
    at the moment.

Keyword Args
------------
** kwargs:
    * Marker related arguments:
        See :py:mod:`pygimli.meshtools.polytools.setPolyRegionMarker`
    * refine: int [3]
        Number of refinements to create a smoother sphere.
        Default `refine=3` for variance='qsphere' and `refine=2`
        for 'icosphere'

Returns
-------
poly : :gimliapi:`GIMLI::Mesh`
    The resulting polygon is a :gimliapi:`GIMLI::Mesh`.

Examples
--------
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> sphere = mt.createSphere()
>>> print(sphere)
Mesh: Nodes: 182 Cells: 0 Boundaries: 360
>>> sphere = mt.createSphere()
>>> print(sphere.bb())
[RVector3: (-0.5, -0.5, -0.5), RVector3: (0.5, 0.5, 0.5)]
>>> uvs = mt.createSphere([6, 5, 2], nSegments=25, nRings=15)
>>> pg.show(uvs, showMesh=True, markers=True) # doctest: +ELLIPSIS
(<pyvista...
>>> uv = pg.meshtools.createSphere(var='uvsphere', pos=[3,0,0])
>>> qs4 = pg.meshtools.createSphere(var='qsphere', pos=[2,0,0],
...                                 refine=3, triFaces=False)
>>> qs3 = pg.meshtools.createSphere(var='qsphere', pos=[1,0,0],
...                                 refine=3, triFaces=True)
>>> ico = pg.meshtools.createSphere(var='icosphere', pos=[0,0,0],
...                                 refine=2)
>>> pg.show([uv, qs4, qs3, ico], showMesh=True,
...         markers=True) # doctest: +ELLIPSIS
(<pyvista...

[docstring: pygimli.meshtools.polytools.extrude (pygimli/meshtools/polytools.py, line 2317)]
signature: def extrude(p2, z=-1.0, boundaryMarker=0, **kwargs):

Create 3D body by extruding a closed 2D poly into z direction.

Parameters
----------
p2 : :gimliapi:`GIMLI::Mesh`
    2D geometry

z : float [-1.0]
    2D geometry

Keyword Arguments
-----------------
** kwargs:
    Marker related arguments:
    See :py:mod:`pygimli.meshtools.polytools.setPolyRegionMarker`

Returns
-------
poly : :gimliapi:`GIMLI::Mesh`
    The resulting polygon is a :gimliapi:`GIMLI::Mesh`.

[docstring: pygimli.meshtools.polytools.createCylinder (pygimli/meshtools/polytools.py, line 2371)]
signature: def createCylinder(radius=1, height=1, nSegments=8, pos=None, rot=None, boundaryMarker=0, **kwargs):

Create PLC of a cylinder.

Out of core wrapper for dcfemlib::polytools.

Note, there is a bug in the old polytools which ignores the area settings
for marker == 0.

Parameters
----------
radius : float
    Radius of the cylinder.

height : float
    Height of the cylinder

nSegments : int [8]
    Number of segments of the cylinder.

pos : pg.Pos [None]
    The center position, default is at the origin.

Keyword Arguments
----------------
** kwargs:
    Marker related arguments:
    See :py:mod:`pygimli.meshtools.polytools.setPolyRegionMarker`

Returns
-------
poly : :gimliapi:`GIMLI::Mesh`
    The resulting polygon is a :gimliapi:`GIMLI::Mesh`.

[docstring: pygimli.meshtools.polytools.boundaryPlaneIntersectionLines (pygimli/meshtools/polytools.py, line 2422)]
signature: def boundaryPlaneIntersectionLines(boundaries, plane):

Create Lines from boundaries that intersect a plane.
