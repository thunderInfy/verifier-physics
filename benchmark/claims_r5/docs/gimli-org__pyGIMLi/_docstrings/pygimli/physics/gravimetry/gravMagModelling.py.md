# Docstrings from pygimli/physics/gravimetry/gravMagModelling.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.gravimetry.gravMagModelling (pygimli/physics/gravimetry/gravMagModelling.py, line 1)]
signature: module pygimli.physics.gravimetry.gravMagModelling

Gravimetrical Modelling - numerical and analytical tools.

[docstring: pygimli.physics.gravimetry.gravMagModelling.BZPoly (pygimli/physics/gravimetry/gravMagModelling.py, line 37)]
signature: def BZPoly(pnts, poly, mag, openPoly=False):

Vertical magnetic gradient for polygon.

Parameters
----------
pnts : list
    Measurement points [[p1x, p1z], [p2x, p2z],...]
poly : list
    Polygon [[p1x, p1z], [p2x, p2z],...]
mag : [M_x, M_y, M_z]
    Magnetization = [M_x, M_y, M_z]

[docstring: pygimli.physics.gravimetry.gravMagModelling.BaZSphere (pygimli/physics/gravimetry/gravMagModelling.py, line 55)]
signature: def BaZSphere(pnts, R, pos, M):

Magnetic anomaly for a sphere.

Calculate the vertical component of the anomalous magnetic field Bz for a
buried sphere at position pos with radius R for a given magnetization M at
measurement points pnts.

Parameters
----------
pnts : [[x,y,z], ]
    measurement points -- array[x,y,z]
R : float
    radius
pos : [float, float, float]
    [x,y,z] -- sphere center
M : [float, float, float]
    [Mx, My, Mz] -- magnetization

[docstring: pygimli.physics.gravimetry.gravMagModelling.BaZCylinderHoriz (pygimli/physics/gravimetry/gravMagModelling.py, line 77)]
signature: def BaZCylinderHoriz(pnts, R, pos, M):

Magnetic anomaly for a horizontal cylinder.

Calculate the vertical component of the anomalous magnetic field Bz for a
buried horizontal cylinder at position pos with radius R for a given
magnetization M at measurement points pnts.

TODO .. only 2D atm

Parameters
----------
pnts : [[x,z], ]
    measurement points -- array[x,y,z]
R : float
    radius
pos : [float, float]
    [x,z] -- sphere center
M : [float, float]
    [Mx, Mz] -- magnetization

[docstring: pygimli.physics.gravimetry.gravMagModelling.poissonEoetvoes (pygimli/physics/gravimetry/gravMagModelling.py, line 102)]
signature: def poissonEoetvoes(dg):

Conversion of gravity to magnetic anomaly.

[docstring: pygimli.physics.gravimetry.gravMagModelling.uSphere (pygimli/physics/gravimetry/gravMagModelling.py, line 109)]
signature: def uSphere(r, rad, rho, pos=None):

Gravitational potential of a sphere.

Gravitational potential of a sphere with radius and density at a
given position.

.. math:: u = -G * dM * \frac{1}{r}

Parameters
----------
r : [float, float, float]
    position vector
rad : float
    radius of the sphere
rho : float
    density
pos : [float, float, float]
    position of sphere (0.0, 0.0, 0.0)

[docstring: pygimli.physics.gravimetry.gravMagModelling.gradUSphere (pygimli/physics/gravimetry/gravMagModelling.py, line 133)]
signature: def gradUSphere(r, rad, rho, pos=(0.0, 0.0, 0.0)):

Gravitational field of a sphere.

.. math:: g = -G[m^3/(kg s^2)] * dM[kg] * 1/r^2 1/m^2] *
        \grad(r)[1/1] = [m^3/(kg s^2)] * [kg] * 1/m^2 * [1/1] == m/s^2

Parameters
----------
r : [float, float, float]
    position vector
rad : float
    radius of the sphere
rho : float
    density in [kg/m^3]

Returns
-------
[gx, gy, gz] : [float*3]
    gravitational acceleration (note that gz points negative)

[docstring: pygimli.physics.gravimetry.gravMagModelling.gradGZSphere (pygimli/physics/gravimetry/gravMagModelling.py, line 159)]
signature: def gradGZSphere(r, rad, rho, pos=(0.0, 0.0, 0.0)):

TODO WRITEME.

.. math:: g = -\nabla u

Parameters
----------
r : [float, float, float]
    position vector
rad : float
    radius of the sphere
rho : float
    density in [kg/m^3]

Returns
-------
    [\d g_z /\dx, \d g_z /\dy, \d g_z /\dz]

[docstring: pygimli.physics.gravimetry.gravMagModelling.uCylinderHoriz (pygimli/physics/gravimetry/gravMagModelling.py, line 185)]
signature: def uCylinderHoriz(pnts, rad, rho, pos=None):

Gravitational potential of horizonzal cylinder.

Parameters
----------
pnts : iterable
    measuring point locations
rad : float
    radius of the cylinder
rho : float
    density contrast in kg/m^3
pos : [float, float]
    x,z position of the cylinder axis

Returns
-------
gravimetric potential at the given points

[docstring: pygimli.physics.gravimetry.gravMagModelling.gradUCylinderHoriz (pygimli/physics/gravimetry/gravMagModelling.py, line 216)]
signature: def gradUCylinderHoriz(r, a, rho, pos=(0.0, 0.0)):

2D Gradient of gravimetric potential of horizontal cylinder.

.. math::
    g = -G[m^3/(kg s^2)] * dM[kg/m] * 1/r[1/m] * grad(r)[1/1] =
    [m^3/(kg s^2)] * [kg/m] * 1/m * [1/1] == m/s^2

Parameters
----------
r : list[[x, z]]
    Observation positions
a : float
    Cylinder radius in [meter]
pos : [x,z]
    Center position of cylinder.
rho : float
    Delta density in [kg/m^3]

Returns
-------
g : [dudx, dudz]
    Gradient of gravimetry potential [mGal].

[docstring: pygimli.physics.gravimetry.gravMagModelling.gradGZCylinderHoriz (pygimli/physics/gravimetry/gravMagModelling.py, line 245)]
signature: def gradGZCylinderHoriz(r, a, rho, pos=(0.0, 0.0)):

TODO WRITEME.

.. math:: g = -grad u(r), with r = [x,z], |r| = \sqrt{x^2+z^2}

Parameters
----------
r : list[[x, z]]
    Observation positions
a : float
    Cylinder radius in [meter]
rho :
    Density in [kg/m^3]

Returns
-------
grad gz, [gz_x, gz_z]

[docstring: pygimli.physics.gravimetry.gravMagModelling.gradUHalfPlateHoriz (pygimli/physics/gravimetry/gravMagModelling.py, line 274)]
signature: def gradUHalfPlateHoriz(pnts, t, rho, pos=(0.0, 0.0)):

Gravitational field od a horizontal half plate.

.. math:: g = -grad u,

Parameters
----------
pnts   :

t   :

rho :
    Density in [kg/m^3]

Returns
-------
gz:
    z-component of g
    .. math:: \nabla(\partial u/\partial\vec{r})_z

[docstring: pygimli.physics.gravimetry.gravMagModelling.gradGZHalfPlateHoriz (pygimli/physics/gravimetry/gravMagModelling.py, line 307)]
signature: def gradGZHalfPlateHoriz(pnts, t, rho, pos=(0.0, 0.0)):

TODO WRITEME.

.. math:: g = -\nabla u

Parameters
----------
pnts : array (:math:`n\times 2`)
    n 2 dimensional measurement points
t : float
    Plate thickness in :math:`[\text{m}]`
rho : float
    Density in :math:`[\text{kg}/\text{m}^3]`

Returns
-------
gz : array
    Gradient of z-component of g
    :math:`\nabla(\frac{\partial u}{\partial\vec{r}}_z)`

[docstring: pygimli.physics.gravimetry.gravMagModelling.lineIntegralZ_WonBevis (pygimli/physics/gravimetry/gravMagModelling.py, line 341)]
signature: def lineIntegralZ_WonBevis(p1, p2):

TODO WRITEME.

:cite:`WonBev1987`

Returns
-------
    g = -grad u =(Fx, 0.0, Fz), dFz(Fzx, Fzy, Fzz)

[docstring: pygimli.physics.gravimetry.gravMagModelling.calcPolyGz (pygimli/physics/gravimetry/gravMagModelling.py, line 437)]
signature: def calcPolyGz(pnts, poly, density=1.0, openPoly=False, forceOpen=False):

Calculate 2D gravimetric response at given points for a polygon.

Calculate 2D gravimetric response at given points for a polygon with
relative density change.

pnts must be numbered clockwise. Else change the sign of the result.
Return values are in mGal.

Bei der magnetischen Loesung fehlt vermutlich ein 1/4.Pi im won & Bevis
(oetvoes beziehung gl (9) ..... !!check this!!

[docstring: pygimli.physics.gravimetry.gravMagModelling.angle (pygimli/physics/gravimetry/gravMagModelling.py, line 476)]
signature: def angle(p1, p2, p3, Un):

Solidangle between planes O-p1-p2 and O-p2-p3.

Finds the angle between planes O-p1-p2 and O-p2-p3, where p1,p2,p3
are coordinates of three points, taken in ccw order as seen from origin O.
This is used by gravMag for finding the solid angle subtended by a polygon
at the origin. Un is the unit outward normal vector to the polygon.
After :cite:`SinghGup2001`.

[docstring: pygimli.physics.gravimetry.gravMagModelling.gravMagBoundarySinghGup (pygimli/physics/gravimetry/gravMagModelling.py, line 534)]
signature: def gravMagBoundarySinghGup(boundary):

3D numerical gravimetric response.

For U be gravimetric potential.
Calculate [dUdx, dUdy, dUdz] and [dUdzdx, dUdzdy, dUdzdz] at Origin
for a given boundary.
After :cite:`SinghGup2001`

[docstring: pygimli.physics.gravimetry.gravMagModelling.solveGravimetry (pygimli/physics/gravimetry/gravMagModelling.py, line 621)]
signature: def solveGravimetry(mesh, dDensity=None, pnts=None, complete=False):

Solve gravimetric response.

2D with :py:mod:`pygimli.physics.gravimetry.lineIntegralZ_WonBevis`

3D with :py:mod:`pygimli.physics.gravimetry.gravMagBoundarySinghGup`

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    2d or 3d mesh with or without cells.

dDensity : float | array
    Density difference.

    * float -- solve for positive boundary marker only.
        Assuming one inhomogeneity.
    * [[int, float]] -- solve for multiple positive boundaries TOIMPL
    * array -- solve for one delta density value per cell
    * None -- return per cell kernel matrix G TOIMPL

pnts : [[x_i, y_i]]
    List of measurement positions.

complete : bool [False]
    If True return whole solution or matrix for [dgx, dgy, dgz]

Returns
-------
dg : array OR
dz, dgz : arrays (if complete)

[docstring: pygimli.physics.gravimetry.gravMagModelling.GravityModelling2D (pygimli/physics/gravimetry/gravMagModelling.py, line 745)]
signature: class GravityModelling2D(pg.frameworks.MeshModelling):

Gravimetry modelling operator.

[docstring: pygimli.physics.gravimetry.gravMagModelling.GravityModelling2D.__init__ (pygimli/physics/gravimetry/gravMagModelling.py, line 748)]
signature: def __init__(self, points=None, **kwargs):

Initialize forward operator, optional with mesh and points.

You can specify both the mesh and the measuring points, or set the
latter after the mesh has been set.

Parameters
----------
mesh : pg.Mesh
    mesh for forward computation
points : array[x,y]
    measuring points

[docstring: pygimli.physics.gravimetry.gravMagModelling.GravityModelling2D.createStartmodel (pygimli/physics/gravimetry/gravMagModelling.py, line 768)]
signature: def createStartmodel(self, *args):

Create the default starting model.

[docstring: pygimli.physics.gravimetry.gravMagModelling.GravityModelling2D.setSensorPositions (pygimli/physics/gravimetry/gravMagModelling.py, line 772)]
signature: def setSensorPositions(self, pnts):

Set measurement locations. [[x,y,z],...].

[docstring: pygimli.physics.gravimetry.gravMagModelling.GravityModelling2D.response (pygimli/physics/gravimetry/gravMagModelling.py, line 777)]
signature: def response(self, model):

Calculate response for a given density distribution.

[docstring: pygimli.physics.gravimetry.gravMagModelling.GravityModelling2D.createJacobian (pygimli/physics/gravimetry/gravMagModelling.py, line 787)]
signature: def createJacobian(self, model):

Create Jacobian.

[docstring: pygimli.physics.gravimetry.gravMagModelling.GravityModelling2D.calcMatrix (pygimli/physics/gravimetry/gravMagModelling.py, line 793)]
signature: def calcMatrix(self):

Create Jacobian matrix (density-independent).
