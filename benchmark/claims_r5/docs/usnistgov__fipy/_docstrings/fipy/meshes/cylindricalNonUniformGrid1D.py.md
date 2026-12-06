# Docstrings from fipy/meshes/cylindricalNonUniformGrid1D.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.meshes.cylindricalNonUniformGrid1D (fipy/meshes/cylindricalNonUniformGrid1D.py, line 1)]
signature: module fipy.meshes.cylindricalNonUniformGrid1D

1D Mesh

[docstring: fipy.meshes.cylindricalNonUniformGrid1D.CylindricalNonUniformGrid1D (fipy/meshes/cylindricalNonUniformGrid1D.py, line 14)]
signature: class CylindricalNonUniformGrid1D(NonUniformGrid1D):

Creates a 1D cylindrical grid mesh.

    >>> mesh = CylindricalNonUniformGrid1D(nx = 3)
    >>> print(mesh.cellCenters)
    [[ 0.5  1.5  2.5]]

    >>> mesh = CylindricalNonUniformGrid1D(dx = (1, 2, 3))
    >>> print(mesh.cellCenters)
    [[ 0.5  2.   4.5]]

    >>> print(numerix.allclose(mesh.cellVolumes, (0.5, 4., 13.5))) # doctest: +PROCESSOR_0
    True

    >>> mesh = CylindricalNonUniformGrid1D(nx = 2, dx = (1, 2, 3))
    Traceback (most recent call last):
    ...
    IndexError: nx != len(dx)

    >>> mesh = CylindricalNonUniformGrid1D(nx=2, dx=(1., 2.)) + ((1.,),)
    >>> print(mesh.cellCenters)
    [[ 1.5  3. ]]
    >>> print(numerix.allclose(mesh.cellVolumes, (1.5, 6))) # doctest: +PROCESSOR_0
    True

[docstring: fipy.meshes.cylindricalNonUniformGrid1D.CylindricalNonUniformGrid1D._test (fipy/meshes/cylindricalNonUniformGrid1D.py, line 76)]
signature: def _test(self):

These tests are not useful as documentation, but are here to ensure
everything works as expected.

This test is for https://github.com/usnistgov/fipy/issues/372. Cell
volumes were being returned as `binOps` rather than arrays.

    >>> from fipy import CellVariable
    >>> m = CylindricalNonUniformGrid1D(dx=(1., 2., 3., 4.), nx=4)
    >>> print(isinstance(m.cellVolumes, numerix.ndarray))
    True
    >>> print(isinstance(m._faceAreas, numerix.ndarray))
    True

If the above types aren't correct, the divergence operator's value can be a `binOp`

    >>> print(isinstance(CellVariable(mesh=m).arithmeticFaceValue.divergence.value, numerix.ndarray))
    True
