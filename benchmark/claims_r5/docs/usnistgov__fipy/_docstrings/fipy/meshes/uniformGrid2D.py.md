# Docstrings from fipy/meshes/uniformGrid2D.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.meshes.uniformGrid2D (fipy/meshes/uniformGrid2D.py, line 1)]
signature: module fipy.meshes.uniformGrid2D

2D rectangular Mesh with constant spacing in x and constant spacing in y

[docstring: fipy.meshes.uniformGrid2D.UniformGrid2D (fipy/meshes/uniformGrid2D.py, line 21)]
signature: class UniformGrid2D(UniformGrid):

Creates a 2D grid mesh with horizontal faces numbered
first and then vertical faces.

[docstring: fipy.meshes.uniformGrid2D.UniformGrid2D._exteriorFaces (fipy/meshes/uniformGrid2D.py, line 74)]
signature: def _exteriorFaces(self):

Return only the faces that have one neighboring cell.

[docstring: fipy.meshes.uniformGrid2D.UniformGrid2D._interiorFaces (fipy/meshes/uniformGrid2D.py, line 89)]
signature: def _interiorFaces(self):

Return only the faces that have two neighboring cells.

[docstring: fipy.meshes.uniformGrid2D.UniformGrid2D._faceToCellDistanceRatio (fipy/meshes/uniformGrid2D.py, line 317)]
signature: def _faceToCellDistanceRatio(self):

how far face is from first to second cell

distance from center of face to center of first cell divided by distance
between cell centers

[docstring: fipy.meshes.uniformGrid2D.UniformGrid2D._setFaceToCellDistances (fipy/meshes/uniformGrid2D.py, line 344)]
signature: def _setFaceToCellDistances(self, v):

Exists only to allow `_connectFaces`.

[docstring: fipy.meshes.uniformGrid2D.UniformGrid2D._calcOrderedCellVertexIDs (fipy/meshes/uniformGrid2D.py, line 565)]
signature: def _calcOrderedCellVertexIDs(self):

Correct ordering for VTK_PIXEL

[docstring: fipy.meshes.uniformGrid2D.UniformGrid2D._getNearestCellID (fipy/meshes/uniformGrid2D.py, line 578)]
signature: def _getNearestCellID(self, points):

Test cases

   >>> from fipy import *
   >>> m = Grid2D(nx=3, ny=2)
   >>> eps = numerix.array([[1e-5, 1e-5]])
   >>> print(m._getNearestCellID(((0., .9, 3.), (0., 2., 2.))))
   [0 3 5]
   >>> print(m._getNearestCellID(([1.1], [1.5])))
   [4]
   >>> m0 = Grid2D(nx=2, ny=2, dx=1., dy=1.)
   >>> m1 = Grid2D(nx=4, ny=4, dx=.5, dy=.5)
   >>> print(m0._getNearestCellID(m1.cellCenters.globalValue))
   [0 0 1 1 0 0 1 1 2 2 3 3 2 2 3 3]

[docstring: fipy.meshes.uniformGrid2D.UniformGrid2D._test (fipy/meshes/uniformGrid2D.py, line 615)]
signature: def _test(self):

These tests are not useful as documentation, but are here to ensure
everything works as expected.

    >>> dx = 0.5
    >>> dy = 2.
    >>> nx = 3
    >>> ny = 2

    >>> mesh = UniformGrid2D(nx = nx, ny = ny, dx = dx, dy = dy)

    >>> vertices = numerix.array(((0., 1., 2., 3., 0., 1., 2., 3., 0., 1., 2., 3.),
    ...                           (0., 0., 0., 0., 1., 1., 1., 1., 2., 2., 2., 2.)))
    >>> vertices *= numerix.array(((dx,), (dy,)))
    >>> print(numerix.allequal(vertices,
    ...                        mesh.vertexCoords)) # doctest: +PROCESSOR_0
    True

    >>> faces = numerix.array([[0, 1, 2, 4, 5, 6, 8, 9, 10, 0, 1, 2, 3,
    ...                         4, 5, 6, 7],
    ...                        [1, 2, 3, 5, 6, 7, 9, 10, 11, 4, 5, 6, 7,
    ...                         8, 9, 10, 11]])
    >>> print(numerix.allequal(faces,
    ...                        mesh.faceVertexIDs)) # doctest: +PROCESSOR_0
    True

    >>> cells = numerix.array(((0, 1, 2, 3, 4, 5),
    ...                        (10, 11, 12, 14, 15, 16),
    ...                        (3, 4, 5, 6, 7, 8),
    ...                        (9, 10, 11, 13, 14, 15)))
    >>> print(numerix.allequal(cells,
    ...                        mesh.cellFaceIDs)) # doctest: +PROCESSOR_0
    True

    >>> externalFaces = numerix.array((0, 1, 2, 6, 7, 8, 9, 12, 13, 16))
    >>> print(numerix.allequal(externalFaces,
    ...                        numerix.nonzero(mesh.exteriorFaces))) # doctest: +PROCESSOR_0
    True

    >>> internalFaces = numerix.array((3, 4, 5, 10, 11, 14, 15))
    >>> print(numerix.allequal(internalFaces,
    ...                        numerix.nonzero(mesh.interiorFaces))) # doctest: +PROCESSOR_0
    True

    >>> from fipy.tools.numerix import MA
    >>> faceCellIds = MA.masked_values(((0, 1, 2, 0, 1, 2, 3, 4, 5, 0, 0, 1, 2, 3, 3, 4, 5),
    ...                                 (-1, -1, -1, 3, 4, 5, -1, -1, -1, -1, 1, 2, -1, -1, 4, 5, -1)), -1)
    >>> print(numerix.allequal(faceCellIds, mesh.faceCellIDs)) # doctest: +PROCESSOR_0
    True

    >>> faceAreas = numerix.array((dx, dx, dx, dx, dx, dx, dx, dx, dx,
    ...                            dy, dy, dy, dy, dy, dy, dy, dy))
    >>> print(numerix.allclose(faceAreas, mesh._faceAreas, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> faceCoords = numerix.take(vertices, faces, axis=1)
    >>> faceCenters = (faceCoords[..., 0,:] + faceCoords[..., 1,:]) / 2.
    >>> print(numerix.allclose(faceCenters, mesh.faceCenters, atol = 1e-10, rtol = 1e-10))
    True

    >>> faceNormals = numerix.array(((0., 0., 0., 0., 0., 0., 0., 0., 0., -1., 1., 1., 1., -1., 1., 1., 1.),
    ...                              (-1., -1., -1., 1., 1., 1., 1., 1., 1., 0., 0., 0., 0., 0., 0., 0., 0.)))
    >>> print(numerix.allclose(faceNormals, mesh.faceNormals, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> cellToFaceOrientations = numerix.array(((1,  1,  1, -1, -1, -1),
    ...                                         (1,  1,  1,  1,  1,  1),
    ...                                         (1,  1,  1,  1,  1,  1),
    ...                                         (1, -1, -1,  1, -1, -1)))
    >>> print(numerix.allequal(cellToFaceOrientations, mesh._cellToFaceOrientations)) # doctest: +PROCESSOR_0
    True

    >>> cellVolumes = numerix.array((dx*dy, dx*dy, dx*dy, dx*dy, dx*dy, dx*dy))
    >>> print(numerix.allclose(cellVolumes, mesh.cellVolumes, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> cellCenters = numerix.array(((dx/2., 3.*dx/2., 5.*dx/2., dx/2., 3.*dx/2., 5.*dx/2.),
    ...                              (dy/2., dy/2., dy/2., 3.*dy/2., 3.*dy/2., 3.*dy/2.)))
    >>> print(numerix.allclose(cellCenters, mesh.cellCenters, atol = 1e-10, rtol = 1e-10))
    True

    >>> faceToCellDistances = MA.masked_values(((dy / 2., dy / 2., dy / 2., dy / 2., dy / 2., dy / 2., dy / 2., dy / 2., dy / 2., dx / 2., dx / 2., dx / 2., dx / 2., dx / 2., dx / 2., dx / 2., dx / 2.),
    ...                                         (-1, -1, -1, dy / 2., dy / 2., dy / 2., -1, -1, -1, -1, dx / 2., dx / 2., -1, -1, dx / 2., dx / 2., -1)), -1)
    >>> print(numerix.allclose(faceToCellDistances, mesh._faceToCellDistances, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> cellDistances = numerix.array((dy / 2., dy / 2., dy / 2.,
    ...                                dy, dy, dy,
    ...                                dy / 2., dy / 2., dy / 2.,
    ...                                dx / 2., dx, dx,
    ...                                dx / 2.,
    ...                                dx / 2., dx, dx,
    ...                                dx / 2.))
    >>> print(numerix.allclose(cellDistances, mesh._cellDistances, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> faceToCellDistanceRatios = faceToCellDistances[0] / cellDistances
    >>> print(numerix.allclose(faceToCellDistanceRatios, mesh._faceToCellDistanceRatio, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> areaProjections = faceNormals * faceAreas
    >>> print(numerix.allclose(areaProjections, mesh._areaProjections, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> tangents1 = numerix.array(((1., 1., 1., -1., -1., -1., -1., -1., -1., 0., 0., 0., 0., 0., 0., 0., 0.),
    ...                            (0., 0., 0., 0., 0., 0., 0., 0., 0., -1., 1., 1., 1., -1., 1., 1., 1.)))
    >>> print(numerix.allclose(tangents1, mesh._faceTangents1, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> tangents2 = numerix.zeros((2, 17), 'd')
    >>> print(numerix.allclose(tangents2, mesh._faceTangents2, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> cellToCellIDs = MA.masked_values(((-1, -1, -1, 0, 1, 2),
    ...                                   (1, 2, -1, 4, 5, -1),
    ...                                   (3, 4, 5, -1, -1, -1),
    ...                                   (-1, 0, 1, -1, 3, 4)), -1)
    >>> print(numerix.allequal(cellToCellIDs, mesh._cellToCellIDs)) # doctest: +PROCESSOR_0
    True

    >>> cellToCellDistances = MA.masked_values(((dy / 2., dy / 2., dy / 2.,      dy,      dy,      dy),
    ...                                         (     dx,      dx, dx / 2.,      dx,      dx, dx / 2.),
    ...                                         (     dy,      dy,      dy, dy / 2., dy / 2., dy / 2.),
    ...                                         (dx / 2.,      dx,      dx, dx / 2.,      dx,      dx)), -1)
    >>> print(numerix.allclose(cellToCellDistances, mesh._cellToCellDistances, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> cellNormals = numerix.array(((( 0,  0,  0,  0,  0,  0),
    ...                               ( 1,  1,  1,  1,  1,  1),
    ...                               ( 0,  0,  0,  0,  0,  0),
    ...                               (-1, -1, -1, -1, -1, -1)),
    ...                              ((-1, -1, -1, -1, -1, -1),
    ...                               ( 0,  0,  0,  0,  0,  0),
    ...                               ( 1,  1,  1,  1,  1,  1),
    ...                               ( 0,  0,  0,  0,  0,  0))))
    >>> print(numerix.allclose(cellNormals, mesh._cellNormals, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> cellAreaProjections = numerix.array((((  0,  0,  0,  0,  0,  0),
    ...                                       ( dy, dy, dy, dy, dy, dy),
    ...                                       (  0,  0,  0,  0,  0,  0),
    ...                                       (-dy, -dy, -dy, -dy, -dy, -dy)),
    ...                                      ((-dx, -dx, -dx, -dx, -dx, -dx),
    ...                                       (  0,  0,  0,  0,  0,  0),
    ...                                       ( dx, dx, dx, dx, dx, dx),
    ...                                       (  0,  0,  0,  0,  0,  0))))
    >>> print(numerix.allclose(cellAreaProjections, mesh._cellAreaProjections, atol = 1e-10, rtol = 1e-10)) # doctest: +PROCESSOR_0
    True

    >>> cellVertexIDs = MA.masked_array(((5, 6, 7, 9, 10, 11),
    ...                                  (4, 5, 6, 8, 9, 10),
    ...                                  (1, 2, 3, 5, 6, 7),
    ...                                  (0, 1, 2, 4, 5, 6)), -1000)

    >>> print(numerix.allclose(mesh._cellVertexIDs, cellVertexIDs)) # doctest: +PROCESSOR_0
    True

    >>> from fipy.tools import dump
    >>> (f, filename) = dump.write(mesh, extension = '.gz')
    >>> unpickledMesh = dump.read(filename, f)

    >>> print(numerix.allequal(mesh.cellCenters, unpickledMesh.cellCenters))
    True

    >>> faceVertexIDs = [[ 0, 1, 2, 4, 5, 6, 8, 9, 10, 0, 1, 2, 3, 4, 5, 6, 7],
    ...                  [ 1, 2, 3, 5, 6, 7, 9, 10, 11, 4, 5, 6, 7, 8, 9, 10, 11]]
    >>> print(numerix.allequal(mesh.faceVertexIDs, faceVertexIDs)) # doctest: +PROCESSOR_0
    True

    >>> mesh = UniformGrid2D(nx=3)
    >>> print(numerix.allequal(mesh._adjacentCellIDs[0],
    ...                        [0, 1, 2, 0, 1, 2, 0, 0, 1, 2])) # doctest: +PROCESSOR_0
    True
    >>> print(numerix.allequal(mesh._adjacentCellIDs[1],
    ...                        [0, 1, 2, 0, 1, 2, 0, 1, 2, 2])) # doctest: +PROCESSOR_0
    True

    >>> faceCellIDs = [[0, 1, 2, 0, 1, 2, 0, 0, 1, 2],
    ...                [-1, -1, -1, -1, -1, -1, -1, 1, 2, -1]]
    >>> print(numerix.allequal(mesh.faceCellIDs.filled(-1),
    ...                        faceCellIDs)) # doctest: +PROCESSOR_0
    True

    >>> mesh = UniformGrid2D(ny=3)
    >>> print(numerix.allequal(mesh._adjacentCellIDs[0],
    ...                        [0, 0, 1, 2, 0, 0, 1, 1, 2, 2])) # doctest: +PROCESSOR_0
    True
    >>> print(numerix.allequal(mesh._adjacentCellIDs[1],
    ...                        [0, 1, 2, 2, 0, 0, 1, 1, 2, 2])) # doctest: +PROCESSOR_0
    True
    >>> faceCellIDs = [[0, 0, 1, 2, 0, 0, 1, 1, 2, 2],
    ...                [-1, 1, 2, -1, -1, -1, -1, -1, -1, -1]]
    >>> print(numerix.allequal(mesh.faceCellIDs.filled(-1),
    ...                        faceCellIDs)) # doctest: +PROCESSOR_0
    True

Following test added to change `nx`, `ny` argument to integer when its a float to prevent
warnings from the solver.

    >>> from fipy import *
    >>> mesh = UniformGrid2D(nx=3, ny=3, dx=1., dy=1.)
    >>> var = CellVariable(mesh=mesh)
    >>> DiffusionTerm().solve(var)

Ensure that ghost faces are excluded from accumulating operations
(#856).  Four exterior surfaces of :math:`10    imes 10` square mesh
should each have a total area of 10, regardless of partitioning.

    >>> square = UniformGrid2D(nx=10, dx=1., ny=10, dy=1.)

    >>> area = (square._faceAreas * square.facesBottom).sum()
    >>> print(numerix.allclose(area, 10))
    True

    >>> area = (square._faceAreas * square.facesTop).sum()
    >>> print(numerix.allclose(area, 10))
    True

    >>> area = (square._faceAreas * square.facesLeft).sum()
    >>> print(numerix.allclose(area, 10))
    True

    >>> area = (square._faceAreas * square.facesRight).sum()
    >>> print(numerix.allclose(area, 10))
    True

Ensure no double-counting of faces on boundary between partitions.

    >>> area = (square._faceAreas * (square.faceCenters[1] == 5.)).sum()
    >>> print(numerix.allclose(area, 10)) # doctest: +PARALLEL_2
    True

Size of global value should not depend on number of processors (#400)

    >>> print(square.cellCenters.globalValue.shape)
    (2, 100)
    >>> print(square.faceCenters.globalValue.shape)
    (2, 220)

Integer `dx` and `dy` must give the same cell distances, and the same
solution, as their float equivalents (#672).  The grid builder
converts `dx` to a float but keeps an integer `dy`, so with `dy=1`
the half-cell distances at the top and bottom boundaries were
truncated to zero.

    >>> intMesh = UniformGrid2D(nx=3, ny=2, dx=1, dy=1)
    >>> floatMesh = UniformGrid2D(nx=3, ny=2, dx=1., dy=1.)
    >>> print(numerix.allclose(intMesh._cellDistances,
    ...                        floatMesh._cellDistances))
    True
    >>> intVar = CellVariable(mesh=intMesh, value=0.)
    >>> floatVar = CellVariable(mesh=floatMesh, value=0.)
    >>> for v in (intVar, floatVar):
    ...     v.constrain(1., where=v.mesh.facesLeft)
    ...     (TransientTerm() == DiffusionTerm()).solve(var=v, dt=1.)
    >>> print(numerix.allclose(intVar.globalValue, floatVar.globalValue))
    True
