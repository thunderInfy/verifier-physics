# Docstrings from fipy/meshes/mesh2D.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.meshes.mesh2D (fipy/meshes/mesh2D.py, line 1)]
signature: module fipy.meshes.mesh2D

Generic mesh class using numerix to do the calculations

Meshes contain cells, faces, and vertices.

This is built for a non-mixed element mesh.

[docstring: fipy.meshes.mesh2D.Mesh2D.extrude (fipy/meshes/mesh2D.py, line 130)]
signature: def extrude(self, extrudeFunc=lambda x: x + numerix.array((0, 0, 1))[:, numerix.newaxis], layers=1):

This function returns a new 3D mesh. The 2D mesh is extruded
using the `extrudeFunc` and the number of layers.

>>> from fipy.meshes.nonUniformGrid2D import NonUniformGrid2D
>>> print(NonUniformGrid2D(nx=2, ny=2).extrude(layers=2).cellCenters)
[[ 0.5  1.5  0.5  1.5  0.5  1.5  0.5  1.5]
 [ 0.5  0.5  1.5  1.5  0.5  0.5  1.5  1.5]
 [ 0.5  0.5  0.5  0.5  1.5  1.5  1.5  1.5]]

>>> from fipy.meshes.tri2D import Tri2D
>>> print(Tri2D().extrude(layers=2).cellCenters.allclose([[ 0.83333333, 0.5,        0.16666667, 0.5,       0.83333333, 0.5,
...                                                      0.16666667, 0.5       ],
...                                                       [ 0.5,        0.83333333, 0.5,        0.16666667, 0.5,        0.83333333,
...                                                      0.5,        0.16666667],
...                                                      [ 0.5,        0.5,        0.5,        0.5,        1.5,        1.5,        1.5,
...                                                      1.5       ]]))
True

Parameters
----------
extrudeFunc : function
    Takes the vertex coordinates and returns the displaced values
layers : int
    Number of layers in the extruded mesh (number of times
    `extrudeFunc` will be called)

[docstring: fipy.meshes.mesh2D.Mesh2D._test (fipy/meshes/mesh2D.py, line 238)]
signature: def _test(self):

These tests are not useful as documentation, but are here to ensure
everything works as expected.

    >>> dx = 0.5
    >>> dy = 2.
    >>> nx = 3
    >>> ny = 2

    >>> vertices = numerix.array(((0., 1., 2., 3.,
    ...                            0., 1., 2., 3.,
    ...                            0., 1., 2., 3., 4.),
    ...                           (0., 0., 0., 0.,
    ...                            1., 1., 1., 1.,
    ...                            2., 2., 2., 2., 1.)))
    >>> vertices *= numerix.array(((dx,), (dy,)))
    >>> faces = numerix.array(((1, 2, 3, 4, 5, 6, 8,  9, 10,
    ...                         0, 5, 6, 7, 4, 9, 10, 11, 12,  7, 11),
    ...                        (0, 1, 2, 5, 6, 7, 9, 10, 11,
    ...                         4, 1, 2, 3, 8, 5,  6,  7,  3, 12, 12)))
    >>> cells = MA.masked_values((( 0,  1,  2,  3,  4,  5, 17, 18),
    ...                           (10, 11, 12, 14, 15, 16, 18, 19),
    ...                           ( 3,  4,  5,  6,  7,  8, 12, 16),
    ...                           ( 9, 10, 11, 13, 14, 15, -1, -1)), -1)

    >>> mesh = Mesh2D(vertexCoords = vertices, faceVertexIDs = faces, cellFaceIDs = cells)

    >>> externalFaces = numerix.array((0, 1, 2, 6, 7, 8, 9, 13, 17, 19))
    >>> print(numerix.allequal(externalFaces,
    ...                        numerix.nonzero(mesh.exteriorFaces)))
    1

    >>> internalFaces = numerix.array((3, 4, 5, 10, 11, 12, 14, 15, 16, 18))
    >>> print(numerix.allequal(internalFaces,
    ...                        numerix.nonzero(mesh.interiorFaces)))
    1

    >>> faceCellIds = MA.masked_values((( 0,  1,  2, 0,  1, 2,  3,  4,  5,
    ...                                   0,  0,  1, 2,  3, 3,  4,  5,  6, 6,  7),
    ...                                 (-1, -1, -1, 3,  4, 5, -1, -1, -1,
    ...                                  -1,  1,  2, 6, -1, 4,  5,  7, -1, 7, -1)), -1)
    >>> numerix.allequal(faceCellIds, mesh.faceCellIDs)
    1

    >>> faceAreas = numerix.array((dx, dx, dx, dx, dx, dx, dx, dx, dx,
    ...                            dy, dy, dy, dy, dy, dy, dy, dy,
    ...                            numerix.sqrt(dx**2 + dy**2), dx, numerix.sqrt(dx**2 + dy**2)))
    >>> numerix.allclose(faceAreas, mesh._faceAreas, atol = 1e-10, rtol = 1e-10)
    1

    >>> faceCoords = numerix.take(vertices, faces, axis=1)
    >>> faceCenters = (faceCoords[..., 0,:] + faceCoords[..., 1,:]) / 2.
    >>> print(numerix.allclose(faceCenters, mesh.faceCenters, atol = 1e-10, rtol = 1e-10))
    True

    >>> faceNormals = numerix.array(((0., 0., 0., 0., 0., 0., 0., 0., 0.,
    ...                               -1., 1., 1., 1., -1., 1., 1., 1.,
    ...                               dy / numerix.sqrt(dx**2 + dy**2),
    ...                               0.,
    ...                               dy / numerix.sqrt(dx**2 + dy**2)),
    ...                              (-1., -1., -1., 1., 1., 1., 1., 1., 1.,
    ...                               0., 0., 0., 0., 0., 0., .0, 0.,
    ...                               -dx / numerix.sqrt(dx**2 + dy**2),
    ...                               1.,
    ...                               dx / numerix.sqrt(dx**2 + dy**2))))
    >>> numerix.allclose(faceNormals, mesh.faceNormals, atol = 1e-10, rtol = 1e-10)
    1

    >>> cellToFaceOrientations = MA.masked_values(((1,  1,  1, -1, -1, -1,  1, -1),
    ...                                            (1,  1,  1,  1,  1,  1,  1,  1),
    ...                                            (1,  1,  1,  1,  1,  1, -1, -1),
    ...                                            (1, -1, -1,  1, -1, -1,  0,  0)), 0)
    >>> numerix.allequal(cellToFaceOrientations, mesh._cellToFaceOrientations)
    1

    >>> cellVolumes = numerix.array((dx*dy, dx*dy, dx*dy, dx*dy, dx*dy, dx*dy, dx*dy / 2., dx*dy / 2.))
    >>> numerix.allclose(cellVolumes, mesh.cellVolumes, atol = 1e-10, rtol = 1e-10)
    1

    >>> cellCenters = numerix.array(((dx/2., 3.*dx/2., 5.*dx/2., dx/2., 3.*dx/2., 5.*dx/2., 3.*dx+dx/3., 3.*dx+dx/3.),
    ...                              (dy/2., dy/2., dy/2., 3.*dy/2., 3.*dy/2., 3.*dy/2., 2.*dy/3., 4.*dy/3.)))
    >>> print(numerix.allclose(cellCenters, mesh.cellCenters, atol = 1e-10, rtol = 1e-10))
    True

    >>> faceToCellDistances = MA.masked_values(((dy / 2., dy / 2., dy / 2.,
    ...                                          dy / 2., dy / 2., dy / 2.,
    ...                                          dy / 2., dy / 2., dy / 2.,
    ...                                          dx / 2., dx / 2., dx / 2., dx / 2.,
    ...                                          dx / 2., dx / 2., dx / 2., dx / 2.,
    ...                                          numerix.sqrt((dx / 6.)**2 + (dy / 6.)**2),
    ...                                          numerix.sqrt((dx / 6.)**2 + (dy / 3.)**2),
    ...                                          numerix.sqrt((dx / 6.)**2 + (dy / 6.)**2)),
    ...                                         (-1, -1, -1,
    ...                                          dy / 2., dy / 2., dy / 2.,
    ...                                          -1, -1, -1,
    ...                                          -1, dx / 2., dx / 2., numerix.sqrt((dx / 3.)**2 + (dy / 6.)**2),
    ...                                          -1, dx / 2., dx / 2., numerix.sqrt((dx / 3.)**2 + (dy / 6.)**2),
    ...                                          -1,
    ...                                          numerix.sqrt((dx / 6.)**2 + (dy / 3.)**2),
    ...                                          -1)), -1)
    >>> numerix.allclose(faceToCellDistances, mesh._faceToCellDistances, atol = 1e-10, rtol = 1e-10)
    1

    >>> cellDistances = numerix.array((dy / 2., dy / 2., dy / 2.,
    ...                                dy, dy, dy,
    ...                                dy / 2., dy / 2., dy / 2.,
    ...                                dx / 2., dx, dx,
    ...                                numerix.sqrt((dx / 3. + dx / 2.)**2 + (dy / 6.)**2),
    ...                                dx / 2., dx, dx,
    ...                                numerix.sqrt((dx / 3. + dx / 2.)**2 + (dy / 6.)**2),
    ...                                numerix.sqrt((dx / 6.)**2 + (dy / 6.)**2),
    ...                                2. * dy / 3.,
    ...                                numerix.sqrt((dx / 6.)**2 + (dy / 6.)**2)))
    >>> numerix.allclose(cellDistances, mesh._cellDistances, atol = 1e-10, rtol = 1e-10)
    1

    >>> faceToCellDistanceRatios = faceToCellDistances[0] / cellDistances
    >>> numerix.allclose(faceToCellDistanceRatios, mesh._faceToCellDistanceRatio, atol = 1e-10, rtol = 1e-10)
    1

    >>> areaProjections = faceNormals * faceAreas
    >>> numerix.allclose(areaProjections, mesh._areaProjections, atol = 1e-10, rtol = 1e-10)
    1

    >>> tangents1 = numerix.array(((1., 1., 1., -1., -1., -1., -1., -1., -1.,
    ...                             0., 0., 0., 0., 0., 0., 0., 0.,
    ...                             dx / numerix.sqrt(dx**2 +dy**2),
    ...                             -1.,
    ...                             -dx / numerix.sqrt(dx**2 +dy**2)),
    ...                            (0., 0., 0., 0., 0., 0., 0., 0., 0.,
    ...                             -1., 1., 1., 1., -1., 1., 1., 1.,
    ...                             dy / numerix.sqrt(dx**2 +dy**2),
    ...                             0.,
    ...                             dy / numerix.sqrt(dx**2 +dy**2))))
    >>> numerix.allclose(tangents1, mesh._faceTangents1, atol = 1e-10, rtol = 1e-10)
    1

    >>> tangents2 = numerix.array(((0., 0., 0., 0., -0., -0., -0., -0., -0.,
    ...                             -0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0.),
    ...                            (0., 0., 0., 0., 0., 0., 0., 0., 0.,
    ...                             -0., 0., 0., 0., -0., 0., 0., 0., 0., 0., 0.)))
    >>> numerix.allclose(tangents2, mesh._faceTangents2, atol = 1e-10, rtol = 1e-10)
    1

    >>> cellToCellIDs = MA.masked_values(((-1, -1, -1,  0,  1,  2, -1,  6),
    ...                                   ( 1,  2,  6,  4,  5,  7,  7, -1),
    ...                                   ( 3,  4,  5, -1, -1, -1,  2,  5),
    ...                                   (-1,  0,  1, -1,  3,  4, -1, -1)), -1)
    >>> numerix.allequal(cellToCellIDs, mesh._cellToCellIDs)
    1

    >>> d1 = numerix.sqrt((5. * dx / 6.)**2 + (dy / 6.)**2)
    >>> d2 = numerix.sqrt((dx / 6.)**2 + (dy / 6.)**2)
    >>> cellToCellDistances = MA.masked_values(((dy / 2., dy / 2., dy / 2., dy, dy, dy, d2, 2. * dy / 3.),
    ...                                         (dx, dx, d1, dx, dx, d1, 2. * dy / 3., d2),
    ...                                         (dy, dy, dy, dy / 2., dy / 2., dy / 2., d1, d1),
    ...                                         (dx / 2., dx, dx, dx / 2., dx, dx, -1, -1)), -1)
    >>> numerix.allclose(cellToCellDistances, mesh._cellToCellDistances, atol = 1e-10, rtol = 1e-10)
    1

    >>> interiorCellIDs = numerix.array(())
    >>> numerix.allequal(interiorCellIDs, mesh._interiorCellIDs)
    1

    >>> exteriorCellIDs = numerix.array((0, 1, 2, 3, 4, 5, 6, 7))
    >>> numerix.allequal(exteriorCellIDs, mesh._exteriorCellIDs)
    1

    >>> nx = dy / numerix.sqrt(dx**2 + dy**2)
    >>> ny = dx / numerix.sqrt(dx**2 + dy**2)
    >>> cellNormals = MA.masked_values(((( 0,  0,  0,  0,  0,  0,    nx,     0),
    ...                                  ( 1,  1,  1,  1,  1,  1,     0,    nx),
    ...                                  ( 0,  0,  0,  0,  0,  0,    -1,    -1),
    ...                                  (-1, -1, -1, -1, -1, -1, -1000, -1000)),
    ...                                 ((-1, -1, -1, -1, -1, -1,   -ny,    -1),
    ...                                  ( 0,  0,  0,  0,  0,  0,     1,    ny),
    ...                                  ( 1,  1,  1,  1,  1,  1,     0,     0),
    ...                                  ( 0,  0,  0,  0,  0,  0, -1000, -1000))), -1000)
    >>> numerix.allclose(cellNormals, mesh._cellNormals, atol = 1e-10, rtol = 1e-10)
    1

    >>> area = numerix.sqrt(dx**2 + dy**2)
    >>> cellAreaProjections = MA.masked_values((((  0,  0,  0,  0,  0,  0,  nx * area,         0),
    ...                                          ( dy, dy, dy, dy, dy, dy,          0, nx * area),
    ...                                          (  0,  0,  0,  0,  0,  0,        -dy,       -dy),
    ...                                          (-dy, -dy, -dy, -dy, -dy, -dy,      -1000,     -1000)),
    ...                                         ((-dx, -dx, -dx, -dx, -dx, -dx, -ny * area,       -dx),
    ...                                          (  0,  0,  0,  0,  0,  0,         dx, ny * area),
    ...                                          ( dx, dx, dx, dx, dx, dx,          0,         0),
    ...                                          (  0,  0,  0,  0,  0,  0,      -1000,     -1000))), -1000)
    >>> numerix.allclose(cellAreaProjections, mesh._cellAreaProjections, atol = 1e-10, rtol = 1e-10)
    1

    >>> cellVertexIDs = MA.masked_array(((5, 6, 7, 9, 10, 11,    12,    12),
    ...                                  (4, 5, 6, 8,  9, 10,     7,    11),
    ...                                  (1, 2, 3, 5,  6,  7,     3,     7),
    ...                                  (0, 1, 2, 4,  5,  6, -1000, -1000)), -1000)

    >>> numerix.allclose(mesh._cellVertexIDs, cellVertexIDs)
    1


    >>> from fipy.tools import dump
    >>> (f, filename) = dump.write(mesh, extension = '.gz')
    >>> unpickledMesh = dump.read(filename, f)

    >>> print(numerix.allequal(mesh.cellCenters, unpickledMesh.cellCenters))
    True
