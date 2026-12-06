# Docstrings from pygimli/frameworks/resolution.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.frameworks.resolution (pygimli/frameworks/resolution.py, line 1)]
signature: module pygimli.frameworks.resolution

Methods to calculate the model resolution.

[docstring: pygimli.frameworks.resolution.scaledJacobianMatrix (pygimli/frameworks/resolution.py, line 12)]
signature: def scaledJacobianMatrix(inv):

Return error-weighted transformation-scaled Jacobian.

Parameters
----------
inv : pg.Inversion (pygimli.framework.Inversion)

Returns
-------
DJ : numpy full matrix

[docstring: pygimli.frameworks.resolution.resolutionMatrix (pygimli/frameworks/resolution.py, line 34)]
signature: def resolutionMatrix(inv, returnRD=False):

Formal model (and data) resolution matrix (MCM) from inversion.

.. math::

    \mathbf{R_M} = (\mathbf{J}^T\mathbf{D}^T\mathbf{D}\mathbf{J} + \alpha
    \mathbf{C}^T\mathbf{C})^{-1}
    \mathbf{J}^T\mathbf{D}^T\mathbf{D}\mathbf{J}

    \mathbf{R_D} = \mathbf{D}\mathbf{J}
    (\mathbf{J}^T\mathbf{D}^T\mathbf{D}\mathbf{J} + \alpha
    \mathbf{C}^T\mathbf{C})^{-1}
    \mathbf{J}^T\mathbf{D}^T

Parameters
----------
inv : pg.Inversion
    pygimli inversion instance after inversion
returnRD : bool [false]
    also return data resolution (information) matrix

Returns
-------
RM : numpy.array
    model resolution matrix
RD : numpy.array
    data resolution matrix

[docstring: pygimli.frameworks.resolution.modelResolutionMatrix (pygimli/frameworks/resolution.py, line 75)]
signature: def modelResolutionMatrix(inv):

Formal model resolution matrix (MCM) from inversion.

.. math::

    \mathbf{R_m} = (\mathbf{J}^T\mathbf{D}^T\mathbf{D}\mathbf{J} + \alpha
    \mathbf{C}^T\mathbf{C})^{-1}
    \mathbf{J}^T\mathbf{D}^T\mathbf{D}\mathbf{J}

Parameters
----------
inv : pg.Inversion
    pygimli inversion instance after inversion

Returns
-------
RM : numpy.array
    model resolution matrix

[docstring: pygimli.frameworks.resolution.modelResolutionKernel (pygimli/frameworks/resolution.py, line 96)]
signature: def modelResolutionKernel(inv, nr=0, maxiter=50):

Compute single resolution kernel by solving an inverse problem.

Parameters
----------
inv : pg.Inversion
    inversion instance
nr : int
    parameter/cell number
maxiter : int
    maximum iterations for LSQR solver

Returns
-------
reskernel : np.array
    resolution

[docstring: pygimli.frameworks.resolution.modelResolutionRadius (pygimli/frameworks/resolution.py, line 129)]
signature: def modelResolutionRadius(inv, nr=None, RM=None):

Compute resolution radius from model resolution matrix diagonal.

According to Friedel (2003), it is defined as the radius of a circle (2D) or
sphere (3D) having a resolution of 1, i.e. Sr = Se / RM(i, i) where Sr and
are the sizes (area or volume) of the circle/sphere and the element.

Parameters
----------
nr : int|None [None]
    compute only resolution radius for a single cell (otherwise all cells)
RM : numpy.matrix [None]
    already existing resolution matrix, otherwise compute it

[docstring: pygimli.frameworks.resolution.computeR (pygimli/frameworks/resolution.py, line 165)]
signature: def computeR(J, C, alpha=0.5):

Return diagonal of model resolution matrix.

Calculates the formal model resolution matrix deterministically following:

.. math::

    \mathbf{R_m} = (\mathbf{J}^T\mathbf{D}^T\mathbf{D}\mathbf{J} + \alpha
    \mathbf{C}^T\mathbf{C})^{-1}
    \mathbf{J}^T\mathbf{D}^T\mathbf{D}\mathbf{J}

.. note::

    The current implementation assumes that :math:`\mathbf{D}` is the
    identity matrix, i.e. equal data weights.

Parameters
----------
J : array
    Jacobian matrix.
C : array
    Constraint matrix.
alpha : float
    Regularization strength :math:`\alpha`.

[docstring: pygimli.frameworks.resolution.modelCovariance (pygimli/frameworks/resolution.py, line 204)]
signature: def modelCovariance(inv):

Formal model covariance matrix (MCM) from inversion.

Parameters
----------
inv : pygimli inversion object

Returns
-------
var  : variances (inverse square roots of MCM matrix)
MCMs : scaled MCM (such that diagonals are 1.0)

Examples
--------
>>> # import pygimli as pg
>>> # import matplotlib.pyplot as plt
>>> # from matplotlib.cm import bwr
>>> # INV = pg.Inversion(data, f)
>>> # par = INV.run()
>>> # var, MCM = modCovar(INV)
>>> # i = plt.imshow(MCM, interpolation='nearest',
>>> #                 cmap=bwr, vmin=-1, vmax=1)
>>> # plt.colorbar(i)
