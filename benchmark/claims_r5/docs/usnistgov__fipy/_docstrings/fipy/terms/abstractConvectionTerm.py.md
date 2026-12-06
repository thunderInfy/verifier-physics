# Docstrings from fipy/terms/abstractConvectionTerm.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.terms.abstractConvectionTerm._AbstractConvectionTerm (fipy/terms/abstractConvectionTerm.py, line 14)]
signature: class _AbstractConvectionTerm(FaceTerm):

.. attention:: This class is abstract. Always create one of its subclasses.

[docstring: fipy.terms.abstractConvectionTerm._AbstractConvectionTerm.__init__ (fipy/terms/abstractConvectionTerm.py, line 18)]
signature: def __init__(self, coeff=1.0, var=None):

Create a `_AbstractConvectionTerm` object.

    >>> from fipy import *
    >>> m = Grid1D(nx = 2)
    >>> cv = CellVariable(mesh = m)
    >>> fv = FaceVariable(mesh = m)
    >>> vcv = CellVariable(mesh=m, rank=1)
    >>> vfv = FaceVariable(mesh=m, rank=1)
    >>> __ConvectionTerm(coeff = cv) # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    VectorCoeffError: The coefficient must be a vector value.
    >>> __ConvectionTerm(coeff = fv) # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    VectorCoeffError: The coefficient must be a vector value.
    >>> __ConvectionTerm(coeff = vcv)
    __ConvectionTerm(coeff=_ArithmeticCellToFaceVariable(value=array([[ 0.,  0.,  0.]]), mesh=UniformGrid1D(dx=1.0, nx=2)))
    >>> __ConvectionTerm(coeff = vfv)
    __ConvectionTerm(coeff=FaceVariable(value=array([[ 0.,  0.,  0.]]), mesh=UniformGrid1D(dx=1.0, nx=2)))
    >>> __ConvectionTerm(coeff = (1,))
    __ConvectionTerm(coeff=(1,))
    >>> ExplicitUpwindConvectionTerm(coeff = (0,)).solve(var=cv, solver=DummySolver()) # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    TransientTermError: The equation requires a TransientTerm with explicit convection.
    >>> (TransientTerm(0.) - ExplicitUpwindConvectionTerm(coeff = (0,))).solve(var=cv, solver=DummySolver(), dt=1.)

    >>> (TransientTerm() - ExplicitUpwindConvectionTerm(coeff = 1)).solve(var=cv, solver=DummySolver(), dt=1.) # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    VectorCoeffError: The coefficient must be a vector value.
    >>> m2 = Grid2D(nx=2, ny=1)
    >>> cv2 = CellVariable(mesh=m2)
    >>> vcv2 = CellVariable(mesh=m2, rank=1)
    >>> vfv2 = FaceVariable(mesh=m2, rank=1)
    >>> __ConvectionTerm(coeff=vcv2)
    __ConvectionTerm(coeff=_ArithmeticCellToFaceVariable(value=array([[ 0.,  0.,  0.,  0.,  0.,  0.,  0.],
           [ 0.,  0.,  0.,  0.,  0.,  0.,  0.]]), mesh=UniformGrid2D(dx=1.0, nx=2, dy=1.0, ny=1)))
    >>> __ConvectionTerm(coeff=vfv2)
    __ConvectionTerm(coeff=FaceVariable(value=array([[ 0.,  0.,  0.,  0.,  0.,  0.,  0.],
           [ 0.,  0.,  0.,  0.,  0.,  0.,  0.]]), mesh=UniformGrid2D(dx=1.0, nx=2, dy=1.0, ny=1)))
    >>> (TransientTerm() - ExplicitUpwindConvectionTerm(coeff = ((0,), (0,)))).solve(var=cv2, solver=DummySolver(), dt=1.)
    >>> (TransientTerm() - ExplicitUpwindConvectionTerm(coeff = (0, 0))).solve(var=cv2, solver=DummySolver(), dt=1.)


Parameters
----------
coeff : :class:`~fipy.variables.meshVariable.MeshVariable`
    The :class:`~fipy.terms.term.Term`'s coefficient value.

[docstring: fipy.terms.abstractConvectionTerm._AbstractConvectionTerm._getWeight (fipy/terms/abstractConvectionTerm.py, line 99)]
signature: def _getWeight(self, var, transientGeomCoeff=None, diffusionGeomCoeff=None):

Testing that the sign of the equation is taken into account
when evaluation upwind direction.

>>> from fipy import Grid1D, CellVariable
>>> from fipy import (TransientTerm, ConvectionTerm,
...                   ImplicitSourceTerm, DiffusionTerm)

>>> m = Grid1D(nx=3, dx=0.5)
>>> v = CellVariable(mesh=m)
>>> v.constrain(1, m.facesLeft)
>>> v.constrain(0, m.facesRight)

>>> (-TransientTerm(coeff=1 / m.x) ==
...  ConvectionTerm(coeff=[[1]])
...  + ImplicitSourceTerm(coeff=m.x)).solve(v, dt=1.)

>>> v0 = v.copy()
>>> v[:] = 0
>>> (TransientTerm(coeff=1 / m.x) ==
...  - ConvectionTerm(coeff=[[1]])
...  - ImplicitSourceTerm(coeff=m.x)).solve(v, dt=1.)

>>> print(numerix.allclose(v, v0))
True

Test for issue #1223
Ensure that proportional scaling of diffusion and convection
coefficients results in the same stencil.

>>> mesh = Grid1D(nx=20, dx=1.0)
>>> energy = CellVariable(name="energy", mesh=mesh, value=1.0)
>>> energy.setValue(3.0, where=mesh.x >= 10.0)
>>> scale = CellVariable(name="common scale", mesh=mesh, value=1.0)
>>> diffusion_coefficient = scale.faceValue
>>> convection_coefficient = (scale * energy).faceGrad

>>> v = CellVariable(name="solution", mesh=mesh, value=0.0)
>>> v.constrain(0.0, where=mesh.facesLeft)
>>> v.constrain(1.0, where=mesh.facesRight)

>>> eq = (DiffusionTerm(coeff=diffusion_coefficient, var=v)
...       - ConvectionTerm(coeff=convection_coefficient, var=v)
...       == 0.0)

>>> eq.solve()

>>> solution_at_scale_1 = v.value.copy()

Scale diffusion and convection by same amount and re-solve

>>> scale.value = 2.0
>>> v.value = 0.0
>>> eq.solve()

>>> solution_at_scale_2 = v.value.copy()

>>> error = float(max(abs(solution_at_scale_1 - solution_at_scale_2)))
>>> print(error)
0.0

[docstring: fipy.terms.abstractConvectionTerm._AbstractConvectionTerm._buildMatrix (fipy/terms/abstractConvectionTerm.py, line 195)]
signature: def _buildMatrix(self, var, SparseMatrix, boundaryConditions=(), dt=None, transientGeomCoeff=None, diffusionGeomCoeff=None):

A change in diffusion must refresh the boundary-constraint weights.

>>> import fipy as fp

>>> mesh = fp.Grid1D(nx=20, dx=1.0)
>>> diffusion = fp.FaceVariable(mesh=mesh, value=1.)
>>> convection = fp.FaceVariable(mesh=mesh, rank=1, value=(1.,))
>>> reused = fp.CellVariable(mesh=mesh, value=0.)
>>> reused.constrain(0., mesh.facesLeft)
>>> reused.constrain(1., mesh.facesRight)
>>> eq = (fp.DiffusionTerm(diffusion, var=reused)
...       - fp.ConvectionTerm(convection,
...                           var=reused) == 0.)
>>> eq.solve()

>>> diffusion.setValue(2.)
>>> reused.setValue(0.)
>>> eq.solve()

>>> rebuilt = fp.CellVariable(mesh=mesh, value=0.)
>>> rebuilt.constrain(0., mesh.facesLeft)
>>> rebuilt.constrain(1., mesh.facesRight)
>>> rebuilt_eq = (fp.DiffusionTerm(diffusion, var=rebuilt)
...               - fp.ConvectionTerm(convection,
...                                   var=rebuilt) == 0.)
>>> rebuilt_eq.solve()

>>> print(numerix.allclose(reused, rebuilt))
True

[docstring: fipy.terms.abstractConvectionTerm._AbstractConvectionTerm._test (fipy/terms/abstractConvectionTerm.py, line 268)]
signature: def _test(self):

Test cases for convection with constraints.

The following tests both a Dirichlet and a Neumann type
boundary condition with convection using constraints. It
checks that the Neumann boundary condition converges without
multiple iterations of the solve step. The Dirichlet boundary
condition is second order accurate. The Neumann is only first
order accurate. These tests were prompted by
https://github.com/usnistgov/fipy/pull/714.

>>> import fipy as fp
>>> import numpy as np

Test Dirichlet boundary condition with a fixed value on the
left and a fixed value on the right. Check that the order of
accuracy is 2.


>>> nx0 = 64
>>> mesh = fp.Grid1D(nx=nx0, dx=1. / nx0)
>>> var = fp.CellVariable(mesh)
>>> var.constrain(1.0, mesh.facesLeft)
>>> var.constrain(0.0, mesh.facesRight)
>>> eqn = fp.CentralDifferenceConvectionTerm((1.0,)) - fp.DiffusionTerm()
>>> _ = eqn.sweep(var, solver=fp.LinearLUSolver())
>>> expected =  (np.exp(mesh.x) - np.exp(1.)) / (1 - np.exp(1.))
>>> error0 = float(np.sqrt(((var.value - expected)**2 * mesh.dx).sum()))

>>> nx1 = 128
>>> mesh = fp.Grid1D(nx=nx1, dx=1. / nx1)
>>> var = fp.CellVariable(mesh)
>>> var.constrain(1.0, mesh.facesLeft)
>>> var.constrain(0.0, mesh.facesRight)
>>> eqn = fp.CentralDifferenceConvectionTerm((1.0,)) - fp.DiffusionTerm()
>>> _ = eqn.sweep(var, solver=fp.LinearLUSolver())
>>> expected =  (np.exp(mesh.x) - np.exp(1.)) / (1 - np.exp(1.))
>>> error1 = float(np.sqrt(((var.value - expected)**2 * mesh.dx).sum()))

>>> assert np.allclose(np.log(error1 / error0 ) / np.log(nx0 / nx1), 2.0, atol=0.02)

Test Neumann boundary condition with a fixed value on the left
and a gradient on the right. Check that the order of accuracy
is 1.

>>> dphi = 1.0

>>> nx0 = 64
>>> mesh = fp.Grid1D(nx=nx0, dx=1. / nx0)
>>> var = fp.CellVariable(mesh)
>>> var.constrain(1.0, mesh.facesLeft)
>>> _  = var.faceGrad.constrain([dphi], mesh.facesRight),
>>> eqn = fp.CentralDifferenceConvectionTerm((1.0,)) - fp.DiffusionTerm()
>>> _ = eqn.sweep(var, solver=fp.LinearLUSolver())
>>> expected = 1 + dphi * (np.exp(mesh.x) - 1) / np.exp(1.)
>>> error0 = float(np.sqrt(((var.value - expected)**2 * mesh.dx).sum()))

>>> nx1 = 128
>>> mesh = fp.Grid1D(nx=nx1, dx=1. / nx1)
>>> var = fp.CellVariable(mesh)
>>> var.constrain(1.0, mesh.facesLeft)
>>> _ = var.faceGrad.constrain([dphi], mesh.facesRight),
>>> eqn = fp.CentralDifferenceConvectionTerm((1.0,)) - fp.DiffusionTerm()
>>> _ = eqn.sweep(var, solver=fp.LinearLUSolver())
>>> expected = 1 + dphi * (np.exp(mesh.x) - 1) / np.exp(1.)
>>> error1 = float(np.sqrt(((var.value - expected)**2 * mesh.dx).sum()))

>>> assert np.allclose(np.log(error1 / error0 ) / np.log(nx0 / nx1), 1.0, atol=0.002)

[docstring: fipy.terms.abstractConvectionTerm.__ConvectionTerm (fipy/terms/abstractConvectionTerm.py, line 338)]
signature: class __ConvectionTerm(_AbstractConvectionTerm):

Dummy subclass for tests
