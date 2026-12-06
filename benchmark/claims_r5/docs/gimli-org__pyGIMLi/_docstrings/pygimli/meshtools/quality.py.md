# Docstrings from pygimli/meshtools/quality.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.meshtools.quality (pygimli/meshtools/quality.py, line 1)]
signature: module pygimli.meshtools.quality

Tools to assess the quality of unstructured meshes.
---------------------------------------------------

Quality measures are based on the following review article:

Field, D. A. (2000), Qualitative measures for initial meshes. Int. J. Numer.
Meth. Engng., 47: 887–906.

[docstring: pygimli.meshtools.quality._boundaryLengths (pygimli/meshtools/quality.py, line 16)]
signature: def _boundaryLengths(cell):

Return boundary lengths of a given cell.

[docstring: pygimli.meshtools.quality._unitVector (pygimli/meshtools/quality.py, line 22)]
signature: def _unitVector(vector):

Return the unit vector of the vector.

[docstring: pygimli.meshtools.quality._angleBetween (pygimli/meshtools/quality.py, line 27)]
signature: def _angleBetween(v1, v2):

Return the angle (in degrees) between vectors v1 and v2.

Examples
--------
>>> print(_angleBetween((1, 0, 0), (1, 0, 0)))
0.0
>>> print(_angleBetween((1, 0, 0), (-1, 0, 0)))
180.0

[docstring: pygimli.meshtools.quality._cellAngles (pygimli/meshtools/quality.py, line 43)]
signature: def _cellAngles(cell):

Return angles of a triangular cell.

Examples
--------
[code block removed]

[docstring: pygimli.meshtools.quality.eta (pygimli/meshtools/quality.py, line 76)]
signature: def eta(cell):

Return default triangle quality (eta) of a given cell.

The quality measure relates the area of the triangle (a)
to its edge lengths (l1, l2, l3).

.. math::

    \eta = \frac{4\sqrt{3}a}{l_1^2 + l_2^2 + l_3^2}

[docstring: pygimli.meshtools.quality.minimumAngle (pygimli/meshtools/quality.py, line 89)]
signature: def minimumAngle(cell):

Return the normalized minimum angle of a given cell.

[docstring: pygimli.meshtools.quality.nsr (pygimli/meshtools/quality.py, line 94)]
signature: def nsr(cell):

Return the normalized shape ratio (NSR) for a given cell.

Also referred to as the radius ratio, as it is described by
the ratio between the inradius (r) and the circumradius (R).

.. math::

    \rho = \frac{2r}{R}

[docstring: pygimli.meshtools.quality.quality (pygimli/meshtools/quality.py, line 112)]
signature: def quality(mesh, measure='eta'):

Return the quality of a given triangular mesh.

Parameters
----------
mesh : mesh object
    Mesh for which the quality is calculated.
measure : quality measure, str
    Can be either "eta", "nsr", or "minimumAngle".

Examples
--------
>>> # no need to import matplotlib
>>> import pygimli as pg
>>> from pygimli.meshtools import polytools as plc
>>> from pygimli.meshtools import quality
>>> # Create Mesh
>>> world = plc.createWorld(start=[-10, 0], end=[10, -10],
...                         marker=1, worldMarker=False)
>>> c1 = plc.createCircle(pos=[0.0, -5.0], radius=3.0, area=.3)
>>> mesh = pg.meshtools.createMesh([world, c1], quality=21.3)
>>> # Compute and show quality
>>> q = quality(mesh, measure="nsr")
>>> ax, _ = pg.show(mesh, q, cMap="RdYlGn", showMesh=True, cMin=0.5,
...                 cMax=1.0, label="Normalized shape ratio")

See also
--------
eta, nsr, minimumAngle
