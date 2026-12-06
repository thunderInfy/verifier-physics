# Docstrings from pygimli/math/bfgsmatrix.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.math.bfgsmatrix (pygimli/math/bfgsmatrix.py, line 1)]
signature: module pygimli.math.bfgsmatrix

BFGS ( Broyden–Fletcher–Goldfarb–Shanno) Matrix implementation.

[docstring: pygimli.math.bfgsmatrix.BFGSMatrix (pygimli/math/bfgsmatrix.py, line 5)]
signature: class BFGSMatrix(pgcore.MatrixBase):

BFGS Matrix according to Nocedal&Wright, chap. 3.

[docstring: pygimli.math.bfgsmatrix.BFGSMatrix.__init__ (pygimli/math/bfgsmatrix.py, line 8)]
signature: def __init__(self, Hk, s, y):

Construct Hk+1 from Hk and s/y vectors.

[docstring: pygimli.math.bfgsmatrix.BFGSMatrix.rows (pygimli/math/bfgsmatrix.py, line 15)]
signature: def rows(self):

Return number of rows.

[docstring: pygimli.math.bfgsmatrix.BFGSMatrix.cols (pygimli/math/bfgsmatrix.py, line 19)]
signature: def cols(self):

Return number of columns.

[docstring: pygimli.math.bfgsmatrix.BFGSMatrix.mult (pygimli/math/bfgsmatrix.py, line 23)]
signature: def mult(self, x):

Multiply using s/y vectors and Hk matrix.

[docstring: pygimli.math.bfgsmatrix.BFGSMatrix.transMult (pygimli/math/bfgsmatrix.py, line 30)]
signature: def transMult(self, y):

Multiply using s/y vectors and Hk matrix.
