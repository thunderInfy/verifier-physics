# Docstrings from doc/tutorials/0_basics/plot_6-matrices.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.0_basics.plot_6-matrices (doc/tutorials/0_basics/plot_6-matrices.py, line 1)]
signature: module doc.tutorials.0_basics.plot_6-matrices

Matrices
========
There is a large number of Matrix types that are all derived from the
base class ``MatrixBase``. They do not have to store elements but can be
logical or wrappers. They just have to provide the functions
``A.cols()``, ``A.rows()`` (column and row numbers),
``A.mult(x)``\ :math:`=A\cdot x` and ``A.transMult(y)``\ :math:`=A^T\cdot y`.
