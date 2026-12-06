# Docstrings from pygimli/core/matrix.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.core.matrix (pygimli/core/matrix.py, line 1)]
signature: module pygimli.core.matrix

Some matrix specialization.

[docstring: pygimli.core.matrix.__ElementMatrix_str (pygimli/core/matrix.py, line 72)]
signature: def __ElementMatrix_str(self):

Show entries of an ElementMatrix.

[docstring: pygimli.core.matrix.__BlockMatrix_addMatrix_happy_GC__ (pygimli/core/matrix.py, line 133)]
signature: def __BlockMatrix_addMatrix_happy_GC__(self, M, row=None, col=None, scale=1.0, transpose=False):

Add an existing matrix to this block matrix and return a unique index.

As long row and col are None, the Matrix will not be used until a matrix
entry is has been added.

Monkeypatched version to increase the reference counter of M to keep the
garbage collector happy.

TODO
----
    * Add numpy matrices or convertible
    * Transpose is only for 1d arrays. Needed for matrices?

Parameters
----------
M: pg.matrix.Matrix | pg.Vector | 1d iterable
    Matrix to add to the block.
row: long
    Starting row index.
col: long
    Starting column index.
scale: float[1.0]
    Scale all matrix entries.
transpose: bool [False]
    Transpose the matrix.

[docstring: pygimli.core.matrix.__SparseMatrixEqual__ (pygimli/core/matrix.py, line 207)]
signature: def __SparseMatrixEqual__(self, T):

Compare two SparseMatrices

[docstring: pygimli.core.matrix.__SparseMatrixCopy__ (pygimli/core/matrix.py, line 239)]
signature: def __SparseMatrixCopy__(self):

Create a copy.

[docstring: pygimli.core.matrix.__SparseMapMatrixCopy__ (pygimli/core/matrix.py, line 247)]
signature: def __SparseMapMatrixCopy__(self):

Create a copy.
