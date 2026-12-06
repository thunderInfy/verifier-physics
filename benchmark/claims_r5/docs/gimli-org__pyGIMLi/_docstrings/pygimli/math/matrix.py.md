# Docstrings from pygimli/math/matrix.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.math.matrix (pygimli/math/matrix.py, line 1)]
signature: module pygimli.math.matrix

Some special and useful matrices.

[docstring: pygimli.math.matrix.ScaledMatrix (pygimli/math/matrix.py, line 19)]
signature: class ScaledMatrix(MatrixBase):

Super-simple matrix with scaling factor B=A*s.

[docstring: pygimli.math.matrix.ScaledMatrix.__init__ (pygimli/math/matrix.py, line 22)]
signature: def __init__(self, A, scale=1.0, verbose=False):

Initialise scaled matrix B = A * scale.

Parameters
----------
A : MatrixBase
    Underlying matrix.
scale : float
    Scalar multiplier applied to every matrix-vector product.
verbose : bool
    Enable verbose output.

[docstring: pygimli.math.matrix.ScaledMatrix.rows (pygimli/math/matrix.py, line 38)]
signature: def rows(self):

Return number of rows (forwarded).

[docstring: pygimli.math.matrix.ScaledMatrix.cols (pygimli/math/matrix.py, line 42)]
signature: def cols(self):

Return number of cols (forwarded).

[docstring: pygimli.math.matrix.ScaledMatrix.mult (pygimli/math/matrix.py, line 46)]
signature: def mult(self, x):

Multiplication from right-hand-side (A.T*x).

[docstring: pygimli.math.matrix.ScaledMatrix.transMult (pygimli/math/matrix.py, line 50)]
signature: def transMult(self, x):

Multiplication from right-hand-side (A*x).

[docstring: pygimli.math.matrix.TransposedMatrix (pygimli/math/matrix.py, line 55)]
signature: class TransposedMatrix(MatrixBase):

Wrapper for transposed matrix (of any kind).

[docstring: pygimli.math.matrix.TransposedMatrix.__init__ (pygimli/math/matrix.py, line 58)]
signature: def __init__(self, A, verbose=False):

Initialise a transposed view of *A*.

Parameters
----------
A : MatrixBase
    Underlying matrix to transpose.
verbose : bool
    Enable verbose output.

[docstring: pygimli.math.matrix.TransposedMatrix.rows (pygimli/math/matrix.py, line 71)]
signature: def rows(self):

Return number of rows (cols of underlying matrix).

[docstring: pygimli.math.matrix.TransposedMatrix.cols (pygimli/math/matrix.py, line 75)]
signature: def cols(self):

Return number of cols (rows of underlying matrix).

[docstring: pygimli.math.matrix.TransposedMatrix.mult (pygimli/math/matrix.py, line 79)]
signature: def mult(self, x):

Multiplication from right-hand-side (A.T*x).

[docstring: pygimli.math.matrix.TransposedMatrix.transMult (pygimli/math/matrix.py, line 83)]
signature: def transMult(self, x):

Multiplication from right-hand-side (A*x).

[docstring: pygimli.math.matrix.SquaredMatrix (pygimli/math/matrix.py, line 88)]
signature: class SquaredMatrix(MatrixBase):

Wrapper for squared (least-squares) matrix A^T*A (of any kind).

[docstring: pygimli.math.matrix.SquaredMatrix.__init__ (pygimli/math/matrix.py, line 91)]
signature: def __init__(self, A, verbose=False):

Initialise the A^T*A matrix product.

Parameters
----------
A : MatrixBase
    Underlying matrix.
verbose : bool
    Enable verbose output.

[docstring: pygimli.math.matrix.SquaredMatrix.rows (pygimli/math/matrix.py, line 104)]
signature: def rows(self):

Return number of rows (cols of underlying matrix).

[docstring: pygimli.math.matrix.SquaredMatrix.cols (pygimli/math/matrix.py, line 108)]
signature: def cols(self):

Return number of cols (cols of underlying matrix).

[docstring: pygimli.math.matrix.SquaredMatrix.mult (pygimli/math/matrix.py, line 112)]
signature: def mult(self, x):

Multiplication from right-hand-side (A.T*A*x).

[docstring: pygimli.math.matrix.SquaredMatrix.transMult (pygimli/math/matrix.py, line 116)]
signature: def transMult(self, x):

Multiplication from right-hand-side ((A^T*A)^T*x).

[docstring: pygimli.math.matrix.SquaredTransposeMatrix (pygimli/math/matrix.py, line 121)]
signature: class SquaredTransposeMatrix(MatrixBase):

Wrapper for squared (least-squares) matrix A*A^T (of any kind).

[docstring: pygimli.math.matrix.SquaredTransposeMatrix.__init__ (pygimli/math/matrix.py, line 124)]
signature: def __init__(self, A, verbose=False):

Initialise the A*A^T matrix product.

Parameters
----------
A : MatrixBase
    Underlying matrix.
verbose : bool
    Enable verbose output.

[docstring: pygimli.math.matrix.SquaredTransposeMatrix.rows (pygimli/math/matrix.py, line 137)]
signature: def rows(self):

Return number of rows (rows of underlying matrix).

[docstring: pygimli.math.matrix.SquaredTransposeMatrix.cols (pygimli/math/matrix.py, line 141)]
signature: def cols(self):

Return number of cols (rows of underlying matrix).

[docstring: pygimli.math.matrix.SquaredTransposeMatrix.mult (pygimli/math/matrix.py, line 145)]
signature: def mult(self, x):

Multiplication from right-hand-side (A.T*A*x).

[docstring: pygimli.math.matrix.SquaredTransposeMatrix.transMult (pygimli/math/matrix.py, line 149)]
signature: def transMult(self, x):

Multiplication from right-hand-side ((A^T*A)^T*x).

[docstring: pygimli.math.matrix.RealNumpyMatrix (pygimli/math/matrix.py, line 154)]
signature: class RealNumpyMatrix(MatrixBase):

Matrix Wrapper for for ndarrays, providing syntax for pygimli c++ core.

Holds reference to a real matrix, providing the correct
multiplication algorithms for the pygimli inversion process.

[docstring: pygimli.math.matrix.RealNumpyMatrix.__init__ (pygimli/math/matrix.py, line 161)]
signature: def __init__(self, mat, copy=False):

Initialise the real numpy matrix wrapper.

Parameters
----------
mat : str or numpy.ndarray
    Either a file path (loaded with ``np.load``) or a 2-D array.
copy : bool
    If True, store a deep copy of *mat*.

[docstring: pygimli.math.matrix.RealNumpyMatrix.__repr__ (pygimli/math/matrix.py, line 184)]
signature: def __repr__(self):

Return string representation of the matrix.

[docstring: pygimli.math.matrix.RealNumpyMatrix.rows (pygimli/math/matrix.py, line 188)]
signature: def rows(self):

Return number of rows.

[docstring: pygimli.math.matrix.RealNumpyMatrix.cols (pygimli/math/matrix.py, line 192)]
signature: def cols(self):

Return number of columns.

[docstring: pygimli.math.matrix.RealNumpyMatrix.save (pygimli/math/matrix.py, line 196)]
signature: def save(self, name):

Save the content of this matrix.

[docstring: pygimli.math.matrix.RealNumpyMatrix.mult (pygimli/math/matrix.py, line 200)]
signature: def mult(self, vector):

Multiplication from right-hand side.

[docstring: pygimli.math.matrix.RealNumpyMatrix.transMult (pygimli/math/matrix.py, line 204)]
signature: def transMult(self, vector):

Multiplication from left-hand side.

[docstring: pygimli.math.matrix.ComplexNumpyMatrix (pygimli/math/matrix.py, line 209)]
signature: def ComplexNumpyMatrix(mat, copy=False):

Return numpy matrix with real and imaginary parts stacked vertically.

[docstring: pygimli.math.matrix.NumpyMatrix (pygimli/math/matrix.py, line 214)]
signature: def NumpyMatrix(mat, copy=False):

Return numpy-based pyGIMLi matrix (real or complex).

[docstring: pygimli.math.matrix.MultMatrix (pygimli/math/matrix.py, line 225)]
signature: class MultMatrix(MatrixBase):

Base Matrix class for all matrix types holding a matrix.

[docstring: pygimli.math.matrix.MultMatrix.__init__ (pygimli/math/matrix.py, line 228)]
signature: def __init__(self, A, verbose=False):

Initialise with an underlying matrix.

Parameters
----------
A : MatrixBase
    Underlying matrix stored internally.
verbose : bool
    Enable verbose output.

[docstring: pygimli.math.matrix.MultMatrix.A (pygimli/math/matrix.py, line 243)]
signature: def A(self):

Return the underlying matrix.

[docstring: pygimli.math.matrix.MultMatrix.A (pygimli/math/matrix.py, line 248)]
signature: def A(self, A):

Set the underlying matrix.

[docstring: pygimli.math.matrix.MultMatrix.rows (pygimli/math/matrix.py, line 252)]
signature: def rows(self):

Return number of rows (using underlying matrix).

[docstring: pygimli.math.matrix.MultMatrix.cols (pygimli/math/matrix.py, line 256)]
signature: def cols(self):

Return number of columns (using underlying matrix).

[docstring: pygimli.math.matrix.MultMatrix.save (pygimli/math/matrix.py, line 260)]
signature: def save(self, filename):

Save it to be used in inversion with dosave flag.

[docstring: pygimli.math.matrix.MultLeftMatrix (pygimli/math/matrix.py, line 265)]
signature: class MultLeftMatrix(MultMatrix):

Matrix consisting of actual RMatrix and lef-side vector.

[docstring: pygimli.math.matrix.MultLeftMatrix.__init__ (pygimli/math/matrix.py, line 268)]
signature: def __init__(self, A, left, verbose=False):

Initialize by saving matrix and vector.

[docstring: pygimli.math.matrix.MultLeftMatrix.l (pygimli/math/matrix.py, line 277)]
signature: def l(self):

Return the left-side scaling vector.

[docstring: pygimli.math.matrix.MultLeftMatrix.r (pygimli/math/matrix.py, line 282)]
signature: def r(self, l):

Set the left-side scaling vector.

[docstring: pygimli.math.matrix.MultLeftMatrix.mult (pygimli/math/matrix.py, line 286)]
signature: def mult(self, x):

Multiplication from right-hand-side (dot product A*x).

[docstring: pygimli.math.matrix.MultLeftMatrix.transMult (pygimli/math/matrix.py, line 290)]
signature: def transMult(self, x):

Multiplication from right-hand-side (dot product A.T * x).

[docstring: pygimli.math.matrix.MultRightMatrix (pygimli/math/matrix.py, line 298)]
signature: class MultRightMatrix(MultMatrix):

Some Matrix, multiplied with a right hand side vector r.

[docstring: pygimli.math.matrix.MultRightMatrix.__init__ (pygimli/math/matrix.py, line 301)]
signature: def __init__(self, A, r=None, verbose=False):

Initialise M = A * diag(r).

Parameters
----------
A : MatrixBase
    Underlying matrix.
r : pg.Vector or None
    Right-side scaling vector; defaults to ones.
verbose : bool
    Enable verbose output.

[docstring: pygimli.math.matrix.MultRightMatrix.r (pygimli/math/matrix.py, line 321)]
signature: def r(self):

Return the right-side scaling vector.

[docstring: pygimli.math.matrix.MultRightMatrix.r (pygimli/math/matrix.py, line 326)]
signature: def r(self, r):

Set the right-side scaling vector.

[docstring: pygimli.math.matrix.MultRightMatrix.mult (pygimli/math/matrix.py, line 330)]
signature: def mult(self, x):

Return M*x = A*(r*x).

[docstring: pygimli.math.matrix.MultRightMatrix.transMult (pygimli/math/matrix.py, line 343)]
signature: def transMult(self, x):

Return M.T*x=(A.T*x)*r.

[docstring: pygimli.math.matrix.MultLeftRightMatrix (pygimli/math/matrix.py, line 352)]
signature: class MultLeftRightMatrix(MultMatrix):

Matrix consisting of actual RMatrix and left-hand-side vector.

[docstring: pygimli.math.matrix.MultLeftRightMatrix.__init__ (pygimli/math/matrix.py, line 355)]
signature: def __init__(self, A, left, right, verbose=False):

Initialize matrix by matrix and vectors.

Parameters
----------
A : pg.matrix.MatrixBase derived matrix
    main matrix
left, right : pg.Vector
    left and right side vectors to weight individual rows & columns

[docstring: pygimli.math.matrix.MultLeftRightMatrix.l (pygimli/math/matrix.py, line 377)]
signature: def l(self):

Return the left-side scaling vector.

[docstring: pygimli.math.matrix.MultLeftRightMatrix.l (pygimli/math/matrix.py, line 382)]
signature: def l(self, l):

Set the left-side scaling vector.

[docstring: pygimli.math.matrix.MultLeftRightMatrix.r (pygimli/math/matrix.py, line 387)]
signature: def r(self):

Return the right-side scaling vector.

[docstring: pygimli.math.matrix.MultLeftRightMatrix.r (pygimli/math/matrix.py, line 392)]
signature: def r(self, r):

Set the right-side scaling vector.

[docstring: pygimli.math.matrix.MultLeftRightMatrix.mult (pygimli/math/matrix.py, line 396)]
signature: def mult(self, x):

Multiplication from right-hand-side (dot product A*x).

[docstring: pygimli.math.matrix.MultLeftRightMatrix.transMult (pygimli/math/matrix.py, line 400)]
signature: def transMult(self, x):

Multiplication from right-hand-side (dot product A.T*x).

[docstring: pygimli.math.matrix.Add2Matrix (pygimli/math/matrix.py, line 408)]
signature: class Add2Matrix(MatrixBase):

Matrix by addition of two matrices implicitly.

The matrix holds two matrices and distributes multiplication in 2 parts

M = A + B
M * x = A * x + B * x
M.T * y = B^T * y + A.T^*y

[docstring: pygimli.math.matrix.Add2Matrix.__init__ (pygimli/math/matrix.py, line 418)]
signature: def __init__(self, A, B):

Initialize matrix.

Parameters
----------
A, B : any Matrix derived from pg.core.MatrixBase
    submatrices to be multiplied (A/B.cols() and rows() need to match)

[docstring: pygimli.math.matrix.Add2Matrix.mult (pygimli/math/matrix.py, line 432)]
signature: def mult(self, x):

Return M*x = A*(r*x).

[docstring: pygimli.math.matrix.Add2Matrix.transMult (pygimli/math/matrix.py, line 436)]
signature: def transMult(self, x):

Return M.T*x=(A.T*x)*r.

[docstring: pygimli.math.matrix.Add2Matrix.cols (pygimli/math/matrix.py, line 440)]
signature: def cols(self):

Return number of columns.

[docstring: pygimli.math.matrix.Add2Matrix.rows (pygimli/math/matrix.py, line 444)]
signature: def rows(self):

Return number of rows.

[docstring: pygimli.math.matrix.Mult2Matrix (pygimli/math/matrix.py, line 449)]
signature: class Mult2Matrix(MatrixBase):

Matrix by multiplication of two matrices implicitly.

The matrix holds two matrices and distributes multiplication in 2 parts

    M = A * B
    M * x = A * (B*x)
    M.T * y = B^T * (A.T^*y) = (y^T * A * B)^T

[docstring: pygimli.math.matrix.Mult2Matrix.__init__ (pygimli/math/matrix.py, line 459)]
signature: def __init__(self, A, B):

Initialize matrix.

Parameters
----------
A, B : any Matrix derived from pg.core.MatrixBase
    submatrices to be multiplied (A.cols() must equal B.rows())

[docstring: pygimli.math.matrix.Mult2Matrix.mult (pygimli/math/matrix.py, line 472)]
signature: def mult(self, x):

Return M*x = A*(B*x).

[docstring: pygimli.math.matrix.Mult2Matrix.transMult (pygimli/math/matrix.py, line 476)]
signature: def transMult(self, x):

Return M.T*x=(A.T*x)*B.

[docstring: pygimli.math.matrix.Mult2Matrix.cols (pygimli/math/matrix.py, line 480)]
signature: def cols(self):

Return number of columns.

[docstring: pygimli.math.matrix.Mult2Matrix.rows (pygimli/math/matrix.py, line 484)]
signature: def rows(self):

Return number of rows.

[docstring: pygimli.math.matrix.DiagonalMatrix (pygimli/math/matrix.py, line 489)]
signature: class DiagonalMatrix(MatrixBase):

Square matrix with a vector on the main diagonal.

[docstring: pygimli.math.matrix.DiagonalMatrix.__init__ (pygimli/math/matrix.py, line 492)]
signature: def __init__(self, d):

Initialize matrix.

Parameters
----------
d : Vector
    vector holding diagonal elements

[docstring: pygimli.math.matrix.DiagonalMatrix.mult (pygimli/math/matrix.py, line 503)]
signature: def mult(self, x):

Return M*x = d*x (element-wise).

[docstring: pygimli.math.matrix.DiagonalMatrix.transMult (pygimli/math/matrix.py, line 507)]
signature: def transMult(self, x):

Return M.T*x = M*x.

[docstring: pygimli.math.matrix.DiagonalMatrix.cols (pygimli/math/matrix.py, line 511)]
signature: def cols(self):

Return number of columns (length of diagonal).

[docstring: pygimli.math.matrix.DiagonalMatrix.rows (pygimli/math/matrix.py, line 515)]
signature: def rows(self):

Return number of rows (length of diagonal).

[docstring: pygimli.math.matrix.createCm05 (pygimli/math/matrix.py, line 521)]
signature: def createCm05(A):

Globally cached helper function to create Cm05Matrix.

[docstring: pygimli.math.matrix.Cm05Matrix (pygimli/math/matrix.py, line 526)]
signature: class Cm05Matrix(MatrixBase):

Matrix implicitly representing the inverse square-root.

[docstring: pygimli.math.matrix.Cm05Matrix.__init__ (pygimli/math/matrix.py, line 529)]
signature: def __init__(self, A, trsh=0.0001, verbose=False):

Initialize by storing matrix and vector.

Parameters
----------
A : ndarray
    numpy type (full) matrix

[docstring: pygimli.math.matrix.Cm05Matrix.mul (pygimli/math/matrix.py, line 569)]
signature: def mul(self):

Scaling vector for A**(-0.5), 1/sqrt(eigenvalues).

[docstring: pygimli.math.matrix.Cm05Matrix.save (pygimli/math/matrix.py, line 575)]
signature: def save(self, fileName):

Save the content of this matrix.

Used for caching until pickling is possible for this class

[docstring: pygimli.math.matrix.Cm05Matrix.load (pygimli/math/matrix.py, line 582)]
signature: def load(self, fileName):

Load the content of this matrix.

Used for caching until pickling is possible for this class

[docstring: pygimli.math.matrix.Cm05Matrix.rows (pygimli/math/matrix.py, line 591)]
signature: def rows(self):

Return number of rows (using underlying matrix).

[docstring: pygimli.math.matrix.Cm05Matrix.cols (pygimli/math/matrix.py, line 595)]
signature: def cols(self):

Return number of columns (using underlying matrix).

[docstring: pygimli.math.matrix.Cm05Matrix.mult (pygimli/math/matrix.py, line 599)]
signature: def mult(self, x):

Multiplication from right-hand side (dot product).

[docstring: pygimli.math.matrix.Cm05Matrix.transMult (pygimli/math/matrix.py, line 603)]
signature: def transMult(self, x):

Multiplication from right-hand side (dot product).

[docstring: pygimli.math.matrix.RepeatVMatrix (pygimli/math/matrix.py, line 608)]
signature: class RepeatVMatrix(BlockMatrix):

Matrix repeating a base matrix N times vertically. Only A is stored.

M = | A |
    | A |
    | A |

[docstring: pygimli.math.matrix.RepeatVMatrix.__init__ (pygimli/math/matrix.py, line 616)]
signature: def __init__(self, A, num):

Init matrix by specify matrix and number of repetitions.

Parameters
----------
A : pg.MatrixBase (or derived)
    matrix for constraining a single frame (e.g. 1st order smoothness)
num : int
    number of repetitions

[docstring: pygimli.math.matrix.RepeatHMatrix (pygimli/math/matrix.py, line 637)]
signature: class RepeatHMatrix(BlockMatrix):

Matrix repeating a base matrix N times horizontally. Only A is stored.

M = [ A A A ]

[docstring: pygimli.math.matrix.RepeatHMatrix.__init__ (pygimli/math/matrix.py, line 643)]
signature: def __init__(self, A, num):

Init matrix by specify matrix and number of repetitions.

Parameters
----------
A : pg.MatrixBase (or derived)
    matrix for constraining a single frame (e.g. 1st order smoothness)
num : int
    number of repetitions

[docstring: pygimli.math.matrix.RepeatDMatrix (pygimli/math/matrix.py, line 664)]
signature: class RepeatDMatrix(BlockMatrix):

Matrix repeating a base matrix N times diagonally. Only A is stored.

M = | A     |
    |   A   |
    |     A |

[docstring: pygimli.math.matrix.RepeatDMatrix.__init__ (pygimli/math/matrix.py, line 672)]
signature: def __init__(self, A, num):

Init matrix by specify matrix and number of repetitions.

Parameters
----------
A : pg.MatrixBase (or derived)
    matrix for constraining a single frame (e.g. 1st order smoothness)
num : int
    number of repetitions

[docstring: pygimli.math.matrix.FrameConstraintMatrix (pygimli/math/matrix.py, line 695)]
signature: class FrameConstraintMatrix(RepeatDMatrix):

Matrix constraining meshes inside and between frames of same mesh.

M = |  A        |
    |     A     |
    |        A  |
    | -I +I     |
    |    -I +I  |

[docstring: pygimli.math.matrix.FrameConstraintMatrix.__init__ (pygimli/math/matrix.py, line 705)]
signature: def __init__(self, A, num, scale=1.0):

Init matrix by specifying number of frames.

Parameters
----------
A : pg.MatrixBase (or derived)
    matrix for constraining a single frame (e.g. 1st order smoothness)
num : int
    number of frames
scale : float | iterable of size num - 1

[docstring: pygimli.math.matrix.NDMatrix (pygimli/math/matrix.py, line 743)]
signature: class NDMatrix(pgcore.BlockMatrix):

Diagonal block (block-Jacobi) matrix .

[docstring: pygimli.math.matrix.NDMatrix.__init__ (pygimli/math/matrix.py, line 746)]
signature: def __init__(self, num, nrows, ncols):

Initialise a block-diagonal matrix of identical sub-block dimensions.

Parameters
----------
num : int
    Number of diagonal blocks.
nrows : int
    Number of rows per block.
ncols : int
    Number of columns per block.

[docstring: pygimli.math.matrix.KroneckerMatrix (pygimli/math/matrix.py, line 769)]
signature: class KroneckerMatrix(MatrixBase):

Memory-saving implementation of Kronecker matrix.

The Kronecker matrix consists of repetitions of an inner
matrix I, multiplied with elements of an outer matrix O.
    | O_11 I  O_12 I ... ]
A = | O_21 I  O_22 I
    | ...

[docstring: pygimli.math.matrix.KroneckerMatrix.__init__ (pygimli/math/matrix.py, line 779)]
signature: def __init__(self, outer, inner, verbose=False):

Initialize with outer and inner matrix.

[docstring: pygimli.math.matrix.KroneckerMatrix.rows (pygimli/math/matrix.py, line 789)]
signature: def rows(self):

Return number of rows (rows(I)*rows(O)).

[docstring: pygimli.math.matrix.KroneckerMatrix.cols (pygimli/math/matrix.py, line 793)]
signature: def cols(self):

Return number of cols (cols(I)*cols(O)).

[docstring: pygimli.math.matrix.KroneckerMatrix.mult (pygimli/math/matrix.py, line 797)]
signature: def mult(self, x):

Multiplication from right-hand-side (A.T*x).

[docstring: pygimli.math.matrix.KroneckerMatrix.transMult (pygimli/math/matrix.py, line 808)]
signature: def transMult(self, x):

Multiplication from right-hand-side (A*x).

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix (pygimli/math/matrix.py, line 819)]
signature: class GeostatisticConstraintsMatrix(MatrixBase):

Geostatistic constraints matrix.

Uses geostatistical operators described by Jordi et al. (2018),
however corrects for the remaining non-smooth (damping) part by
correcting for the spur of the inverse root matrix.

Jordi, C., Doetsch, J., Günther, T., Schmelzbach, C. & Robertsson, J.O.A.
(2018): Geostatistical regularisation operators for geophysical inverse
problems on irregular meshes. Geoph. J. Int. 213, 1374-1386,
doi:10.1093/gji/ggy055.

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.__init__ (pygimli/math/matrix.py, line 832)]
signature: def __init__(self, CM=None, mesh=None, **kwargs):

Initialize by computing the covariance matrix & its inverse root.

Parameters
----------
CM : pg.Matrix or pg.SparseMapMatrix
    covariance matrix, if not given, use mesh and I
mesh : pg.Mesh
    mesh of which the cell midpoints are used for covariance
I : float | iterable of floats
    axis correlation length (isotropic) or lengths (anisotropic)
dip : float [0]
    angle of main axis corresponding to I[0] (2D) or I[0]&I[1] (3D)
strike : float [0]
    angle of main axis corresponding to I[0] versus I[1] (3D)
withRef : bool [False]
    neglect spur (reference model effect) that is otherwise corrected

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.__repr__ (pygimli/math/matrix.py, line 869)]
signature: def __repr__(self):

Return string representation of the matrix.

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.spur (pygimli/math/matrix.py, line 875)]
signature: def spur(self):

Return spur vector correcting for reference model effect.

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.nModel (pygimli/math/matrix.py, line 885)]
signature: def nModel(self):

Return number of model parameters (size of Cm05).

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.save (pygimli/math/matrix.py, line 889)]
signature: def save(self, fileName):

Save content of this matrix.

Used for caching until pickling is possible for this class

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.load (pygimli/math/matrix.py, line 900)]
signature: def load(self, fileName):

Load the content of this matrix.

Used for caching until pickling is possible for this class

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.mult (pygimli/math/matrix.py, line 910)]
signature: def mult(self, x):

Multiplication from right-hand side (A.T*x).

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.transMult (pygimli/math/matrix.py, line 914)]
signature: def transMult(self, x):

Multiplication from left-hand side (A*x).

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.cols (pygimli/math/matrix.py, line 918)]
signature: def cols(self):

Return number of columns (number of model parameters).

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.rows (pygimli/math/matrix.py, line 922)]
signature: def rows(self):

Return number of rows (number of constraints).

[docstring: pygimli.math.matrix.GeostatisticConstraintsMatrix.clear (pygimli/math/matrix.py, line 926)]
signature: def clear(self):

Clear cached matrices.

[docstring: pygimli.math.matrix.FOPJacobian (pygimli/math/matrix.py, line 932)]
signature: class FOPJacobian(MatrixBase):

Return Jacobian operator for pyGIMLi(emg3d).

[docstring: pygimli.math.matrix.FOPJacobian.__init__ (pygimli/math/matrix.py, line 935)]
signature: def __init__(self, fop):

Initiate a new Jacobian instance.

[docstring: pygimli.math.matrix.FOPJacobian.cols (pygimli/math/matrix.py, line 940)]
signature: def cols(self):

Return number of column, i.e., the model vector size.

[docstring: pygimli.math.matrix.FOPJacobian.rows (pygimli/math/matrix.py, line 944)]
signature: def rows(self):

Return number of rows, i.e., the data vector size.

[docstring: pygimli.math.matrix.FOPJacobian.mult (pygimli/math/matrix.py, line 948)]
signature: def mult(self, x):

Multiply the Jacobian with a vector, Jx.

[docstring: pygimli.math.matrix.FOPJacobian.transMult (pygimli/math/matrix.py, line 952)]
signature: def transMult(self, y):

Multiply  Jacobian transposed with a vector, Jᵀy.

[docstring: pygimli.math.matrix.FOPJacobian.save (pygimli/math/matrix.py, line 956)]
signature: def save(self, *args):

There is no save for this pseudo-Jacobian.

[docstring: pygimli.math.matrix.hstack (pygimli/math/matrix.py, line 963)]
signature: def hstack(mats):

Syntactic sugar function to horizontally stacked matrix.

Parameters
----------
mats : iterable
    list of matrices (any pyGIMLi matrix)

Returns
-------
mat : :gimliapi:`GIMLI::Blockmatrix`
    pyGIMLi block matrix

Examples
--------
>>> import pygimli as pg
>>> A = pg.Matrix(4, 3)
>>> B = pg.Matrix(4, 2)
>>> H = pg.matrix.hstack([A, B])
>>> ax, _ = pg.show(H)
>>> print(H)
pg.matrix.BlockMatrix of size 4 x 5 consisting of 2 submatrices.

[docstring: pygimli.math.matrix.vstack (pygimli/math/matrix.py, line 998)]
signature: def vstack(mats):

Syntactic sugar function to vertically stacked matrix.

Parameters
----------
mats : iterable
    list of matrices (any pyGIMLi matrix)

Returns
-------
mat : :gimliapi:`GIMLI::Blockmatrix`
    pyGIMLi block matrix

Examples
--------
>>> import pygimli as pg
>>> A = pg.Matrix(3, 4)
>>> B = pg.Matrix(2, 4)
>>> V = pg.matrix.vstack([A, B])
>>> ax, _ = pg.show(V)
>>> print(V)
pg.matrix.BlockMatrix of size 5 x 4 consisting of 2 submatrices.

[docstring: pygimli.math.matrix.dstack (pygimli/math/matrix.py, line 1033)]
signature: def dstack(mats):

Syntactic sugar function to diagonally stacked matrix.

Parameters
----------
mats : iterable
    list of matrices (any pyGIMLi matrix)

Returns
-------
mat : :gimliapi:`GIMLI::Blockmatrix`
    pyGIMLi block matrix

Examples
--------
>>> import pygimli as pg
>>> A = pg.Matrix(2, 3)
>>> B = pg.Matrix(4, 5)
>>> D = pg.matrix.dstack([A, B])
>>> ax, _ = pg.show(D)
>>> print(D)
pg.matrix.BlockMatrix of size 6 x 8 consisting of 2 submatrices.

[docstring: pygimli.math.matrix.matrixRow (pygimli/math/matrix.py, line 1068)]
signature: def matrixRow(A, n):

Return matrix row of arbitrary matrix.

[docstring: pygimli.math.matrix.matrixColumn (pygimli/math/matrix.py, line 1076)]
signature: def matrixColumn(A, n):

Return matrix column of arbitrary matrix.

[docstring: pygimli.math.matrix.complexMatrix (pygimli/math/matrix.py, line 1084)]
signature: def complexMatrix(Re, Im, scaleR=1.0, scaleI=1.0):

Create a complex-valued matrix from two real-valued ones.

[docstring: pygimli.math.matrix.complex2RealMatrix (pygimli/math/matrix.py, line 1098)]
signature: def complex2RealMatrix(Re, Im, scale=1, symm=False):

Return real-valued matrix representing complex matrix.

C = |   R -sI |
    | +sI   R |

with s being a scaling factor (e.g. frequency)

so that C * [xR; xI] = [R*xR - I*xI; I*xR + R*xI] represents
multiplication with complex matrix (R + iI) * (xR + i xI).

Parameters
----------
Re : pg.MatrixBase
    real part of complex matrix
Im : pg.MatrixBase
    imaginary part of complex matrix
scale : float
    scaling factor for imaginary part
symm : bool [False]
    whether to force a symmetric matrix

C = |   R -sI |
    | -sI  -R |

Returns
-------
B : pg.BlockMatrix
    real-valued block matrix representing complex matrix
