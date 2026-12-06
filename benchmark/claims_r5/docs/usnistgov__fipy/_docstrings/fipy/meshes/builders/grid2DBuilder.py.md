# Docstrings from fipy/meshes/builders/grid2DBuilder.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.meshes.builders.grid2DBuilder._Grid2DBuilder.createFaces (fipy/meshes/builders/grid2DBuilder.py, line 44)]
signature: def createFaces(nx, numVerts, numVertCols):

`v1`, `v2` refer to the vertices.
Horizontal faces are first

Ugly return to avoid side-effects.

[docstring: fipy.meshes.builders.grid2DBuilder._Grid2DBuilder.createCells (fipy/meshes/builders/grid2DBuilder.py, line 84)]
signature: def createCells(nx, ny, numFaces, numHorizFaces, numVertCols):

`cells = (f1, f2, f3, f4)` going anticlockwise.
`f1` etc. refer to the faces

[docstring: fipy.meshes.builders.grid2DBuilder._Grid2DBuilder.createCells (fipy/meshes/builders/grid2DBuilder.py, line 108)]
signature: def createCells(nx, ny, numFaces, numHorizFaces, numVertCols):

`cells = (f1, f2, f3, f4)` going anticlockwise.
`f1` etc. refer to the faces
