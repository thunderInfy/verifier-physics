# Docstrings from pygimli/physics/traveltime/modelling.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.traveltime.modelling (pygimli/physics/traveltime/modelling.py, line 1)]
signature: module pygimli.physics.traveltime.modelling

Modelling classes for managing first arrival travel-time problems.

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling (pygimli/physics/traveltime/modelling.py, line 12)]
signature: class TravelTimeDijkstraModelling(MeshModelling):

Forward modelling class for traveltime using Dijktras method.

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.__init__ (pygimli/physics/traveltime/modelling.py, line 15)]
signature: def __init__(self, **kwargs):

Initialise the Dijkstra travel-time forward operator.

Parameters
----------
secNodes : int
    Number of secondary nodes added to each mesh cell edge for
    accurate ray-path computation (default 3).
**kwargs :
    Forwarded to :class:`~pygimli.frameworks.MeshModelling`.

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.dijkstra (pygimli/physics/traveltime/modelling.py, line 41)]
signature: def dijkstra(self):

Return current Dijkstra graph associated to mesh and model.

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.createRefinedFwdMesh (pygimli/physics/traveltime/modelling.py, line 49)]
signature: def createRefinedFwdMesh(self, mesh):

Refine the current mesh for higher accuracy.

This is called automatic when accessing self.mesh() so it ensures any
effect of changing region properties (background, single).

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.setMeshPost (pygimli/physics/traveltime/modelling.py, line 62)]
signature: def setMeshPost(self, mesh):

Set mesh after forward operator has been initialized.

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.setDataPost (pygimli/physics/traveltime/modelling.py, line 66)]
signature: def setDataPost(self, data):

Set data after forward operator has been initialized.

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.createGraph (pygimli/physics/traveltime/modelling.py, line 70)]
signature: def createGraph(self, slowness):

Create Dijkstra graph.

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.createStartModel (pygimli/physics/traveltime/modelling.py, line 74)]
signature: def createStartModel(self, dataVals):

Create a starting model from data values (gradient or constant).

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.createJacobian (pygimli/physics/traveltime/modelling.py, line 95)]
signature: def createJacobian(self, par):

Create Jacobian (way matrix).

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.response (pygimli/physics/traveltime/modelling.py, line 102)]
signature: def response(self, par):

Return forward response (simulated traveltimes).

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.way (pygimli/physics/traveltime/modelling.py, line 108)]
signature: def way(self, s, g):

Return node indices for the way from the shot to the receiver.

The index is based on the given data, mesh and last known model.

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.drawModel (pygimli/physics/traveltime/modelling.py, line 115)]
signature: def drawModel(self, ax, model, **kwargs):

Draw the model.

[docstring: pygimli.physics.traveltime.modelling.TravelTimeDijkstraModelling.drawData (pygimli/physics/traveltime/modelling.py, line 124)]
signature: def drawData(self, ax, data=None, **kwargs):

Draw the data (as apparent velocity crossplot by default).

Parameters
----------
data: pg.DataContainer

[docstring: pygimli.physics.traveltime.modelling.FatrayDijkstraModellingInterpolate (pygimli/physics/traveltime/modelling.py, line 148)]
signature: class FatrayDijkstraModellingInterpolate(TravelTimeDijkstraModelling):

Shortest-path (Dijkstra) based travel time with fat ray jacobian.

[docstring: pygimli.physics.traveltime.modelling.FatrayDijkstraModellingInterpolate.__init__ (pygimli/physics/traveltime/modelling.py, line 151)]
signature: def __init__(self, frequency=100.0, **kwargs):

Initialise the fat-ray Dijkstra forward operator.

Parameters
----------
frequency : float
    Source frequency [Hz] controlling the width of the Fresnel zone.
**kwargs :
    Forwarded to :class:`TravelTimeDijkstraModelling`.

[docstring: pygimli.physics.traveltime.modelling.FatrayDijkstraModellingInterpolate.createJacobian (pygimli/physics/traveltime/modelling.py, line 169)]
signature: def createJacobian(self, slowness):

Generate Jacobian matrix using fat-ray after Jordi et al. (2016).

[docstring: pygimli.physics.traveltime.modelling.FatrayDijkstraModellingMidpoint (pygimli/physics/traveltime/modelling.py, line 211)]
signature: class FatrayDijkstraModellingMidpoint(TravelTimeDijkstraModelling):

Shortest-path (Dijkstra) based travel time with fat ray jacobian.

[docstring: pygimli.physics.traveltime.modelling.FatrayDijkstraModellingMidpoint.__init__ (pygimli/physics/traveltime/modelling.py, line 214)]
signature: def __init__(self, frequency=100.0, verbose=False):

Initialise the midpoint fat-ray Dijkstra forward operator.

Parameters
----------
frequency : float
    Source frequency [Hz] controlling the width of the Fresnel zone.
verbose : bool
    Enable verbose output.

[docstring: pygimli.physics.traveltime.modelling.FatrayDijkstraModellingMidpoint.setMesh (pygimli/physics/traveltime/modelling.py, line 232)]
signature: def setMesh(self, mesh, **kwargs):

Set mesh and create additional secondary Nodes in cell centers.

[docstring: pygimli.physics.traveltime.modelling.FatrayDijkstraModellingMidpoint.createJacobian (pygimli/physics/traveltime/modelling.py, line 244)]
signature: def createJacobian(self, slowness):

Generate Jacobian matrix using fat-ray after Jordi et al. (2016).
