# Docstrings from fipy/steppers/__init__.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.steppers (fipy/steppers/__init__.py, line 1)]
signature: module fipy.steppers

(Obsolete) utilities for iterating time steps

Use `steppyngstounes <https://pages.nist.gov/steppyngstounes/en/latest>`_
instead.

[docstring: fipy.steppers.residual (fipy/steppers/__init__.py, line 19)]
signature: def residual(var, matrix, RHSvector):

Determines the residual for the current solution matrix and variable.

.. math::

    \|\mathsf{L}\vec{x} - \vec{b}\|_\infty

where :math:`\|\vec{\xi}\|_\infty` is the :math:`L^\infty` norm of :math:`\vec{\xi}`.

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    The `CellVariable` in question, *prior* to solution.
matrix : ~fipy.matrices.sparseMatrix._SparseMatrix
    The coefficient matrix at this step/sweep
RHSvector : ndarray
    The right hand side vector

[docstring: fipy.steppers.error (fipy/steppers/__init__.py, line 46)]
signature: def error(var, matrix, RHSvector, norm=L1norm):

.. math::

   \frac{\|\mathtt{var} - \mathtt{var}^\text{old}\|_?}
   {\|\mathtt{var}^\text{old}\|_?}

where :math:`\|\vec{x}\|_?` is the normalization of :math:`\vec{x}` provided
by :func:`~fipy.steppers.norm`.

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    The `CellVariable` in question.
matrix
    *(ignored)*
RHSvector
    *(ignored)*
norm : function
    A function that will normalize its `array` argument and return
    a single number (default: :func:`~fipy.tools.numerix.L1norm`).

[docstring: fipy.steppers.L1error (fipy/steppers/__init__.py, line 74)]
signature: def L1error(var, matrix, RHSvector):

.. math::

   \frac{\|\mathtt{var} - \mathtt{var}^\text{old}\|_1}
   {\|\mathtt{var}^\text{old}\|_1}

where :math:`\|\vec{x}\|_1` is the :math:`L^1` norm of :math:`\vec{x}`.

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    The `CellVariable` in question.
matrix
    *(ignored)*
RHSvector
    *(ignored)*

[docstring: fipy.steppers.L2error (fipy/steppers/__init__.py, line 98)]
signature: def L2error(var, matrix, RHSvector):

.. math::

   \frac{\|\mathtt{var} - \mathtt{var}^\text{old}\|_2}
   {\|\mathtt{var}^\text{old}\|_2}

where :math:`\|\vec{x}\|_2` is the :math:`L^2` norm of :math:`\vec{x}`.

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    The `CellVariable` in question.
matrix
    *(ignored)*
RHSvector
    *(ignored)*

[docstring: fipy.steppers.LINFerror (fipy/steppers/__init__.py, line 122)]
signature: def LINFerror(var, matrix, RHSvector):

.. math::

   \frac{\|\mathtt{var} - \mathtt{var}^\text{old}\|_\infty}
   {\|\mathtt{var}^\text{old}\|_\infty}

where :math:`\|\vec{x}\|_\infty` is the :math:`L^\infty` norm of :math:`\vec{x}`.

Parameters
----------
var : ~fipy.variables.cellVariable.CellVariable
    The `CellVariable` in question.
matrix
    *(ignored)*
RHSvector
    *(ignored)*

[docstring: fipy.steppers.sweepMonotonic (fipy/steppers/__init__.py, line 145)]
signature: def sweepMonotonic(fn, *args, **kwargs):

Repeatedly calls :func:`fn(*args, **kwargs)` until the residual returned by
:func:`fn` is no longer decreasing.

Parameters
----------
fn : function
    The function to call
*args
**kwargs

Returns
-------
float
