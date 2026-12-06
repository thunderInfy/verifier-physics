# Docstrings from fipy/terms/transientTerm.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.terms.transientTerm.TransientTerm (fipy/terms/transientTerm.py, line 9)]
signature: class TransientTerm(CellTerm):

The `TransientTerm` represents

.. math::

   \int_V \frac{\partial (\rho \phi)}{\partial t} dV \simeq
   \frac{(\rho_{P} \phi_{P} - \rho_{P}^\text{old} \phi_P^\text{old}) V_P}{\Delta t}

where :math:`\rho` is the `coeff` value.

The following test case verifies that variable coefficients and
old coefficient values work correctly. We will solve the
following equation

.. math::

   \frac{ \partial \phi^2 } { \partial t } = k.

The analytic solution is given by

.. math::

   \phi = \sqrt{ \phi_0^2 + k t },

where :math:`\phi_0` is the initial value.

>>> phi0 = 1.
>>> k = 1.
>>> dt = 1.
>>> relaxationFactor = 1.5
>>> steps = 2
>>> sweeps = 8

>>> from fipy.meshes import Grid1D
>>> mesh = Grid1D(nx = 1)
>>> from fipy.variables.cellVariable import CellVariable
>>> var = CellVariable(mesh = mesh, value = phi0, hasOld = 1)
>>> from fipy.terms.transientTerm import TransientTerm
>>> from fipy.terms.implicitSourceTerm import ImplicitSourceTerm

Relaxation, given by `relaxationFactor`, is required for a
converged solution.

>>> eq = TransientTerm(var) == ImplicitSourceTerm(-relaxationFactor) \
...                            + var * relaxationFactor + k

A number of sweeps at each time step are required to let the
relaxation take effect.

>>> for step in range(steps):
...     var.updateOld()
...     for sweep in range(sweeps):
...         eq.solve(var, dt=dt)

Compare the final result with the analytical solution.

>>> from fipy.tools import numerix
>>> print(var.allclose(numerix.sqrt(k * dt * steps + phi0**2), rtol=2e-5))
True

[docstring: fipy.terms.transientTerm.TransientTerm._getTransientGeomCoeff (fipy/terms/transientTerm.py, line 86)]
signature: def _getTransientGeomCoeff(self, var):

Test to ensure that `_getTransientGeomCoeff` is not returning None when a
`TransientTerm` is defined.

>>> from fipy import *
>>> m = Grid1D(nx=1)
>>> var = CellVariable(mesh=m)
>>> eq = TransientTerm(1) == ImplicitSourceTerm(1)
>>> print(CellVariable(mesh=m, value=eq._getTransientGeomCoeff(var)))
[ 1.]
>>> eq.cacheMatrix()
>>> eq.solve(var, dt=1.)
>>> print(eq.matrix.numpyArray)
[[ 1.]]

>>> eq = TransientTerm(-1) == ImplicitSourceTerm(1)
>>> print(CellVariable(mesh=m, value=eq._getTransientGeomCoeff(var)))
[-1.]
>>> eq.cacheMatrix()
>>> eq.solve(var, dt=1.)
>>> print(eq.matrix.numpyArray)
[[-2.]]

[docstring: fipy.terms.transientTerm.TransientTerm._test (fipy/terms/transientTerm.py, line 127)]
signature: def _test(self):

>>> from fipy import *
>>> m = Grid1D(nx=6)
>>> v = CellVariable(mesh=m, rank=1, elementshape=(2,))
>>> eq = TransientTerm()
>>> eq.cacheMatrix()
>>> eq.cacheRHSvector()
>>> eq.solve(v, dt=1.)
>>> print(numerix.allequal(eq.matrix.numpyArray.shape, (12, 12)))
True
>>> print(len(CellVariable(mesh=m, rank=1, elementshape=(2,), value=numerix.reshape(eq.RHSvector, (2, -1))).globalValue.ravel()))
12

>>> v[0] = 1.
>>> v[1] = 0.5
>>> coeff = CellVariable(mesh=m, elementshape=(2, 2))
>>> coeff[0, 0] = 1.
>>> coeff[0, 1] = 2.
>>> coeff[1, 0] = 3.
>>> coeff[1, 1] = 4.
>>> eq = TransientTerm(coeff)
>>> eq.cacheMatrix()
>>> eq.cacheRHSvector()
>>> eq.solve(v, dt=1.)
>>> print(eq.matrix.numpyArray)
[[ 1.  0.  0.  0.  0.  0.  2.  0.  0.  0.  0.  0.]
 [ 0.  1.  0.  0.  0.  0.  0.  2.  0.  0.  0.  0.]
 [ 0.  0.  1.  0.  0.  0.  0.  0.  2.  0.  0.  0.]
 [ 0.  0.  0.  1.  0.  0.  0.  0.  0.  2.  0.  0.]
 [ 0.  0.  0.  0.  1.  0.  0.  0.  0.  0.  2.  0.]
 [ 0.  0.  0.  0.  0.  1.  0.  0.  0.  0.  0.  2.]
 [ 3.  0.  0.  0.  0.  0.  4.  0.  0.  0.  0.  0.]
 [ 0.  3.  0.  0.  0.  0.  0.  4.  0.  0.  0.  0.]
 [ 0.  0.  3.  0.  0.  0.  0.  0.  4.  0.  0.  0.]
 [ 0.  0.  0.  3.  0.  0.  0.  0.  0.  4.  0.  0.]
 [ 0.  0.  0.  0.  3.  0.  0.  0.  0.  0.  4.  0.]
 [ 0.  0.  0.  0.  0.  3.  0.  0.  0.  0.  0.  4.]]
>>> print(CellVariable(mesh=m, rank=1, elementshape=(2,), value=numerix.reshape(eq.RHSvector, (2, -1))).globalValue.ravel())
[ 2.  2.  2.  2.  2.  2.  5.  5.  5.  5.  5.  5.]
>>> v[0] = 1.
>>> v[1] = 0.5
>>> eq = TransientTerm(((1., 2.), (3., 4.)))
>>> eq.cacheMatrix()
>>> eq.cacheRHSvector()
>>> eq.solve(v, dt=1.)
>>> print(eq.matrix.numpyArray)
[[ 1.  0.  0.  0.  0.  0.  2.  0.  0.  0.  0.  0.]
 [ 0.  1.  0.  0.  0.  0.  0.  2.  0.  0.  0.  0.]
 [ 0.  0.  1.  0.  0.  0.  0.  0.  2.  0.  0.  0.]
 [ 0.  0.  0.  1.  0.  0.  0.  0.  0.  2.  0.  0.]
 [ 0.  0.  0.  0.  1.  0.  0.  0.  0.  0.  2.  0.]
 [ 0.  0.  0.  0.  0.  1.  0.  0.  0.  0.  0.  2.]
 [ 3.  0.  0.  0.  0.  0.  4.  0.  0.  0.  0.  0.]
 [ 0.  3.  0.  0.  0.  0.  0.  4.  0.  0.  0.  0.]
 [ 0.  0.  3.  0.  0.  0.  0.  0.  4.  0.  0.  0.]
 [ 0.  0.  0.  3.  0.  0.  0.  0.  0.  4.  0.  0.]
 [ 0.  0.  0.  0.  3.  0.  0.  0.  0.  0.  4.  0.]
 [ 0.  0.  0.  0.  0.  3.  0.  0.  0.  0.  0.  4.]]
>>> print(CellVariable(mesh=m, rank=1, elementshape=(2,), value=numerix.reshape(eq.RHSvector, (2, -1))).globalValue.ravel())
[ 2.  2.  2.  2.  2.  2.  5.  5.  5.  5.  5.  5.]
