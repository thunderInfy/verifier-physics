# Docstrings from fipy/matrices/petscMatrix.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.matrices.petscMatrix._PETScMatrix.__init__ (fipy/matrices/petscMatrix.py, line 16)]
signature: def __init__(self, matrix):

Creates a wrapper for a PETSc matrix

Allows basic python operations __add__, __sub__ etc.
Facilitate matrix populating in an easy way.

:Parameters:
  - `matrix`: The starting `PETSc.Mat`

[docstring: fipy.matrices.petscMatrix._PETScMatrix.__add__ (fipy/matrices/petscMatrix.py, line 52)]
signature: def __add__(self, other):

Add two sparse matrices

    >>> L = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=3)
    >>> L.put([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0])
    >>> print(L + _PETScIdentityMatrix(size=3))
     1.000000  10.000000   3.000000  
        ---     4.141593      ---    
     2.500000      ---     1.000000  

    >>> print(L + 0)
        ---    10.000000   3.000000  
        ---     3.141593      ---    
     2.500000      ---        ---    

    >>> print(L + 3)
    Traceback (most recent call last):
    ...
    AttributeError: 'int' object has no attribute 'matrix'

[docstring: fipy.matrices.petscMatrix._PETScMatrix.__mul__ (fipy/matrices/petscMatrix.py, line 102)]
signature: def __mul__(self, other):

Multiply a sparse matrix by another sparse matrix

    >>> L1 = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=2)
    >>> L1.put([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0])
    >>> L2 = _PETScIdentityMatrix(size=3, nonZerosPerRow=3)
    >>> L2.put([4.38], [2], [1])
    >>> L2.put([4.38,12357.2,1.1], [2,1,0], [1,0,2])

    >>> tmp = numerix.array(((1.23572000e+05, 2.31400000e+01, 3.00000000e+00),
    ...                      (3.88212887e+04, 3.14159265e+00, 0.00000000e+00),
    ...                      (2.50000000e+00, 0.00000000e+00, 2.75000000e+00)))

    >>> numerix.allclose((L1 * L2).numpyArray, tmp)
    1

or a sparse matrix by a vector

    >>> tmp = numerix.array((29., 6.28318531, 2.5))
    >>> numerix.allclose(L1 * numerix.array((1,2,3),'d'), tmp)
    1

or a vector by a sparse matrix

    >>> tmp = numerix.array((7.5, 16.28318531,  3.))
    >>> numerix.allclose(numerix.array((1,2,3),'d') * L1, tmp)
    1

(The multiplication is broken.  Numpy is calling __rmul__ for every
element instead of with the whole array.)

[docstring: fipy.matrices.petscMatrix._PETScMatrix._setRCV (fipy/matrices/petscMatrix.py, line 186)]
signature: def _setRCV(self, vector, id1, id2, addv=False):

Insert values based on triplet of rows, columns, and values::

   L[id2[k], id1[k]] = vector[k]

:meth:`~PETSc.Mat.setValuesRCV` is, helpfully, described as
`Undocumented. `https://github.com/petsc/petsc/blob/c373386401c23a900b8d8448dc0b1bd4ba1cb6ca/src/binding/petsc4py/src/petsc4py/PETSc/Mat.pyx#L2541C28-L2541C28>`_
8^P (even that was only done in
`v3.20.0 <https://github.com/petsc/petsc/commit/55a74a43bb44613d95e937906bec3b8c3581b432>`_).

The source code is not terribly helpful, but, fortunately,
Firedrake's `petsc_sparse()` shows what to do.
(https://www.firedrakeproject.org/_modules/firedrake/preconditioners/fdm.html).

I have no idea why they need to be column vectors, but it works.

Parameters
----------
vector : array_like
    non-zero values
id1 : array_like
    row indices
id2 : array_like
    column indices

[docstring: fipy.matrices.petscMatrix._PETScMatrix.put (fipy/matrices/petscMatrix.py, line 222)]
signature: def put(self, vector, id1, id2):

Put elements of `vector` at positions of the matrix corresponding to (`id1`, `id2`)

    >>> L = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=2)
    >>> L.put([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0])
    >>> print(L)
        ---    10.000000   3.000000  
        ---     3.141593      ---    
     2.500000      ---        ---    

[docstring: fipy.matrices.petscMatrix._PETScMatrix._ijv2csr (fipy/matrices/petscMatrix.py, line 236)]
signature: def _ijv2csr(self, i, j, v):

Convert arrays of matrix indices and values into CSR format

see: http://netlib.org/linalg/html_templates/node91.html#SECTION00931100000000000000

.. note::
   petsc4py only understands CSR formatted matrices (setValuesCSR and
   setValuesIJV both inexplicably call the same underlying routine).

Parameters
----------
i : array_like
    column indices
j : array_like
    row indices
v : array_like
    non-zero values

Returns
-------
ptrs : array_like
    locations in the val vector that start a row,
    terminated with len(val) + 1
cols : array_like
    column indices
data : array_like
    non-zero values

[docstring: fipy.matrices.petscMatrix._PETScMatrix.putDiagonal (fipy/matrices/petscMatrix.py, line 279)]
signature: def putDiagonal(self, vector):

Put elements of `vector` along diagonal of matrix

    >>> L = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=1)
    >>> L.putDiagonal([3.,10.,numerix.pi])
    >>> print(L)
     3.000000      ---        ---    
        ---    10.000000      ---    
        ---        ---     3.141593  
    >>> L.putDiagonal([10.,3.])
    >>> print(L)
    10.000000      ---        ---    
        ---     3.000000      ---    
        ---        ---     3.141593  

[docstring: fipy.matrices.petscMatrix._PETScMatrix.addAt (fipy/matrices/petscMatrix.py, line 316)]
signature: def addAt(self, vector, id1, id2):

Add elements of `vector` to the positions in the matrix corresponding to (`id1`,`id2`)

    >>> L = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=3)
    >>> L.put([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0])
    >>> L.addAt([1.73,2.2,8.4,3.9,1.23], [1,2,0,0,1], [2,2,0,0,2])
    >>> print(L)
    12.300000  10.000000   3.000000  
        ---     3.141593   2.960000  
     2.500000      ---     2.200000  

[docstring: fipy.matrices.petscMatrix._PETScMatrix.CSR (fipy/matrices/petscMatrix.py, line 342)]
signature: def CSR(self):

The Compact Sparse Row description of the local matrix

Returns
-------
ptrs : array_like of int
    Locations in `cols` and `data` vectors that start a row,
    terminated with len(data) + 1
cols : array_like of int
    Sequence of non-sparse column indices.
data : array_like of float
    Sequence of non-sparse values.

Examples
--------

>>> L = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=3)
>>> L.put([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0])
>>> L.addAt([1.73,2.2,8.4,3.9,1.23], [1,2,0,0,1], [2,2,0,0,2])
>>> ptrs, cols, data = L.CSR
>>> print(numerix.asarray(ptrs))
[0 3 5 7]
>>> print(numerix.asarray(cols))
[0 1 2 1 2 0 2]
>>> print(numerix.asarray(data))
[ 12.3         10.           3.           3.14159265   2.96
   2.5          2.2       ]

[docstring: fipy.matrices.petscMatrix._PETScMatrix.LIL (fipy/matrices/petscMatrix.py, line 375)]
signature: def LIL(self):

The List of Lists description of the local matrix

Returns
-------
rows : list of sequence of int
    List of non-sparse column indices on each row.
data : list of sequence of float
    List of non-sparse values on each row.

Examples
--------

>>> L = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=3)
>>> L.put([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0])
>>> L.addAt([1.73,2.2,8.4,3.9,1.23], [1,2,0,0,1], [2,2,0,0,2])
>>> rows, data = L.LIL
>>> from scipy.stats.mstats import argstoarray # doctest: +SCIPY
>>> print(argstoarray(*rows)) # doctest: +SCIPY
[[0.0 1.0 2.0]
 [1.0 2.0 --]
 [0.0 2.0 --]]
>>> print(argstoarray(*data)) # doctest: +SCIPY
[[12.3 10.0 3.0]
 [3.141592653589793 2.96 --]
 [2.5 2.2 --]]

[docstring: fipy.matrices.petscMatrix._PETScMatrix._scipy_csr (fipy/matrices/petscMatrix.py, line 410)]
signature: def _scipy_csr(self):

Return the PETSc-ordered CSR matrix
        

[docstring: fipy.matrices.petscMatrix._PETScMatrix._scipy_coo (fipy/matrices/petscMatrix.py, line 439)]
signature: def _scipy_coo(self):

Return the application-ordered COO matrix
        

[docstring: fipy.matrices.petscMatrix._PETScMatrix.matvec (fipy/matrices/petscMatrix.py, line 458)]
signature: def matvec(self, x):

This method is required for scipy solvers.
        

[docstring: fipy.matrices.petscMatrix._PETScMatrix.exportMmf (fipy/matrices/petscMatrix.py, line 463)]
signature: def exportMmf(self, filename):

Exports the matrix to a Matrix Market file of the given `filename`.
        

[docstring: fipy.matrices.petscMatrix._PETScMatrix.T (fipy/matrices/petscMatrix.py, line 471)]
signature: def T(self):

Transpose matrix

Returns
-------
~fipy.matrices.petscMatrix._PETScMatrix

Examples
--------

>>> import fipy as fp

>>> mesh = fp.Grid1D(nx=10)
>>> ids = fp.CellVariable(mesh=mesh, value=mesh._globalOverlappingCellIDs)

>>> mat = _PETScColMeshMatrix(mesh=mesh, rows=1)
>>> mat.put(vector=ids.value,
...         id1=[fp.parallelComm.procID] * mesh.numberOfCells,
...         id2=mesh._localOverlappingCellIDs,
...         overlapping=True)

>>> print(mat.T.numpyArray) # doctest: +SERIAL
[[ 0.]
 [ 1.]
 [ 2.]
 [ 3.]
 [ 4.]
 [ 5.]
 [ 6.]
 [ 7.]
 [ 8.]
 [ 9.]]
>>> print(mat.T.numpyArray) # doctest: +PARALLEL_2
[[ 0.  0.]
 [ 1.  0.]
 [ 2.  0.]
 [ 3.  3.]
 [ 4.  4.]
 [ 5.  5.]
 [ 6.  6.]
 [ 0.  7.]
 [ 0.  8.]
 [ 0.  9.]]

[docstring: fipy.matrices.petscMatrix._PETScMatrixFromShape.__init__ (fipy/matrices/petscMatrix.py, line 524)]
signature: def __init__(self, rows, cols, nonZerosPerRow=0, exactNonZeros=False, matrix=None, comm=PETSc.COMM_SELF):

Instantiates and wraps a PETSc `Mat` matrix

Parameters
----------
rows : int
    The number of local matrix rows.
cols : int
    The number of local matrix columns
nonZerosPerRow : int or array_like of int
    The approximate number of sparse entries per row.  Either a
    typical number, or an iterable of values for each row
    (default: 0).
exactNonZeros : bool
    Whether `nonZerosPerRow` is exact or approximate.
    Performance is improved preallocation is exact, but errors
    can result if additional allocations are necessary.
    (default: False).
matrix : ~petsc4py.PETSc.Mat
    Pre-assembled PETSc matrix to use for storage.
comm : ~PETSc.Comm
    The MPI communicator to use.

[docstring: fipy.matrices.petscMatrix._PETScBaseMeshMatrix.__init__ (fipy/matrices/petscMatrix.py, line 568)]
signature: def __init__(self, mesh, rows, cols, m2m, nonZerosPerRow=0, exactNonZeros=False, matrix=None):

Creates a `_PETScMatrixFromShape` associated with a `Mesh`.

Parameters
----------
mesh : ~fipy.meshes.mesh.Mesh
    The `Mesh` to assemble the matrix for.
rows : int
    The number of local matrix rows.
cols : int
    The number of local matrix columns.
m2m : ~fipy.matrices.sparseMatrix._Mesh2Matrix
    Object to convert between mesh coordinates and matrix coordinates.
nonZerosPerRow : int or array_like of int
    The approximate number of sparse entries per row.  Either a
    typical number, or an iterable of values for each row
    (default: 0).
exactNonZeros : bool
    Whether `nonZerosPerRow` is exact or approximate.
    Performance is improved preallocation is exact, but errors
    can result if additional allocations are necessary.
    (default: False).
matrix : ~petsc4py.PETSc.Mat
    Pre-assembled PETSc matrix to use for storage.

[docstring: fipy.matrices.petscMatrix._PETScBaseMeshMatrix._ao (fipy/matrices/petscMatrix.py, line 617)]
signature: def _ao(self):

Application Ordering to relate FiPy matrix rows to PETSc matrix rows

FiPy naturally blocks matrix rows, one set of Equations (or Variables) at a time.
PETSc requires that all rows pertaining to a particular MPI node be contiguous.
This PETSc `AO` (Application Ordering) object converts between them.

Only needed for FiPy to PETSc. We can efficiently slice from PETSc to
FiPy, but PETSc requires us to know the row IDs.

[docstring: fipy.matrices.petscMatrix._PETScBaseMeshMatrix._matrix2mesh (fipy/matrices/petscMatrix.py, line 647)]
signature: def _matrix2mesh(self, ids):

Convert matrix row indices to mesh cell indices
        

[docstring: fipy.matrices.petscMatrix._PETScBaseMeshMatrix._mesh2matrix (fipy/matrices/petscMatrix.py, line 652)]
signature: def _mesh2matrix(self, ids):

Convert mesh cell indices to matrix row indices
        

[docstring: fipy.matrices.petscMatrix._PETScBaseMeshMatrix._fipy2petscGhost (fipy/matrices/petscMatrix.py, line 657)]
signature: def _fipy2petscGhost(self, var):

Convert a FiPy Variable to a PETSc `GhostVec`

Moves the ghosts to the end, as necessary.
`var` may be coupled/vector and so moving the ghosts is a bit subtle.

Given a (2x4) vector variable `vij`

```
v00  v01 (v02)        processor 0
v10  v11 (v12)

    (v01) v02 v03     processor 1
    (v11) v12 v13
```

where i is the vector index and j is the global index.
Elements in () are ghosted

We end up with the `GhostVec`

```
v00 v01 v10 v11 (v02) (v12)   [4, 6]  processor 0
v02 v03 v12 v13 (v01) (v11)   [1, 3]  processor 1
```

where the [a, b] are the global ghost indices

[docstring: fipy.matrices.petscMatrix._PETScBaseMeshMatrix._petsc2fipyGhost (fipy/matrices/petscMatrix.py, line 696)]
signature: def _petsc2fipyGhost(self, vec):

Convert a PETSc `GhostVec` to a FiPy Variable (form)

Moves the ghosts from the end, as necessary.
The return Variable may be coupled/vector and so moving the ghosts
is a bit subtle.

Given an 8-element `GhostVec` `vj`

```
v0 v1 v2 v3 (v4) (v6)   [4, 6]  processor 0
v4 v5 v6 v7 (v1) (v3)   [1, 3]  processor 1
```

where j is the global index and the `[a, b]` are the global ghost
indices. Elements in () are ghosted

We end up with the (2x4) FiPy Variable

```
v0  v1 (v4)        processor 0
v2  v3 (v6)

   (v1) v4 v4      processor 1
   (v3) v6 v7
```

[docstring: fipy.matrices.petscMatrix._PETScBaseMeshMatrix._getGhostedValues (fipy/matrices/petscMatrix.py, line 739)]
signature: def _getGhostedValues(self, var):

Obtain current ghost values from across processes

Returns
-------
ndarray
    Ghosted values

[docstring: fipy.matrices.petscMatrix._PETScBaseMeshMatrix.put (fipy/matrices/petscMatrix.py, line 752)]
signature: def put(self, vector, id1, id2, overlapping=False):

Insert local overlapping values and coordinates into global

Parameters
----------
vector : array_like
    The overlapping values to insert.
id1 : array_like
    The local overlapping row indices.
id2 : array_like
    The local overlapping column indices.
overlapping : bool
    Whether to insert ghosted values or not (default False)

[docstring: fipy.matrices.petscMatrix._PETScBaseMeshMatrix.addAt (fipy/matrices/petscMatrix.py, line 769)]
signature: def addAt(self, vector, id1, id2, overlapping=False):

Accumulate local overlapping values and coordinates into global

Parameters
----------
vector : array_like
    The overlapping values to insert.
id1 : array_like
    The local overlapping row indices.
id2 : array_like
    The local overlapping column indices.
overlapping : bool
    Whether to add ghosted values or not (default False)

[docstring: fipy.matrices.petscMatrix._PETScRowMeshMatrix.__init__ (fipy/matrices/petscMatrix.py, line 787)]
signature: def __init__(self, mesh, cols, numberOfEquations=1, nonZerosPerRow=0, exactNonZeros=False, matrix=None, m2m=None):

Creates a `_PETScMatrixFromShape` with rows associated with equations.

Parameters
----------
mesh : ~fipy.meshes.mesh.Mesh
    The `Mesh` to assemble the matrix for.
cols : int
    The number of matrix columns
numberOfEquations : int
    The local rows of the matrix are determined by
    `numberOfEquations * mesh._localNonOverlappingCellIDs`.
nonZerosPerRow : int or array_like of int
    The approximate number of sparse entries per row.  Either a
    typical number, or an iterable of values for each row
    (default: 0).
exactNonZeros : bool
    Whether `nonZerosPerRow` is exact or approximate.
    Performance is improved preallocation is exact, but errors
    can result if additional allocations are necessary.
    (default: False).
matrix : ~petsc4py.PETSc.Mat
    Pre-assembled PETSc matrix to use for storage.
m2m : ~fipy.matrices.sparseMatrix._RowMesh2Matrix
    Object to convert between mesh coordinates and matrix coordinates.

[docstring: fipy.matrices.petscMatrix._PETScColMeshMatrix.__init__ (fipy/matrices/petscMatrix.py, line 827)]
signature: def __init__(self, mesh, rows, numberOfVariables=1, nonZerosPerRow=0, exactNonZeros=False, matrix=None):

Creates a `_PETScMatrixFromShape` with columns associated with solution variables.

Parameters
----------
mesh : ~fipy.meshes.mesh.Mesh
    The `Mesh` to assemble the matrix for.
rows : int
    The number of matrix rows.
numberOfVariables : int
    The local columns of the matrix are determined by
    `numberOfVariables * mesh.globalNumberOfCells`.
nonZerosPerRow : int or array_like of int
    The approximate number of sparse entries per row.  Either a
    typical number, or an iterable of values for each row
    (default: 0).
exactNonZeros : bool
    Whether `nonZerosPerRow` is exact or approximate.
    Performance is improved preallocation is exact, but errors
    can result if additional allocations are necessary.
    (default: False).
matrix : ~petsc4py.PETSc.Mat
    Pre-assembled PETSc matrix to use for storage.

[docstring: fipy.matrices.petscMatrix._PETScMeshMatrix.__init__ (fipy/matrices/petscMatrix.py, line 864)]
signature: def __init__(self, mesh, numberOfVariables=1, numberOfEquations=1, nonZerosPerRow=0, exactNonZeros=False, matrix=None):

Creates a `_PETScBaseMeshMatrix` associated with equations and variables.

Parameters
----------
mesh : ~fipy.meshes.mesh.Mesh
    The `Mesh` to assemble the matrix for.
numberOfVariables : int
    The local columns of the matrix are determined by
    `numberOfVariables * len(mesh._localNonOverlappingCellIDs)`.
numberOfEquations : int
    The local rows of the matrix are determined by
    `numberOfEquations * len(mesh._localNonOverlappingCellIDs)`.
nonZerosPerRow : int or array_like of int
    The approximate number of sparse entries per row.  Either a
    typical number, or an iterable of values for each row
    (default: 0).
exactNonZeros : bool
    Whether `nonZerosPerRow` is exact or approximate.
    Performance is improved preallocation is exact, but errors
    can result if additional allocations are necessary.
    (default: False).
matrix : ~petsc4py.PETSc.Mat
    Pre-assembled PETSc matrix to use for storage.

[docstring: fipy.matrices.petscMatrix._PETScMeshMatrix.__mul__ (fipy/matrices/petscMatrix.py, line 902)]
signature: def __mul__(self, other):

Multiply a sparse matrix by another sparse matrix

    >>> L1 = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=2)
    >>> L1.put([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0])
    >>> L2 = _PETScIdentityMatrix(size=3, nonZerosPerRow=3)
    >>> L2.put([4.38], [2], [1])
    >>> L2.put([4.38,12357.2,1.1], [2,1,0], [1,0,2])

    >>> tmp = numerix.array(((1.23572000e+05, 2.31400000e+01, 3.00000000e+00),
    ...                      (3.88212887e+04, 3.14159265e+00, 0.00000000e+00),
    ...                      (2.50000000e+00, 0.00000000e+00, 2.75000000e+00)))

    >>> numerix.allclose((L1 * L2).numpyArray, tmp)
    1

or a sparse matrix by a vector

    >>> tmp = numerix.array((29., 6.28318531, 2.5))
    >>> vec = L1 * numerix.array((1,2,3),'d')
    >>> numerix.allclose(vec, tmp)
    1
    >>> _ = vec.destroy()

or a vector by a sparse matrix

    >>> tmp = numerix.array((7.5, 16.28318531,  3.))
    >>> numerix.allclose(numerix.array((1,2,3),'d') * L1, tmp)
    1

(The multiplication is broken.  Numpy is calling __rmul__ for every
element instead of with the whole array.)

[docstring: fipy.matrices.petscMatrix._PETScMeshMatrix.flush (fipy/matrices/petscMatrix.py, line 972)]
signature: def flush(self):

Deletes the copy of the PETSc matrix held.
        

[docstring: fipy.matrices.petscMatrix._PETScMeshMatrix._test (fipy/matrices/petscMatrix.py, line 979)]
signature: def _test(self):

Tests

>>> m = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=1)
>>> m.addAt((1., 0., 2.), (0, 2, 1), (1, 2, 0))
>>> m.matrix.assemble()

# FIXME: are these names even right? is this a good test?

>>> col, row, val = m.matrix.getValuesCSR()
>>> print(numerix.allequal(col, [0, 1, 2, 3]))
True
>>> print(numerix.allequal(row, [1, 0, 2]))
True
>>> print(numerix.allclose(val, [1., 2., 0.]))
True

Storing more than preallocated is an error when `exactNonZeros` is set

>>> m = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=1, exactNonZeros=True)
>>> m.addAt([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0]) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
petsc4py.PETSc.Error: error code 63

This is also true if multiple values are accumulated into the
same matrix entry.

>>> m = _PETScMatrixFromShape(rows=3, cols=3, nonZerosPerRow=1, exactNonZeros=True)
>>> m.addAt([3.,10.,numerix.pi,2.5], [0,0,1,0], [2,1,1,1]) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
petsc4py.PETSc.Error: error code 63

Preallocation can be specified row-by-row

>>> m = _PETScMatrixFromShape(rows=3, cols=3,
...                           nonZerosPerRow=[2, 1, 1])
>>> m.addAt([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0])

Preallocating on the wrong rows is not an error

>>> m = _PETScMatrixFromShape(rows=3, cols=3,
...                           nonZerosPerRow=[1, 2, 1])
>>> m.addAt([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0])

but it is when `exactNonZeros` is specified.

>>> m = _PETScMatrixFromShape(rows=3, cols=3,
...                           nonZerosPerRow=[1, 2, 1],
...                           exactNonZeros=True)
>>> m.addAt([3.,10.,numerix.pi,2.5], [0,0,1,2], [2,1,1,0]) # doctest: +IGNORE_EXCEPTION_DETAIL
Traceback (most recent call last):
    ...
petsc4py.PETSc.Error: error code 63

[docstring: fipy.matrices.petscMatrix._PETScIdentityMatrix (fipy/matrices/petscMatrix.py, line 1037)]
signature: class _PETScIdentityMatrix(_PETScMatrixFromShape):

Represents a sparse identity matrix for PETSc
    

[docstring: fipy.matrices.petscMatrix._PETScIdentityMatrix.__init__ (fipy/matrices/petscMatrix.py, line 1040)]
signature: def __init__(self, size, nonZerosPerRow=1, comm=PETSc.COMM_SELF):

Create a sparse matrix with `1` in the diagonal

>>> print(_PETScIdentityMatrix(size=3))
 1.000000      ---        ---    
    ---     1.000000      ---    
    ---        ---     1.000000  

[docstring: fipy.matrices.petscMatrix._PETScIdentityMeshMatrix.__init__ (fipy/matrices/petscMatrix.py, line 1053)]
signature: def __init__(self, mesh, nonZerosPerRow=1):

Create a sparse matrix associated with a `Mesh` with `1` in the diagonal

>>> from fipy import Grid1D
>>> from fipy.tools import serialComm
>>> mesh = Grid1D(nx=3, communicator=serialComm)
>>> print(_PETScIdentityMeshMatrix(mesh=mesh))
 1.000000      ---        ---    
    ---     1.000000      ---    
    ---        ---     1.000000  
