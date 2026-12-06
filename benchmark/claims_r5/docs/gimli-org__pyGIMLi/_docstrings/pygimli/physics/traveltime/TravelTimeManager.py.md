# Docstrings from pygimli/physics/traveltime/TravelTimeManager.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.traveltime.TravelTimeManager (pygimli/physics/traveltime/TravelTimeManager.py, line 1)]
signature: module pygimli.physics.traveltime.TravelTimeManager

Class for managing first arrival travel time inversions.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager (pygimli/physics/traveltime/TravelTimeManager.py, line 15)]
signature: class TravelTimeManager(MeshMethodManager):

Manager for refraction seismics (traveltime tomography).

TODO Document main members and use default MethodManager interface
e.g., self.inv, self.fop, self.paraDomain, self.mesh, self.data

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.__init__ (pygimli/physics/traveltime/TravelTimeManager.py, line 22)]
signature: def __init__(self, data=None, **kwargs):

Create an instance of the Traveltime manager.

Parameters
----------
data: :gimliapi:`GIMLI::DataContainer` | str
    You can initialize the Manager with data or give them a dataset
    when calling the inversion.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.velocity (pygimli/physics/traveltime/TravelTimeManager.py, line 41)]
signature: def velocity(self):

Return velocity vector (the inversion model).

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.createForwardOperator (pygimli/physics/traveltime/TravelTimeManager.py, line 47)]
signature: def createForwardOperator(self, **kwargs):

Create default forward operator for Traveltime modelling.

Your want your Manager use a special forward operator you can add them
here on default Dijkstra is used.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.load (pygimli/physics/traveltime/TravelTimeManager.py, line 60)]
signature: def load(self, fileName):

Load any supported data file.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.createMeshMovedToMeshManager (pygimli/physics/traveltime/TravelTimeManager.py, line 66)]
signature: def createMeshMovedToMeshManager(self, data=None, **kwargs):

Create default inversion mesh.

Inversion mesh for traveltime inversion does not need boundary region.

Args
----
data: DataContainer
    Data container to read sensors from.

Keyword Args
------------
Forwarded to `:py:func:pygimli.meshtools.createParaMesh`

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.checkData (pygimli/physics/traveltime/TravelTimeManager.py, line 90)]
signature: def checkData(self, data):

Return data from container.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.checkError (pygimli/physics/traveltime/TravelTimeManager.py, line 100)]
signature: def checkError(self, err, dataVals):

Return relative error.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.applyMesh (pygimli/physics/traveltime/TravelTimeManager.py, line 111)]
signature: def applyMesh(self, mesh, secNodes=None, ignoreRegionManager=False):

Apply mesh, i.e. set mesh in the forward operator class.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.simulate (pygimli/physics/traveltime/TravelTimeManager.py, line 124)]
signature: def simulate(self, mesh=None, scheme=None, slowness=None, vel=None, seed=None, secNodes=2, noiseLevel=0.0, noiseAbs=0.0, **kwargs):

Simulate traveltime measurements.

Perform the forward task for a given mesh, a slowness distribution (per
cell) and return data (traveltime) for a measurement scheme.

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    Mesh to calculate for or use the last known mesh.
scheme: :gimliapi:`GIMLI::DataContainer`
    Data measurement scheme needs 's' for shot and 'g' for geophone
    data token.
slowness : array(mesh.cellCount()) | array(N, mesh.cellCount())
    Slowness distribution for the given mesh cells can be:

    * a single array of len mesh.cellCount()
    * a matrix of N slowness distributions of len mesh.cellCount()
    * a slowness map [[marker0, slow0], [marker1, slow1], ...]
vel : array(mesh.cellCount()) | array(N, mesh.cellCount())
    Velocity distribution for the mesh cells (overwrites slowness!).
secNodes: int [2]
    Number of refinement nodes to increase accuracy of the forward
    calculation.
noiseLevel: float [0.0]
    Add relative noise to the simulated data. noiseLevel*100 in %
noiseAbs: float [0.0]
    Add absolute noise to the simulated data in ms.
seed: int [None]
    Seed the random generator for the noise.

Keyword Arguments
-----------------
returnArray: [False]
    Return only the calculated times.
verbose: [self.verbose]
    Overwrite verbose level.
**kwargs
    Additional kwargs ...

Returns
-------
t : array(N, data.size()) | DataContainer
    The resulting simulated travel time values (returnArray=True)
    or DataContainer containing them in t field (returnArray=False).
    Either one column array or matrix in case of slowness matrix.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.invert (pygimli/physics/traveltime/TravelTimeManager.py, line 217)]
signature: def invert(self, data=None, useGradient=True, vTop=500, vBottom=5000, secNodes=None, **kwargs):

Invert data.

Parameters
----------
data : pg.DataContainer()
    Data container with at least SensorIndices 's g' (shot/geophone) &
    data values 't' (traveltime in s) and 'err' (absolute error in s)
useGradient: bool [True]
    Use gradient starting model typical for refraction cases.
    For crosshole tomography geometry you should set this to False for
    a non-gradient (e.g. homogeneous) starting model.
vTop: float
    Top velocity for gradient starting model.
vBottom: float
    Bottom velocity for gradient starting model.
secNodes: int [2]
    Number of secondary nodes for accuracy of forward computation.

Returns
-------
model:
    Mapped (for paradomain) velocity model.

Keyword Arguments
-----------------
** kwargs:
    Inversion related arguments:
    See :py:mod:`pygimli.frameworks.MeshMethodManager.invert`

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.showFit (pygimli/physics/traveltime/TravelTimeManager.py, line 273)]
signature: def showFit(self, axs=None, firstPicks=True, **kwargs):

Show data fit as first-break picks or apparent velocity.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.showMisfit (pygimli/physics/traveltime/TravelTimeManager.py, line 283)]
signature: def showMisfit(self):

Show data misfit (traveltime) color-coded.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.getRayPaths (pygimli/physics/traveltime/TravelTimeManager.py, line 291)]
signature: def getRayPaths(self, model=None):

Compute ray paths.

If model is not specified, the last calculated Jacobian is used.

Parameters
----------
model : array
    Velocity model for which to calculate and visualize ray paths (the
    default is model for last Jacobian calculation in self.velocity).

Returns
-------
list of two-column array holding x and y positions

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.drawRayPaths (pygimli/physics/traveltime/TravelTimeManager.py, line 324)]
signature: def drawRayPaths(self, ax, model=None, rayPaths=None, **kwargs):

Draw the the ray paths for model or last model.

If model is not specified, the last calculated Jacobian is used.

Parameters
----------
rayPaths : list of np.array
    x/y column array with ray point positions
model : array
    Velocity model for which to calculate and visualize ray paths (the
    default is model for last Jacobian calculation in self.velocity).
ax : matplotlib.axes object
    To draw the model and the path into.
**kwargs : type
    Additional arguments passed to LineCollection (alpha, linewidths,
    color, linestyles).

Returns
-------
lc : matplotlib.LineCollection

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.showRayPaths (pygimli/physics/traveltime/TravelTimeManager.py, line 359)]
signature: def showRayPaths(self, model=None, ax=None, **kwargs):

Show the model with ray paths for given model.

If not model specified, the last calculated Jacobian is taken.

Parameters
----------
model : array
    Velocity model for which to calculate and visualize ray paths (the
    default is model for last Jacobian calculation in self.velocity).
ax : matplotlib.axes object
    To draw the model and the path into.
**kwargs : type
    forward to drawRayPaths

Returns
-------
ax : matplotlib.axes object
cb : matplotlib.colorbar object (only if model is provided)

Examples
--------
>>> import pygimli as pg
>>> from pygimli.physics import traveltime as tt
>>>
>>> x, y = 8, 6
>>> mesh = pg.createGrid(x, y)
>>> data = tt.createRAData([(0, 0)] + [(x, i) for i in range(y)],
...                       shotDistance=y+1)
>>> data["t"] = 1.0
>>> mgr = tt.Manager(data)
>>> mgr.applyMesh(mesh, secNodes=10)
>>> ax, cb = mgr.showRayPaths(showMesh=True, diam=0.1)

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.rayCoverage (pygimli/physics/traveltime/TravelTimeManager.py, line 410)]
signature: def rayCoverage(self):

Ray coverage, i.e. summed raypath lengths.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.createTraveltimefield (pygimli/physics/traveltime/TravelTimeManager.py, line 416)]
signature: def createTraveltimefield(self, v=None, startPos=None, withSec=False):

Compute a single traveltime field.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.standardizedCoverage (pygimli/physics/traveltime/TravelTimeManager.py, line 432)]
signature: def standardizedCoverage(self):

Standardized coverage vector (0|1) using neighbor info.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.showCoverage (pygimli/physics/traveltime/TravelTimeManager.py, line 439)]
signature: def showCoverage(self, ax=None, name='coverage', **kwargs):

Show the ray coverage in log-scale.

[docstring: pygimli.physics.traveltime.TravelTimeManager.TravelTimeManager.saveResult (pygimli/physics/traveltime/TravelTimeManager.py, line 450)]
signature: def saveResult(self, folder=None, size=(16, 10), verbose=False, **kwargs):

Save the results in a specified (or date-time derived) folder.

Saved items are:
    * Resulting inversion model
    * Velocity vector
    * Coverage vector
    * Standardized coverage vector
    * Mesh (bms and vtk with results)

Args
----
path: str[None]
    Path to save into. If not set the name is automatically created
size: (float, float) (16,10)
    Figure size.

Keyword Args
------------
Will be forwarded to showResults

Returns
-------
str:
    Name of the result path.
