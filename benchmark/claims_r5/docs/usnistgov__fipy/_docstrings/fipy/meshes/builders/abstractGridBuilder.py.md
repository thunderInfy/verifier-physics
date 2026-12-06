# Docstrings from fipy/meshes/builders/abstractGridBuilder.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.meshes.builders.abstractGridBuilder._AbstractGridBuilder.buildGridData (fipy/meshes/builders/abstractGridBuilder.py, line 15)]
signature: def buildGridData(self, ds, ns, overlap, communicator, cacheOccupiedNodes=False):

Build and save any information relevant to the construction of a grid.
Generalized to handle any dimension. Has side-effects.

Dimension specific functionality is built into `_buildOverlap` and
`_packOffset`, which are overridden by children of this class. Often,
this method is overridden (but always called) by children classes who
must distinguish between uniform and non-uniform behavior.

:Note:
    - `spatialNums` is a list whose elements are analogous to
        * `numberOfHorizontalRows`
        * `numberOfVerticalColumns`
        * `numberOfLayersDeep`
      though `spatialNums` may be of length 1, 2, or 3 depending on
      dimensionality.

Parameters
----------
ds : list
    Spacing in each grid direction, e.g. `[dx, dy]`
ns : list
    Number of grid spacings in each direction, e.g. `[nx, ny]`
offset : list
    Displacement of grid spacings, e.g., `[Ox, Oy]`

[docstring: fipy.meshes.builders.abstractGridBuilder._AbstractGridBuilder.gridData (fipy/meshes/builders/abstractGridBuilder.py, line 146)]
signature: def gridData(self):

`_getSpecificGridData` must be defined by children.

[docstring: fipy.meshes.builders.abstractGridBuilder._AbstractGridBuilder._calcPhysicalShape (fipy/meshes/builders/abstractGridBuilder.py, line 171)]
signature: def _calcPhysicalShape(self):

Return physical dimensions of `Grid`
        

[docstring: fipy.meshes.builders.abstractGridBuilder._AbstractGridBuilder.calcVertexCoordinates (fipy/meshes/builders/abstractGridBuilder.py, line 190)]
signature: def calcVertexCoordinates(d, n):

Calculate the positions of the vertices along an axis, based on the
specified `Cell` `d` spacing or list of `d` spacings.

Used by the `Grid` meshes.

[docstring: fipy.meshes.builders.abstractGridBuilder._AbstractGridBuilder._calcGlobalNumFaces (fipy/meshes/builders/abstractGridBuilder.py, line 202)]
signature: def _calcGlobalNumFaces(self, ns):

Dimensionally independent face-number calculation.

>>> from fipy.meshes.builders import *

>>> gb = _Grid1DBuilder()
>>> gb._calcGlobalNumFaces([1])
2

>>> gb2 = _Grid2DBuilder()
>>> gb2._calcGlobalNumFaces([2, 3])
17

>>> gb3 = _Grid3DBuilder()
>>> gb3._calcGlobalNumFaces([2, 3, 2])
52
