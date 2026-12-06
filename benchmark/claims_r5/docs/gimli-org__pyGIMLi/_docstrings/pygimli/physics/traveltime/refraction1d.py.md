# Docstrings from pygimli/physics/traveltime/refraction1d.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.traveltime.refraction1d (pygimli/physics/traveltime/refraction1d.py, line 1)]
signature: module pygimli.physics.traveltime.refraction1d

Refraction for 1D layered Earth models.

[docstring: pygimli.physics.traveltime.refraction1d.simulateNlayerRefraction (pygimli/physics/traveltime/refraction1d.py, line 7)]
signature: def simulateNlayerRefraction(offsets, thk, vel, muteDirect=False):

First arrival of layered medium for one shot at the origin.

TODO
----
* Example
* Test

Parameters
----------
offset : iterable
    Offsets distances between shot and geophone
thk : iterable
    Thickness of the layers
vel : iterable
    Velocities for the layers
muteDirect : bool [False]
    Direct first arrivals will be muted.

Returns
-------
tt : np.array
    Traveltimes from origin to the offset positions.

[docstring: pygimli.physics.traveltime.refraction1d.RefractionNLayer (pygimli/physics/traveltime/refraction1d.py, line 49)]
signature: class RefractionNLayer(pg.core.ModellingBase):

Forward operator for 1D Refraction seismic with layered model.

[docstring: pygimli.physics.traveltime.refraction1d.RefractionNLayer.__init__ (pygimli/physics/traveltime/refraction1d.py, line 52)]
signature: def __init__(self, offset=0, nlay=3, vbase=1100, verbose=True):

Init forward operator. Model are velocity increases.

Parameters
----------
offset : iterable
    vector of offsets between shot and geophone
nlay : int
    number of layers
vbase : float
    base velocity (all values are above)

[docstring: pygimli.physics.traveltime.refraction1d.RefractionNLayer.thkVel (pygimli/physics/traveltime/refraction1d.py, line 71)]
signature: def thkVel(self, model):

Return thickness and velocity vectors from model.

[docstring: pygimli.physics.traveltime.refraction1d.RefractionNLayer.response (pygimli/physics/traveltime/refraction1d.py, line 77)]
signature: def response(self, model):

Return forward response f(m).

[docstring: pygimli.physics.traveltime.refraction1d.RefractionNLayerFix1stLayer (pygimli/physics/traveltime/refraction1d.py, line 84)]
signature: class RefractionNLayerFix1stLayer(pg.core.ModellingBase):

FOP for 1D Refraction seismic with layered model (e.g. water layer).

[docstring: pygimli.physics.traveltime.refraction1d.RefractionNLayerFix1stLayer.__init__ (pygimli/physics/traveltime/refraction1d.py, line 87)]
signature: def __init__(self, offset=0, nlay=3, v0=1465, d0=200, muteDirect=False, verbose=True):

Init forward operator for velocity increases with fixed 1st layer.

Parameters
----------
offset : iterable
    vector of offsets between shot and geophone
nlay : int
    number of layers
v0 : float
    First layer velocity (at the same time base velocity)
d0 : float
    Depth of first layer in meter.
muteDirect : bool [False]
    Mute the direct arrivals from the first layer.

[docstring: pygimli.physics.traveltime.refraction1d.RefractionNLayerFix1stLayer.thkVel (pygimli/physics/traveltime/refraction1d.py, line 113)]
signature: def thkVel(self, model):

Return thickness and velocity vectors from model.

[docstring: pygimli.physics.traveltime.refraction1d.RefractionNLayerFix1stLayer.response (pygimli/physics/traveltime/refraction1d.py, line 120)]
signature: def response(self, model):

Return forward response f(m).
