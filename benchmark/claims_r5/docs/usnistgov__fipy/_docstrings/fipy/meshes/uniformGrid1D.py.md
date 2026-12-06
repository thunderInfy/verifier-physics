# Docstrings from fipy/meshes/uniformGrid1D.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.meshes.uniformGrid1D (fipy/meshes/uniformGrid1D.py, line 1)]
signature: module fipy.meshes.uniformGrid1D

1D Mesh

[docstring: fipy.meshes.uniformGrid1D.UniformGrid1D (fipy/meshes/uniformGrid1D.py, line 20)]
signature: class UniformGrid1D(UniformGrid):

Creates a 1D grid mesh.

    >>> mesh = UniformGrid1D(nx = 3)
    >>> print(mesh.cellCenters)
    [[ 0.5  1.5  2.5]]

[docstring: fipy.meshes.uniformGrid1D.UniformGrid1D._faceToCellDistanceRatio (fipy/meshes/uniformGrid1D.py, line 216)]
signature: def _faceToCellDistanceRatio(self):

how far face is from first to second cell

distance from center of face to center of first cell divided by distance
between cell centers

[docstring: fipy.meshes.uniformGrid1D.UniformGrid1D._getNearestCellID (fipy/meshes/uniformGrid1D.py, line 292)]
signature: def _getNearestCellID(self, points):

Test cases

   >>> from fipy import *
   >>> m = Grid1D(nx=3)
   >>> print(m._getNearestCellID(([0., .9, 3.],)))
   [0 0 2]
   >>> print(m._getNearestCellID(([1.1],)))
   [1]
   >>> m0 = Grid1D(nx=2, dx=1.)
   >>> m1 = Grid1D(nx=4, dx=.5)
   >>> print(m0._getNearestCellID(m1.cellCenters.globalValue))
   [0 0 1 1]

[docstring: fipy.meshes.uniformGrid1D.UniformGrid1D._test (fipy/meshes/uniformGrid1D.py, line 323)]
signature: def _test(self):

These tests are not useful as documentation, but are here to ensure
everything works as expected. The following was broken, now fixed.

    >>> from fipy import *
    >>> mesh = Grid1D(nx=3., dx=1.)
    >>> var = CellVariable(mesh=mesh)
    >>> DiffusionTerm().solve(var, solver=DummySolver())

Size of global value should not depend on number of processors (#400)

    >>> mesh = Grid1D(nx=10)
    >>> print(mesh.cellCenters.globalValue.shape)
    (1, 10)
    >>> print(mesh.faceCenters.globalValue.shape)
    (1, 11)
