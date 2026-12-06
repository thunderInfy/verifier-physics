# Docstrings from fipy/meshes/builders/grid3DBuilder.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.meshes.builders.grid3DBuilder._Grid3DBuilder.createFaces (fipy/meshes/builders/grid3DBuilder.py, line 53)]
signature: def createFaces(nx, ny, nz):

XY faces are first, then XZ faces, then YZ faces

[docstring: fipy.meshes.builders.grid3DBuilder._Grid3DBuilder.createCells (fipy/meshes/builders/grid3DBuilder.py, line 92)]
signature: def createCells(nx, ny, nz, numXYFaces, numXZFaces, numYZFaces):

cells = (front face, back face, left face, right face, bottom face, top face)
front and back faces are YZ faces
left and right faces are XZ faces
top and bottom faces are XY faces
