# Docstrings from pygimli/solver/solverFiniteVolume.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.solver.solverFiniteVolume (pygimli/solver/solverFiniteVolume.py, line 1)]
signature: module pygimli.solver.solverFiniteVolume

Simple Finite Volume Solver.

[docstring: pygimli.solver.solverFiniteVolume.cellDataToBoundaryData (pygimli/solver/solverFiniteVolume.py, line 11)]
signature: def cellDataToBoundaryData(mesh, v):

TODO Documentme.

[docstring: pygimli.solver.solverFiniteVolume.boundaryNormals (pygimli/solver/solverFiniteVolume.py, line 18)]
signature: def boundaryNormals(mesh):

Collect all boundary outer normal vectors.

[docstring: pygimli.solver.solverFiniteVolume._boundaryToCellDistances (pygimli/solver/solverFiniteVolume.py, line 28)]
signature: def _boundaryToCellDistances(mesh):

TODO Documentme.

[docstring: pygimli.solver.solverFiniteVolume._boundaryToCellDistancesBound (pygimli/solver/solverFiniteVolume.py, line 33)]
signature: def _boundaryToCellDistancesBound(b):

TODO Documentme.

[docstring: pygimli.solver.solverFiniteVolume.cellDataToBoundaryGrad (pygimli/solver/solverFiniteVolume.py, line 46)]
signature: def cellDataToBoundaryGrad(mesh, v, vGrad):

TODO Documentme.

[docstring: pygimli.solver.solverFiniteVolume.cellToFace (pygimli/solver/solverFiniteVolume.py, line 83)]
signature: def cellToFace(boundary, vec, harmonic=False):

DEPRECATED.

Interpolate cell to face values by weighted arithmetic/harmonic mean.

[docstring: pygimli.solver.solverFiniteVolume.cellToFaceArithmetic (pygimli/solver/solverFiniteVolume.py, line 120)]
signature: def cellToFaceArithmetic(boundary, AMM):

TODO Documentme.

[docstring: pygimli.solver.solverFiniteVolume.cellDataToBoundaryDataMatrix (pygimli/solver/solverFiniteVolume.py, line 151)]
signature: def cellDataToBoundaryDataMatrix(mesh):

TODO Documentme.

[docstring: pygimli.solver.solverFiniteVolume.cellDataToCellGrad2 (pygimli/solver/solverFiniteVolume.py, line 161)]
signature: def cellDataToCellGrad2(mesh, v):

TODO Documentme.

[docstring: pygimli.solver.solverFiniteVolume.cellDataToCellGrad (pygimli/solver/solverFiniteVolume.py, line 178)]
signature: def cellDataToCellGrad(mesh, v, CtB):

TODO Documentme.

[docstring: pygimli.solver.solverFiniteVolume.findVelocity (pygimli/solver/solverFiniteVolume.py, line 211)]
signature: def findVelocity(mesh, v, b, c, nc=None):

Find velocity for boundary b based on vector field v.

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`

v : array [(N,dim)]
    velocity field [[v_i,]_j,] with i=[1..3] for the mesh dimension
    and j = [0 .. N-1] per Cell or per Node so N is either
    mesh.cellCount() or mesh.nodeCount()

b : :gimliapi:`GIMLI::Boundary`
    Boundary

c : :gimliapi:`GIMLI::Cell`

    Associated Cell in flow direction

nc : :gimliapi:`GIMLI::Cell`
    Associated neighbor cell .. if one given
    from flow direction

[docstring: pygimli.solver.solverFiniteVolume.findDiffusion (pygimli/solver/solverFiniteVolume.py, line 258)]
signature: def findDiffusion(mesh, a, b, c, nc=None):

TODO Documentme.

Parameters
----------
a :
    Attribute for diffusion coefficient. Cell based or Boundary based

b : :gimliapi:`GIMLI::Boundary`
    Boundary

c : :gimliapi:`GIMLI::Cell`

    Associated cell in flow direction

nc : :gimliapi:`GIMLI::Cell`
    associated neighbor cell .. if one given
    from flow direction

[docstring: pygimli.solver.solverFiniteVolume.diffusionConvectionKernel (pygimli/solver/solverFiniteVolume.py, line 300)]
signature: def diffusionConvectionKernel(mesh, a=None, b=0.0, uB=None, duB=None, vel=0, fn=None, scheme='CDS', sparse=False, time=0.0, userData=None):

Generate system matrix for diffusion and convection in a velocity field.

Particle concentration u inside a velocity field.

Peclet Number - ratio between convection/diffusion = F/D
    F = velocity flow through volume boundary,
    D = diffusion coefficient

Parameters
----------
mesh: :gimliapi:`GIMLI::Mesh`
    Mesh represents spatial discretization of the calculation domain
a: value | array | callable(cell, userData)
    Diffusion coefficient per cell
b: value | array | callable(cell, userData)
    TODO What is b
fn: iterable(cell)
    TODO What is fn
vel: ndarray (N,dim) | RMatrix(N,dim)
    velocity field [[v_i,]_j,] with i=[1..3] for the mesh dimension
    and j = [0 .. N-1] per Cell or per Node so N is either
    mesh.cellCount() or mesh.nodeCount()
scheme: str [CDS]
    Finite volume scheme
    * CDS -- Central Difference Scheme.
        maybe irregular for Peclet no. |F/D| > 2
        Diffusion dominant. Error of order 2
    * UDS -- Upwind Scheme.
        Convection dominant. Error of order 1
    * HS -- Hybrid Scheme.
        Diffusion dominant for Peclet-number |(F/D)| < 2
        Convection dominant else.
    * PS -- Power Law Scheme.
        Identical to HS for Peclet-number |(F/D)| > 10 and near to ES else
        Convection dominant.
    * ES -- Exponential scheme
        Only stationary one-dimensional but exact solution
Returns
-------
S: :gimliapi:`GIMLI::SparseMatrix` | numpy.ndarray(nCells, nCells)
    Kernel matrix, depends on vel, a, b, scheme, uB, duB .. if some of this
    has been changed you cannot cache these matrix
rhsBoundaryScales: ndarray(nCells)
    RHS offset vector

[docstring: pygimli.solver.solverFiniteVolume.solveFiniteVolume (pygimli/solver/solverFiniteVolume.py, line 504)]
signature: def solveFiniteVolume(mesh, a=1.0, b=0.0, f=0.0, fn=0.0, vel=None, u0=0.0, times=None, uL=None, relax=1.0, ws=None, scheme='CDS', **kwargs):

Solve partial differential equation with Finite Volumes.

This function is a syntactic sugar proxy for using the Finite Volume
functionality of the library core to solve elliptic and parabolic partial
differential of the following type:

.. math::

    \frac{\partial u}{\partial t} + \mathbf{v}\cdot\nabla u & = \nabla\cdot(a \nabla u) + b u + f(\mathbf{r},t)\\
    u(\mathbf{r}, t) & = u_B  \quad\mathbf{r}\in\Gamma_{\text{Dirichlet}}\\
    \frac{\partial u(\mathbf{r}, t)}{\partial \mathbf{n}} & = u_{\partial \text{B}}  \quad\mathbf{r}\in\Gamma_{\text{Neumann}}\\
    u(\mathbf{r}, t=0) & = u_0 \quad\text{with} \quad\mathbf{r}\in\Omega

The Domain :math:`\Omega` and the Boundary :math:`\Gamma` are defined
through the given mesh with appropriate boundary marker.

The solution :math:`u(\mathbf{r}, t)` is given for each cell in the mesh.

TODO:

 * Refactor with solver class and Runga-Kutte solver
 * non steady boundary conditions

Parameters
----------
mesh: :gimliapi:`GIMLI::Mesh`
    Mesh represents spatial discretization of the calculation domain
a: value | array | callable(cell, userData)
    Stiffness weighting per cell values.
b: value | array | callable(cell, userData)
    Scale for mass values b
f: iterable(cell)
    Load vector
fn: iterable(cell)
    TODO What is fn
vel: ndarray (N,dim) | RMatrix(N,dim)
    Velocity field :math:`\mathbf{v}(\mathbf{r}, t=\text{const}) = \{[v_i]_j,\}`
    with :math:`i=[1\ldots 3]` for the mesh dimension
    and :math:`j = [0\ldots N-1]` with N either the amount of cells,
    nodes, or boundaries.
    Velocities per boundary are preferred and will be interpolated
    on demand.
u0: value | array | callable(cell, userData)
    Starting field
times: iterable
    Time steps to calculate for.
ws Workspace
    This can be an empty class that will used as an Workspace to store and
    cache data.

    If ws is given: The system matrix is taken from ws or
    calculated once and stored in ws for further usage.

    The system matrix is cached in this Workspace as ws.S
    The LinearSolver with the factorized matrix is cached in
    this Workspace as ws.solver
    The rhs vector is only stored in this Workspace as ws.rhs
scheme: str [CDS]
    Finite volume scheme:
    :py:mod:`pygimli.solver.diffusionConvectionKernel`
**kwargs:
    * bc : Boundary Conditions dictionary, see pg.solver
    * uB : Dirichlet boundary conditions DEPRECATED
    * duB : Neumann boundary conditions DEPRECATED

Returns
-------
u: ndarray(nTimes, nCells)
    Solution field for all time steps.

[docstring: pygimli.solver.solverFiniteVolume.createFVPostProzessMesh (pygimli/solver/solverFiniteVolume.py, line 721)]
signature: def createFVPostProzessMesh(mesh, u, uDirichlet):

Create node based post processing of cell centered FV solutions.

Create a mesh suitable for node based post processing of cell
centered Finite Volume solutions.
This is something like cellDataToNodeData with extra Dirichlet points
but without smoothing due to interpolation.

IMPROVE DOC!!

Parameters
----------

[docstring: pygimli.solver.solverFiniteVolume.applyBoundaryValues (pygimli/solver/solverFiniteVolume.py, line 797)]
signature: def applyBoundaryValues(uB, mesh, uBBC):

TODO Documentme.

[docstring: pygimli.solver.solverFiniteVolume.__d (pygimli/solver/solverFiniteVolume.py, line 809)]
signature: def __d(name, v, showAll=False):

TODO Documentme.

[docstring: pygimli.solver.solverFiniteVolume.__solveStokes (pygimli/solver/solverFiniteVolume.py, line 816)]
signature: def __solveStokes(mesh, viscosity, velBoundary=None, preBoundary=None, pre0=None, vel0=None, tol=0.0001, maxIter=1000, verbose=1, **kwargs):

Steady Navier-Stokes solver.

[docstring: pygimli.solver.solverFiniteVolume._test_ConvectionAdvection (pygimli/solver/solverFiniteVolume.py, line 1002)]
signature: def _test_ConvectionAdvection():

Test against a reference solution.
taken from https://www.ctcms.nist.gov/fipy/examples/flow/generated/examples.flow.stokesCavity.html
