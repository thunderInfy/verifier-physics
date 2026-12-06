# Docstrings from pygimli/viewer/mpl/meshview.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.viewer.mpl.meshview (pygimli/viewer/mpl/meshview.py, line 1)]
signature: module pygimli.viewer.mpl.meshview

Draw mesh/model/fields with matplotlib.

[docstring: pygimli.viewer.mpl.meshview.CellBrowserCacheSingleton.add (pygimli/viewer/mpl/meshview.py, line 23)]
signature: def add(self, c):

Add a CellBrowser instance to the cache.

Parameters
----------
c : CellBrowser
    Instance to register.

[docstring: pygimli.viewer.mpl.meshview.CellBrowserCacheSingleton.remove (pygimli/viewer/mpl/meshview.py, line 33)]
signature: def remove(self, c):

Remove a CellBrowser instance from the cache.

Parameters
----------
c : CellBrowser
    Instance to deregister.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser (pygimli/viewer/mpl/meshview.py, line 59)]
signature: class CellBrowser(object):

Interactive cell browser on current or specified ax for a given mesh.

Cell information can be displayed by mouse picking. Arrow keys up and down
can be used to scroll through the cells, while ESC closes the cell
information window.

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    The plotted 2D mesh to browse through.
data : iterable
    Cell data.
ax : mpl axis instance, optional
    Axis instance where the mesh is plotted (default is current axis).

Examples
--------
>>> import matplotlib.pyplot as plt
>>> import pygimli as pg
>>> from pygimli.viewer.mpl import drawModel
>>> from pygimli.viewer.mpl import CellBrowser
>>>
>>> mesh = pg.createGrid(range(5), range(5))
>>> fig, ax = plt.subplots()
>>> plc = drawModel(ax, mesh, mesh.cellMarkers())
>>> browser = CellBrowser(mesh)
>>> browser.connect()

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.__init__ (pygimli/viewer/mpl/meshview.py, line 89)]
signature: def __init__(self, mesh, data=None, ax=None):

Construct CellBrowser on a specific `mesh`.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.__del__ (pygimli/viewer/mpl/meshview.py, line 115)]
signature: def __del__(self):

Deregister if the cellBrowser has been deleted.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.connect (pygimli/viewer/mpl/meshview.py, line 119)]
signature: def connect(self):

Connect to matplotlib figure canvas.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.disconnect (pygimli/viewer/mpl/meshview.py, line 128)]
signature: def disconnect(self):

Disconnect from matplotlib figure canvas.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.initText (pygimli/viewer/mpl/meshview.py, line 136)]
signature: def initText(self):

Initialize hint text properties.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.setMesh (pygimli/viewer/mpl/meshview.py, line 148)]
signature: def setMesh(self, mesh):

Set mesh.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.setData (pygimli/viewer/mpl/meshview.py, line 152)]
signature: def setData(self, data=None):

Set data, if not set look for the artist array data.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.hide (pygimli/viewer/mpl/meshview.py, line 166)]
signature: def hide(self):

Hide info window.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.removeHighlightCell (pygimli/viewer/mpl/meshview.py, line 177)]
signature: def removeHighlightCell(self):

Remove cell highlights.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.highlightCell (pygimli/viewer/mpl/meshview.py, line 184)]
signature: def highlightCell(self, cell):

Highlight selected cell.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.onPick (pygimli/viewer/mpl/meshview.py, line 195)]
signature: def onPick(self, event):

Call `self.update()` on mouse pick event.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.onPress (pygimli/viewer/mpl/meshview.py, line 221)]
signature: def onPress(self, event):

Call `self.update()` if up, down, or escape keys are pressed.

[docstring: pygimli.viewer.mpl.meshview.CellBrowser.update (pygimli/viewer/mpl/meshview.py, line 243)]
signature: def update(self):

Update the information window.
Hide the information window for self.cellID == -1

[docstring: pygimli.viewer.mpl.meshview.drawMesh (pygimli/viewer/mpl/meshview.py, line 275)]
signature: def drawMesh(ax, mesh, fitView=True, **kwargs):

Draw a 2d mesh into a given ax.

Set the limits of the ax tor the mesh extent.

Parameters
----------
ax : mpl axe instance
    Axis instance where the mesh is plotted.
mesh : :gimliapi:`GIMLI::Mesh`
    The 2D mesh which will be drawn.
fitView : bool [True]
    Adjust ax limits to mesh bounding box.

Keyword Arguments
-----------------
**kwargs
    Additional kwargs forward to drawPLC or drawMeshBoundaries.

%(drawMeshBoundaries)

%(drawPLC)

Examples
--------
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import pygimli as pg
>>> from pygimli.viewer.mpl import drawMesh
>>> n = np.linspace(1, 2, 10)
>>> mesh = pg.createGrid(x=n, y=n)
>>> fig, ax = plt.subplots()
>>> drawMesh(ax, mesh)
>>> plt.show()

[docstring: pygimli.viewer.mpl.meshview.drawModel (pygimli/viewer/mpl/meshview.py, line 322)]
signature: def drawModel(ax, mesh, data=None, tri=False, rasterized=False, cMin=None, cMax=None, logScale=False, xlabel=None, ylabel=None, fitView=True, verbose=False, **kwargs):

Draw a 2d mesh and color the cell by the data.

Parameters
----------
ax : mpl axis instance, optional
    Axis instance where the mesh is plotted (default is current axis).
mesh : :gimliapi:`GIMLI::Mesh`
    The plotted mesh to browse through.
data : array, optional
    Data to draw. Should either equal numbers of cells or nodes of the
    corresponding `mesh`.
tri : boolean, optional
    use MPL tripcolor (experimental)
rasterized : boolean, optional
    Rasterize mesh patches to reduce file size and avoid zooming artifacts
    in some PDF viewers.
fitView : bool [True]
    Adjust ax limits to mesh bounding box.

Keyword Arguments
-----------------
**kwargs
    Additional kwargs forwarded to the draw functions and mpl methods,
    respectively.

Returns
-------
gci : matplotlib graphics object

Examples
--------
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import pygimli as pg
>>> from pygimli.viewer.mpl import drawModel
>>> n = np.linspace(0, -2, 11)
>>> mesh = pg.createGrid(x=n, y=n)
>>> mx = pg.x(mesh.cellCenter())
>>> my = pg.y(mesh.cellCenter())
>>> data = np.cos(1.5 * mx) * np.sin(1.5 * my)
>>> fig, ax = plt.subplots()
>>> drawModel(ax, mesh, data)
<matplotlib.collections.PolyCollection object at ...>

[docstring: pygimli.viewer.mpl.meshview.drawSelectedMeshBoundaries (pygimli/viewer/mpl/meshview.py, line 421)]
signature: def drawSelectedMeshBoundaries(ax, boundaries, color=None, linewidth=1.0, linestyle='-', **kwargs):

Draw mesh boundaries into a given axes.

Parameters
----------
ax: matplotlib axes
    axes to plot into
boundaries: :gimliapi:`GIMLI::Mesh` boundary vector
    collection of boundaries to plot
color: matplotlib color | str [None]
    matching color or string, else colors are according to markers
linewidth: float [1.0]
    line width
linestyles: linestyle for line collection, i.e., solid or dashed

Returns
-------
lco: matplotlib line collection object

[docstring: pygimli.viewer.mpl.meshview.drawSelectedMeshBoundariesShadow (pygimli/viewer/mpl/meshview.py, line 473)]
signature: def drawSelectedMeshBoundariesShadow(ax, boundaries, first='x', second='y', color=(0.3, 0.3, 0.3, 1.0)):

Draw mesh boundaries as shadows into a given axes.

Attributes
----------
ax: matplotlib axes
    axes to plot into
boundaries: :gimliapi:`GIMLI::Mesh` boundary vector
    collection of boundaries to plot
first: str [``x``|``y``]
    Attribute names to retrieve from nodes.
second: str [``x``|``y``]
    Attribute names to retrieve from nodes.
color: matplotlib color | str [None]
    matching color or string, else colors are according to markers
linewidth: float [1.0]
    line width

Returns
-------
lco: matplotlib line collection object

[docstring: pygimli.viewer.mpl.meshview.drawBoundaryMarkers (pygimli/viewer/mpl/meshview.py, line 518)]
signature: def drawBoundaryMarkers(ax, mesh, clipBoundaryMarkers=False, **kwargs):

Draw boundary markers for mesh.boundaries with marker != 0

Args
----
mesh: :gimliapi:`GIMLI::Mesh`
    Mesh that have the boundary markers.

clipBoundaryMarkers: bool [False]
    Clip boundary marker to the axes limits if needed.

Keyword Arguments
----------------
**kwargs
    Forwarded to plot

Examples
--------
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> c0 = mt.createCircle(pos=(0.0, 0.0), radius=1, nSegments=4)
>>> l0 = mt.createPolygon([[-0.5, 0.0], [.5, 0.0]], boundaryMarker=2)
>>> l1 = mt.createPolygon([[-0.25, -0.25], [0.0, -0.5], [0.25, -0.25]],
...                       interpolate='spline', addNodes=4,
...                       boundaryMarker=3)
>>> l2 = mt.createPolygon([[-0.25, 0.25], [0.0, 0.5], [0.25, 0.25]],
...                       interpolate='spline', addNodes=4,
...                       isClosed=True, boundaryMarker=3)
>>> mesh = mt.createMesh([c0, l0, l1, l2], area=0.01)
>>> ax, _ = pg.show(mesh)
>>> pg.viewer.mpl.drawBoundaryMarkers(ax, mesh)

[docstring: pygimli.viewer.mpl.meshview.drawMeshBoundaries (pygimli/viewer/mpl/meshview.py, line 594)]
signature: def drawMeshBoundaries(ax, mesh, hideMesh=False, useColorMap=False, fitView=True, lw=None, color=None, **kwargs):

Draw mesh on ax with boundary conditions colorized.

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`

hideMesh : bool [False]
    Show only the boundary of the mesh and omit inner edges that
    separate the cells.
useColorMap : bool[False]
    Apply the default colormap to boundaries with marker values > 0
fitView : bool [True]
    Adjust ax limits to mesh bounding box.
lw : float [None]
    Linewidth. When set to None then lw depends on boundary marker.
    Linewidth [0.3] for edges with marker == 0 if hideMesh is False.
color : None
    Color for special lines. If set to None automatic "black".

Examples
--------
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import pygimli as pg
>>> from pygimli.viewer.mpl import drawMeshBoundaries
>>> n = np.linspace(0, -2, 11)
>>> mesh = pg.createGrid(x=n, y=n)
>>> for bound in mesh.boundaries():
...     if not bound.rightCell():
...         bound.setMarker(pg.core.MARKER_BOUND_MIXED)
...     if bound.center().y() == 0:
...         bound.setMarker(pg.core.MARKER_BOUND_HOMOGEN_NEUMANN)
>>> fig, ax = plt.subplots()
>>> drawMeshBoundaries(ax, mesh)

[docstring: pygimli.viewer.mpl.meshview.drawPLC (pygimli/viewer/mpl/meshview.py, line 687)]
signature: def drawPLC(ax, mesh, fillRegion=True, regionMarker=True, boundaryMarkers=False, showNodes=False, fitView=True, **kwargs):

Draw 2D PLC into given axes.

Parameters
----------
ax : mpl axe

mesh : :gimliapi:`GIMLI::Mesh`

fillRegion: bool [True]
    Fill the regions with default colormap.
regionMarker: bool [True]
    Show region marker.
boundaryMarkers: bool [False]
    Show boundary marker.
showNodes: bool [False]
    Draw all nodes as little dots.
fitView : bool [True]
    Adjust ax limits to mesh bounding box.

Keyword Arguments
-----------------
**kwargs
    Additional kwargs forwarded to the draw functions and mpl methods,
    respectively.

Examples
--------
>>> import matplotlib.pyplot as plt
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> # Create geometry definition for the modelling domain
>>> world = mt.createWorld(start=[-20, 0], end=[20, -16],
...                        layers=[-2, -8], worldMarker=False)
>>> # Create a heterogeneous block
>>> block = mt.createRectangle(start=[-6, -3.5], end=[6, -6.0],
...                            marker=10,  boundaryMarker=10, area=0.1)
>>> fig, ax = plt.subplots()
>>> geom = world + block
>>> _ = pg.viewer.mpl.drawPLC(ax, geom)

[docstring: pygimli.viewer.mpl.meshview._createCellPolygon (pygimli/viewer/mpl/meshview.py, line 828)]
signature: def _createCellPolygon(cell):

Utility function to polygon for cell shape to be used by MPL.

[docstring: pygimli.viewer.mpl.meshview.createMeshPatches (pygimli/viewer/mpl/meshview.py, line 844)]
signature: def createMeshPatches(ax, mesh, rasterized=False, verbose=True):

Utility function to create 2d mesh patches within a given ax.

[docstring: pygimli.viewer.mpl.meshview.createTriangles (pygimli/viewer/mpl/meshview.py, line 866)]
signature: def createTriangles(mesh):

Generate triangle objects for later drawing.

Creates triangle for each 2D triangle cell or 3D boundary.
Quads will be split into two triangles.
Result will be cached into mesh._triData.

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    2D mesh or 3D mesh

Returns
-------
x : numpy array
    x position of nodes
y : numpy array
    x position of nodes
triangles : numpy array Cx3
    cell indices for each triangle, quad or boundary face
z : numpy array
    z position for given indices
dataIdx : list of int
    List of indices for a data array

[docstring: pygimli.viewer.mpl.meshview.drawField (pygimli/viewer/mpl/meshview.py, line 926)]
signature: def drawField(ax, mesh, data=None, levels=None, nLevs=5, cMin=None, cMax=None, nCols=None, logScale=False, fitView=True, **kwargs):

Draw mesh with scalar field data.

Draw scalar field into MPL axes using matplotlib triplot.
Only for triangle/quadrangle meshes currently

Parameters
----------
ax : Matplotlib axis object

mesh : :gimliapi:`GIMLI::Mesh`
    2D mesh
data: iterable
    Scalar field values. Can be of length mesh.cellCount()
    or mesh.nodeCount().
levels : iterable of type float
    Values for contour lines. If empty auto generated from nLevs.
nLevs : int
    Number of contour levels based on cMin, cMax and logScale.
cMin : float [None]
    Minimal contour value. If None min(data).
cMax : float [None]
    Maximal contour value. If None max(data).
logScale : bool [False]
    Levels and colors distributes with logarithmic scale.
fitView : bool [True]
    Adjust ax limits to mesh bounding box.

Keyword Arguments
-----------------
shading: 'flat' | 'gouraud'

fillContour: [True]

contourLines: [True]
**kwargs
    Additional kwargs forwarded to ax.tripcolor,
    ax.tricontour, ax.tricontourf

Returns
-------
gci : image object
    The current image object useful for post color scaling

Examples
--------
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import pygimli as pg
>>> from pygimli.viewer.mpl import drawField
>>> n = np.linspace(0, -2, 11)
>>> mesh = pg.createGrid(x=n, y=n)
>>> nx = pg.x(mesh.positions())
>>> ny = pg.y(mesh.positions())
>>> data = np.cos(1.5 * nx) * np.sin(1.5 * ny)
>>> fig, ax = plt.subplots()
>>> tri = drawField(ax, mesh, data)

[docstring: pygimli.viewer.mpl.meshview.drawStreamLines (pygimli/viewer/mpl/meshview.py, line 1061)]
signature: def drawStreamLines(ax, mesh, u, nx=25, ny=25, **kwargs):

Draw streamlines for the gradients of field values u on a mesh.

The matplotlib routine streamplot needs equidistant spacings so
we interpolate first on a grid defined by nx and ny nodes.
Additionally arguments are piped to streamplot.

This works only for rectangular regions.
You should use pg.viewer.mpl.drawStreams, which is more comfortable and
more flexible.

Parameters
----------
ax : mpl axe

mesh : :gimliapi:`GIMLI::Mesh`
    2D mesh
u : iterable float
    Scalar data field.

[docstring: pygimli.viewer.mpl.meshview.drawStreamLine (pygimli/viewer/mpl/meshview.py, line 1106)]
signature: def drawStreamLine(ax, mesh, c, data, dataMesh=None, linewidth=1.0, dropTol=0.0, **kwargs):

Draw a single streamline.

Draw a single streamline into a given mesh for given data stating at
the center of cell c.
The Streamline will be enlarged until she reached a cell that
already contains a streamline.

TODO
    linewidth and color depends on absolute velocity
    or background color saturation

Parameters
----------
ax : matplotlib.ax
    ax to draw into
mesh : :gimliapi:`GIMLI::Mesh`
    2d mesh
c : :gimliapi:`GIMLI::Cell`
    Start point is c.center()
data : iterable float | [float, float]
    If data is an array (per cell or node) gradients are calculated
    otherwise the data will be interpreted as vector field per nodes or
    cell centers.
dataMesh : :gimliapi:`GIMLI::Mesh` [None]
    Optional mesh for the data. If you want high resolution
    data to plot on coarse draw mesh.
linewidth : float [1.0]
    Streamline linewidth
dropTol : float [0.0]
    Don't draw stream lines with velocity lower than drop tolerance.

Keyword Arguments
-----------------
**kwargs
    arrowSize: int
        Size of the arrow's head.
    arrowColor: str
        Color of the arrow's head.
    Additional kwargs are forwarded to mpl.LineCollection, mpl.Polygon

[docstring: pygimli.viewer.mpl.meshview.drawStreams (pygimli/viewer/mpl/meshview.py, line 1216)]
signature: def drawStreams(ax, mesh, data, startStream=3, coarseMesh=None, quiver=False, **kwargs):

Draw streamlines based on an unstructured mesh.

Every cell contains only one streamline and every new stream line
starts in the center of a cell. You can alternatively provide a second mesh
with coarser mesh to draw streams for.

Parameters
----------
ax : matplotlib.ax
    ax to draw into
mesh : :gimliapi:`GIMLI::Mesh`
    2d mesh
data : iterable float | [float, float] | pg.PosVector
    If data is an array (per cell or node) gradients are calculated
    otherwise the data will be interpreted as vector field per nodes or
    cell centers.
startStream : int
    variate the start stream drawing, try values from 1 to 3 what every
    you like more.
coarseMesh : :gimliapi:`GIMLI::Mesh`
    Instead of draw a stream for every cell in mesh, draw a streamline
    segment for each cell in coarseMesh.
quiver : bool [False]
    Draw arrows instead of streamlines.

Keyword Arguments
-----------------
**kwargs
    Additional kwargs forwarded to axe.quiver, drawStreamLine

Examples
--------
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import pygimli as pg
>>> from pygimli.viewer.mpl import drawStreams
>>> n = np.linspace(0, 1, 10)
>>> mesh = pg.createGrid(x=n, y=n)
>>> nx = pg.x(mesh.positions())
>>> ny = pg.y(mesh.positions())
>>> data = np.cos(1.5 * nx) * np.sin(1.5 * ny)
>>> fig, ax = plt.subplots()
>>> drawStreams(ax, mesh, data, color='red')
>>> drawStreams(ax, mesh, data, dropTol=0.9)
>>> drawStreams(ax, mesh, pg.solver.grad(mesh, data),
...             color='green', quiver=True)
>>> ax.set_aspect('equal')
>>> pg.wait()

[docstring: pygimli.viewer.mpl.meshview.drawSensors (pygimli/viewer/mpl/meshview.py, line 1355)]
signature: def drawSensors(ax, sensors, diam=None, coords=None, **kwargs):

Draw sensor positions as black dots with a given diameter.

Parameters
----------
ax : mpl axe instance

sensors : vector or list of RVector3
    List of positions to plot.
diam : float [None]
    Diameter (absolute in m) of circles (None leads to point distance by 4).
coords: (int, int) [0, 1]
    Coordinates to take (usually x and y).

Keyword Arguments
-----------------
**kwargs
    Additional kwargs forwarded to mpl.PatchCollection, mpl.Circle

sensorMarker:
    Also 'sm'. Set marker style: 'o' Circle, 'v' Triangle pointing down.

Examples
--------
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import pygimli as pg
>>> from pygimli.viewer.mpl import drawSensors
>>> sensors = np.random.rand(5, 2)
>>> fig, ax = pg.plt.subplots()
>>> drawSensors(ax, sensors, diam=0.02, coords=[0, 1])
>>> ax.set_aspect('equal')
>>> pg.wait()

[docstring: pygimli.viewer.mpl.meshview._createParameterContraintsLines (pygimli/viewer/mpl/meshview.py, line 1426)]
signature: def _createParameterContraintsLines(mesh, cMat, cWeights=None):

Create line segments representing constrains.
    

[docstring: pygimli.viewer.mpl.meshview.drawParameterConstraints (pygimli/viewer/mpl/meshview.py, line 1508)]
signature: def drawParameterConstraints(ax, mesh, cMat, cWeights=None):

Draw inter parameter constraints between cells.

Parameters
----------
ax : MPL axes

mesh : :gimliapi:`GIMLI::Mesh`
    2d mesh
cMat : :gimliapi:`GIMLI::SparseMapMatrix`
    ConstraintsMatrix
cWeights : iterable float
    Weights for all constraints. Need to have a lengths == cMat.rows()

[docstring: pygimli.viewer.mpl.meshview.drawCWeight (pygimli/viewer/mpl/meshview.py, line 1547)]
signature: def drawCWeight(ax, mesh, cweight, lmin=0, lmax=0.8, cmin=0.1, cmax=1, min_plot=0.02, color='black', cell_indices=None):

Draw given cweights defined for given mesh on given ax.

Parameters
----------
ax: plt.ax
    Ax to plot constraint weights in.
mesh: pg.Mesh
    Mesh object where the constraints are defined in.
cweight: np.ndarray
    Constraint values to be plotted.
lmin: float [ 0 ]
    Minimum linewidth for maximum cweight defined via **cmax**.
    Note that by default high constraint values are plotted with thinner
    lines.
lmin: float [ 0.8 ]
    Maximum linewidth for minimum cweight defined via **cmin**.
cmin: float [ 0 ]
    Minimum constraint weight to plot. All values smaller than cmin are
    plotted with the same linewidth as cmin.
cmax: float [ 1 ]
    Maximum constraint weight to plot. All values greater than cmax are
    plotted with the same linewidth as cmax.
min_plot: float [ 0.02 ]
    Minimum linewidth to plot to avoid large pdfs.
color: string [ 'black' ]
    Color of lines.
f(cweight) -> linewidth:
    (cmin, cmax) -> (lmax, lmin) if cmin < cweight < cmax
