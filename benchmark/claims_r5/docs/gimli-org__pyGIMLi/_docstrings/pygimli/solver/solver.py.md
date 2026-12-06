# Docstrings from pygimli/solver/solver.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.solver.solver (pygimli/solver/solver.py, line 1)]
signature: module pygimli.solver.solver

Finite-element solver and utility functions.

[docstring: pygimli.solver.solver.parseDictKey_ (pygimli/solver/solver.py, line 8)]
signature: def parseDictKey_(key, markers):

Parse dictionary key of type str to marker list.

[docstring: pygimli.solver.solver.parseMarkersDictKey (pygimli/solver/solver.py, line 13)]
signature: def parseMarkersDictKey(key, markers):

Parse dictionary key of type str to marker list.

Utility function to parse a dictionary key string into a valid list of
markers containing in a given markers list.

Parameters
----------
key: str | int
    Supported are
    - int: single markers
    - '*': all markers
    - 'm1': Single marker
    - 'm1,m2': Comma separated list
    - ':': Slice wildcard
    - 'start:stop:step': Slice like syntax

markers: [int]
    List of integers, e.g., cell or boundary markers

Returns
-------
mas: [int]
    List of integers described by key

[docstring: pygimli.solver.solver.boundaryIdsFromDictKey (pygimli/solver/solver.py, line 79)]
signature: def boundaryIdsFromDictKey(mesh, key, outside=True):

Find all boundaries matching a dictionary key.

Attributes
----------
mesh: :gimliapi:`GIMLI::Mesh`

key: str|int
    Representation for boundary marker. Will be parsed by
    :py:mod:`pygimli.solver.solver.parseMarkersDictKey`
outside: bool [True]
    Only select outside boundaries.

Returns
-------
dict: {marker, [boundary.id()]}

[docstring: pygimli.solver.solver.cellValues (pygimli/solver/solver.py, line 108)]
signature: def cellValues(mesh, arg, **kwargs):

Get a value for each cell.

Returns a array or vector of length mesh.cellCount() based on arg.
The preferable arg is a dictionary for the cell marker and the appropriate
cell value. The designated value can be calculated using a
`callable(cell, **kwargs)`, which is called on demand.

Attributes
----------
mesh: :gimliapi:`GIMLI::Mesh`
    Used if arg is callable

arg: float | int | complex | ndarray | iterable | callable | dict
    Argument to be parsed as cell data.
    If arg is a dictionary, its key will be interpreted as cell marker:

    Dictionary is key: value. Value can be float, int, complex or ndarray.
    The last for anistropic or elastic tensors.

    Key can be integer for cell marker or str, which will be interpreted as
    splice or list.
    See examples or `py:mod:pygimli.solver.parseMarkersDictKey`.

    Iterable of length mesh.nodeCount() to be interpolated to cell centers.

userData: class
    Used if arg is callable

Returns
-------
ret: :gimliapi:`GIMLI::Vector` | ndarray(mesh.cellCount(), xx )
    Array of desired length filled with the appropriate values.

Examples
--------
[code block removed]

[docstring: pygimli.solver.solver.parseArgToArray (pygimli/solver/solver.py, line 236)]
signature: def parseArgToArray(arg, nDof, mesh=None, userData={}):

Parse array related arguments to create a valid value array.

Parameters
----------
arg: float | int | iterable | callable
    The target array value that will be converted to an array.

    If arg is a callable with it must fulfill:

    :: arg(cell|node|boundary, userData={})

    Where MeshEntity is one of
    :gimliapi:`GIMLI::Cell` ,
    :gimliapi:`GIMLI::Node` or
    :gimliapi:`GIMLI::Boundary`
    depending on nDof, where nDof is mesh.cellCount(),
    mesh.nodeCount() or mesh.boundaryCount(),
    respectively.

nDof: int | [int]
    Desired array size.

mesh: :gimliapi:`GIMLI::Mesh`
    Used if arg is callable

userData: class
    Used if arg is callable

Returns
-------
ret: :gimliapi:`GIMLI::Vector`
    Array of desired length filled with the appropriate values.

[docstring: pygimli.solver.solver.generateBoundaryValue (pygimli/solver/solver.py, line 332)]
signature: def generateBoundaryValue(boundary, arg, time=0.0, userData={}, expectList=False, nCoeff=1):

Generate a value for the given Boundary.

TODO
----
    * support for complex vals

Parameters
----------
boundary: :gimliapi:`GIMLI::Boundary` or list of ..
    The related boundary.
expectList: bool[False]
    Allow list values for Robin BC.
arg: convertible | iterable | callable or list of ..
    - convertible into float
    - iterable of minimum length = boundary.id()
    - callable generator function

    If arg is a callable it must fulfill:

    :: arg(boundary=:gimliapi:`GIMLI::Boundary`, time=0.0, userData={})

    The callable function arg have to return appropriate values for all
    nodes of the boundary or one value for all nodes (scalar field only).
    Value can be scalar or vector field value, e.g., return force values
    for all nodes at a boundary to return an ndarray((nodes, dims)), e.g.
    'lambda _b: np.array([[forc_x, forc_y, forc_z] for n in _b.nodes()]).T'

Returns
-------
val: [float]
    Value for all nodes of the boundary.

[docstring: pygimli.solver.solver.parseArgPairToBoundaryArray (pygimli/solver/solver.py, line 423)]
signature: def parseArgPairToBoundaryArray(pair, mesh):

Parse boundary-related argument pairs.

Creates a list of [:gimliapi:`GIMLI::Boundary`, value|callable].

Parameters
----------
pair: tuple
    - [marker, arg]
    - [marker, [callable, \*\*kwargs]]
    - [marker, [arg_x, arg_y, arg_z]]
    - [boundary, arg]
    - ['\*', arg]
    - [node, arg]

    arg will be parsed by
    :py:mod:`pygimli.solver.solver.generateBoundaryValue`
    and distributed to each boundary.
    Callable functions will be executed at run time.
    Wildcard string '\*' is interpreted as all boundary elements with one
    neighboring cell
mesh: :gimliapi:`GIMLI::Mesh`
    Used to find boundaries by marker.

Returns
-------
bc: list()
    [:gimliapi:`GIMLI::Boundary`, value|callable]

[docstring: pygimli.solver.solver.parseArgToBoundaries (pygimli/solver/solver.py, line 493)]
signature: def parseArgToBoundaries(args, mesh):

Parse boundary-related arguments.

Create a valid list [ :gimliapi:`GIMLI::Boundary`, value|callable]

TODO
----
- callable dynamic at runtime

Parameters
----------
args : dict, float, callable
    Dictionary is preferred (key=value|callable).
    If args is just a callable or float every outer boundary is processed
    with args.

    List pairs will be removed or not correct parsed for vector valued
    problems. Callable will be evaluated at runtime. See examples.
    Else see :py:mod:`pygimli.solver.solver.parseArgPairToBoundaryArray`

mesh : :gimliapi:`GIMLI::Mesh`
    Used to find boundaries by marker

Returns
-------
boundaries : list()
    [ :gimliapi:`GIMLI::Boundary`, value|callable ]

Examples
--------
[code block removed]

[docstring: pygimli.solver.solver._bcIsForVectorValues (pygimli/solver/solver.py, line 618)]
signature: def _bcIsForVectorValues(bc, mesh):

Guess if boundary condition is for vector-valued problems.

[docstring: pygimli.solver.solver.parseMapToCellArray (pygimli/solver/solver.py, line 677)]
signature: def parseMapToCellArray(attributeMap, mesh, default=0.0):

Parse a value map to cell attributes.

A map should consist of pairs of marker and value.
A marker is an integer and corresponds to the cell.marker().

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    For each cell of mesh a value will be returned.

attributeMap : list | dict
    List of pairs [marker, value] ] || [[marker, value]],
    or dictionary with marker keys

default : float [0.0]
    Fill all unmapped attributes to this default.

Returns
-------
att : array
    Array of length mesh.cellCount()

[docstring: pygimli.solver.solver.grad (pygimli/solver/solver.py, line 746)]
signature: def grad(mesh, u, r=None):

Return the discrete interpolated gradient.

Return the discrete interpolated gradient :math:`\mathbf{v}`
for a given scalar field :math:`\mathbf{u}`.

.. math::
    \mathbf{v}(\mathbf{r}_{\mathcal{C}})
    &=
    \nabla u(\mathbf{r}_{\mathcal{N}})
    \\
    (\mathbf{v_x}(\mathbf{r}_{\mathcal{C}}),
     \mathbf{v_y}(\mathbf{r}_{\mathcal{C}}),
     \mathbf{v_z}(\mathbf{r}_{\mathcal{C}}))^{\text{T}}
    &=
    \left(\frac{\partial u}{\partial x},
     \frac{\partial u}{\partial y},
     \frac{\partial u}{\partial z}\right)^{\text{T}}

With :math:`\mathcal{N}=\cup_{i=0}^{N} \text{Node}_i`,
:math:`\mathcal{C}=\cup_{j=0}^{M} \text{Cell}_j`,
:math:`\mathbf{u}=\{u(\mathbf{r}_{i})\}\in I\!R` and
:math:`\mathbf{r}_{i} = (x_i, y_i, z_i)^{\text{T}}`

The discrete scalar field
:math:`\mathbf{u}(\mathbf{r}_{\mathcal{N}})`
need to be defined for each node position :math:`\mathbf{r}_{\mathcal{N}}`.
The resulting vector field :math:`\mathbf{v}(\mathbf{r}_{\mathcal{C}})`
is defined for each cell center position :math:`\mathbf{r}_{\mathcal{C}}`.
If you need other positions than the cell center,
provide an appropriate array of coordinates :math:`\mathbf{r}`.

Parameters
----------
mesh: :gimliapi:`GIMLI::Mesh`
    Discretization base, interpolation will be performed via finite element
    base shape functions.
u: array | callable
    Scalar field per mesh node position or an appropriate
    `callable([[x,y,z]])`
r: ndarray((M, 3)) [mesh.cellCenter()]
    Alternative target coordinates :math:`\mathbf{r}` for the resulting
    gradient field. i.e., the positions where the vector field is defined.
    Default are all cell centers.

Returns
-------
v: ndarray((M, 3))
    Resulting vector field defined on
    :math:`\mathbf{v}(\mathbf{r}_{\mathcal{C}})`.
    M is number of cells or length of given alternative coordinates r.

Examples
--------
[code block removed]

[docstring: pygimli.solver.solver.div (pygimli/solver/solver.py, line 835)]
signature: def div(mesh, v):

Return the discrete interpolated divergence field.

    Return the discrete interpolated divergence field. :math:`\mathbf{u}`
    for each cell for a given vector field :math:`\mathbf{v}`.
    First order integration via boundary center.

.. math::
    d(cells) & = \nabla\cdot\vec{v} \\
    d(c_i) & = \sum_{j=0}^{N_B}\vec{v}_{B_j} \cdot \vec{n}_{B_j}

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    Discretization base, interpolation will be performed via finite element
    base shape functions.

V : array(N,3) | R3Vector
    Vector field at cell centers or boundary centers

Returns
-------
d : array(M)
    Array of divergence values for each cell in the given mesh.

Examples
--------
[code block removed]

[docstring: pygimli.solver.solver.divergence (pygimli/solver/solver.py, line 909)]
signature: def divergence(mesh, func=None, normMap=None, order=1):

Divergence for callable function func((x,y,z)).

MOVE THIS to a better place

Return sum div over boundary.

Parameters
----------
func : function
    function to be called
normMap : [[]]
    mapping

Returns
-------
div : iterable

[docstring: pygimli.solver.solver.triDiagToeplitz (pygimli/solver/solver.py, line 993)]
signature: def triDiagToeplitz(dom, a, l, r, start=0, end=-1):

Create tri-diagonal Toeplitz matrix.

[docstring: pygimli.solver.solver.identity (pygimli/solver/solver.py, line 1010)]
signature: def identity(dom, start=0, end=-1, scale=1):

Create identity matrix.

[docstring: pygimli.solver.solver.showSparseMatrix (pygimli/solver/solver.py, line 1025)]
signature: def showSparseMatrix(mat, full=False):

Show the content of a sparse matrix.

Parameters
----------
mat: :gimliapi:`GIMLI::SparseMatrix` | :gimliapi:`GIMLI::SparseMapMatrix`
    Matrix to be shown.
full: bool [False]
    Show as dense matrix.

[docstring: pygimli.solver.solver.LinSolver (pygimli/solver/solver.py, line 1059)]
signature: class LinSolver:

Proxy class for the solution of linear systems of equations.

[docstring: pygimli.solver.solver.LinSolver.__init__ (pygimli/solver/solver.py, line 1062)]
signature: def __init__(self, mat=None, solver=None, verbose=False, **kwargs):

Init the solver proxy class with a matrix and start factorization.

Args
----
solver: str [None]
    Name for the used solver (pg (umfpack or cholmod), scipy).
    If solver is none decide from matrix type.

[docstring: pygimli.solver.solver.LinSolver.isFactorized (pygimli/solver/solver.py, line 1107)]
signature: def isFactorized(self):

Is factorized.

[docstring: pygimli.solver.solver.LinSolver.factorize (pygimli/solver/solver.py, line 1111)]
signature: def factorize(self, mat):

Factorization.

[docstring: pygimli.solver.solver.LinSolver.factorizePG (pygimli/solver/solver.py, line 1122)]
signature: def factorizePG(self, mat):

Generate solver using pyGIMLi linear solver.

[docstring: pygimli.solver.solver.LinSolver.factorizeSciPy (pygimli/solver/solver.py, line 1128)]
signature: def factorizeSciPy(self, mat):

Generate solver/factorization using SciPy linear solver.

[docstring: pygimli.solver.solver.LinSolver.__call__ (pygimli/solver/solver.py, line 1138)]
signature: def __call__(self, b):

Shortcut to self.solve(b).

[docstring: pygimli.solver.solver.LinSolver._convertRHS (pygimli/solver/solver.py, line 1142)]
signature: def _convertRHS(self, b):

Convert right hand side vector into the desired format.

[docstring: pygimli.solver.solver.LinSolver.solve (pygimli/solver/solver.py, line 1148)]
signature: def solve(self, b):

Solve system with right-hand side vector.

[docstring: pygimli.solver.solver.linSolve (pygimli/solver/solver.py, line 1158)]
signature: def linSolve(mat, b, solver=None, verbose=False, **kwargs):

Direct linear solution after :math:`\textbf{x}` using core LinSolver.

.. math::

    \textbf{A}\textbf{x} = \textbf{b}

If :math:`\textbf{A}` is symmetric, sparse and positive definite.

Parameters
----------
mat: :gimliapi:`GIMLI::SparseMatrix`, :gimliapi:`GIMLI::SparseMapMatrix`,
    numpy.array

    System matrix. Need to be symmetric, sparse and positive definite.

b: iterable array
    Right hand side of the equation.

solver: str [None]
    Try to choose a solver, 'pg' for pygimli core cholmod or umfpack.
    'np' for numpy linalg or scipy.sparse.linalg.
    Automatic choosing if solver is None depending on matrixtype.

verbose: bool [False]
    Be verbose.

Returns
-------
x: :gimliapi:`GIMLI::Vector`
    Solution vector.

[docstring: pygimli.solver.solver.applyDirichlet (pygimli/solver/solver.py, line 1282)]
signature: def applyDirichlet(mat, rhs, uDirIndex, uDirichlet):

Apply Dirichlet BC. This should be moved into the core.

[docstring: pygimli.solver.solver.getDirichletMap (pygimli/solver/solver.py, line 1301)]
signature: def getDirichletMap(mat, boundaryPairs, time=0.0, userData={}, nodePairs=None, dofOffset=0, nCoeff=1, dofPerCoeff=None):

Get map of index: dirichlet value.

Apply Dirichlet boundary condition to the system matrix S and rhs vector.
The right hand side values for h can be given for each boundary
element individually by setting proper boundary pair arguments.

.. math::
    u(\textbf{r}, t) = h
    \quad\text{for}\quad\textbf{r}\quad\text{on}\quad\delta\Omega=
    \Gamma_{\text{Dirichlet}}

Parameters
----------
mat: :gimliapi:`GIMLI::SparseMatrix`
    System matrix of the system equation.
boundaryPair: list()
    List of pairs [:gimliapi:`GIMLI::Boundary`, h].
    The value :math:`h` will assigned to the nodes of the boundaries.
    Later assignment overwrites prior.

    :math:`h` need to be a scalar value (float or int) or
    a value generator function that will be executed at runtime.
    See :py:mod:`pygimli.solver.solver.parseArgToBoundaries`
    and :ref:`tut:modelling_bc` for example syntax,
nodePairs: list() | callable
    List of pairs [nodeID, uD].
    The value uD will assigned to the nodes given there ids.
    This node value settings will overwrite any prior settings due to
    boundaryPair.
time: float
    Will be forwarded to value generator.
userData: class
    Will be forwarded to value generator.
dofOffset: int[0]
    Offset for matrix index.

[docstring: pygimli.solver.solver.assembleDirichletBC (pygimli/solver/solver.py, line 1416)]
signature: def assembleDirichletBC(mat, boundaryPairs, rhs=None, time=0.0, userData={}, nodePairs=None, dofOffset=0, nCoeff=1, dofPerCoeff=None):

Apply Dirichlet boundary condition.

Args
----
rhs: :py:mod:`Vector`
    Right hand side vector of the system equation will bet set to
    :math:`u_{\text{D}}`

[docstring: pygimli.solver.solver.assembleNeumannBC (pygimli/solver/solver.py, line 1441)]
signature: def assembleNeumannBC(rhs, boundaryPairs, nDim=1, time=0.0, userData={}, dofOffset=0, nCoeff=1, dofPerCoeff=None):

Apply Neumann condition to the system matrix S.

Apply Neumann condition to the system matrix S.
The right hand side values for g can be given for each boundary
element individually by setting proper boundary pair arguments.

.. math::
    \frac{\partial u(\textbf{r}, t)}{\partial\textbf{n}}
    = \textbf{n}\nabla u(\textbf{r}, t) = g
    \quad\text{for}\quad\textbf{r}\quad\text{on}\quad\delta\Omega=\Gamma_{\text{Neumann}}

Parameters
----------
rhs: :py:mod:`Vector`
    Right hand side vector of length node count.
boundaryPair : list()
    List of pairs [ :gimliapi:`GIMLI::Boundary`, g ].
    The value :math:`g` will assigned to the nodes of the boundaries.
    Later assignment overwrites prior.

    :math:`g` need to be a scalar value (float or int) or
    a value generator function that will be executed at run time.

    See :py:mod:`pygimli.solver.solver.parseArgToBoundaries`
    and :ref:`tut:modelling_bc` for example syntax,
nDim: int [1]
    Number of dimensions for vector valued problems. The rhs array need to
    have the correct size, i.e., number of Nodes * mesh.dimension()
time: float
    Will be forwarded to value generator.
userData: class
    Will be forwarded to value generator.
dofOffset: int[0]
    Offset for matrix index.

[docstring: pygimli.solver.solver.assembleRobinBC (pygimli/solver/solver.py, line 1541)]
signature: def assembleRobinBC(mat, boundaryPairs, rhs=None, time=0.0, userData={}, dofOffset=0, nCoeff=1, dofPerCoeff=None):

Apply Robin boundary condition.

Apply Robin boundary condition to the system matrix and the rhs vector:

.. math::
    \frac{\partial u(\textbf{r}, t)}{\partial\textbf{n}}
    & = \alpha(u_0-u) \quad\text{or} \\
    \beta\frac{\partial u(\textbf{r}, t)}{\partial\textbf{n}}
    + \alpha u
    & = \gamma \\
    & \quad\text{for}\quad\textbf{r}\quad\text{on}\quad\delta\Omega=
    \Gamma_{\text{Robin}}\\

Arguments
---------
mat: :gimliapi:`GIMLI::SparseMatrix`
    System matrix of the system equation.

boundaryPair: list
    List of pairs [:gimliapi:`GIMLI::Boundary`,
    :math:`a, u_0` | :math:`\alpha, \beta, \gamma`].
    The values will assigned to the nodes of the boundaries.
    Later assignment overwrites prior.

    Values can be a single value for :math:`\alpha` or :math:`a`,
    two values will be interpreted as :math:`a, u_0`,
    and three values will be :math:`\alpha, \beta, \gamma`.
    Also generator (callable) is possible which will be executed at runtime
    See :py:mod:`pygimli.solver.solver.parseArgToBoundaries`
    :ref:`tut:modelling_bc` or testing/test_FEM.py for example syntax.

time: float
    Will be forwarded to value generator.
userData: dict
    Will be forwarded to value generator.
dofOffset: int[0]
    Offset for matrix index.

[docstring: pygimli.solver.solver.assembleBC (pygimli/solver/solver.py, line 1644)]
signature: def assembleBC(bc, mesh, mat, rhs, time=None, userData={}, dofOffset=0, nCoeff=1):

Assemble all types of boundary conditions.

Forward to appropriate assemble functions.

Parameters
----------
mesh : pg.Mesh
    mesh
mat : pg.SparseMapMatrix
    system matrix
rhs : vector
    right-hand side
time : float|iterable
    time vector
userData : dict
    user data passed to the assembly functions
dofOffset : int
    offset for degree of freedom numbering

Returns
-------
map{id: uDirichlet}: Map of index to Dirichlet value.

[docstring: pygimli.solver.solver.assembleLoadVector (pygimli/solver/solver.py, line 1732)]
signature: def assembleLoadVector(mesh, f, userData={}):

Assemble the load vector. See createLoadVector.

[docstring: pygimli.solver.solver.createForceVector (pygimli/solver/solver.py, line 1738)]
signature: def createForceVector(mesh, f, userData={}):

Create a right hand side vector for vector valued solutions.

Parameters
----------
f: convertible
    List of rhs side options. Must be convertible to createLoadVector.
    See :py:mod:`createLoadVector`
rhs: np.array()
    Squeezed vector of length mesh.nodeCount() * mesh.dimensions()

[docstring: pygimli.solver.solver.createLoadVector (pygimli/solver/solver.py, line 1763)]
signature: def createLoadVector(mesh, f=1.0, userData={}):

Create right-hand-side vector from load/force vectors.

Based on given mesh and load values (scalar solution) or
force vectors (vector value solution).

TODO
----
    * Callable for vector valued problems
    * Callable called dynamic on demand

Parameters
----------
f: float[1.0], array, callable(cell, [userData]), [f_x, f_y, f_z]

    * float will be assumed as constant for all cells
        like rhs = rhs(np.ones(mesh.cellCount() * f),
    * array of length mesh.cellCount() will be processed as load value for
        each cell: rhs = rhs(f),
    * array of length mesh.nodeCount() is assumed to be already processed
        correct: rhs = f
    * callable is evaluated on once for each cell and need to return a load
        value for each cell and can have  optional a userData dictionary:
        `f_cell = f(cell, [userData={}])`
        rhs = rhs(f(c, userData) for c in mesh.cells())
    * list with length of mesh.dimension() of float or array entries will
        create a squeezed rhs for vector valued problems
        rhs = squeeze([rhs(f[0]), rhs(f[1]), rhs(f[2])])

Returns
-------
rhs: pg.Vector(mesh.nodeCount())
    Right-hand side load vector for scalar values or squeezed vector values

[docstring: pygimli.solver.solver.createStiffnessMatrix (pygimli/solver/solver.py, line 1908)]
signature: def createStiffnessMatrix(mesh, a=None, isVector=False):

Create the Stiffness matrix.

Calculates the Stiffness matrix :math:`{\bf S}` for the given mesh scaled
with the per cell values a.

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    Arbitrary mesh to calculate the stiffness for.
    Type of base and shape functions depends on the cell types.

a : iterable of type float, int, complex, :gimliapi:`GIMLI::Matrix`
    Per cell values., e.g., physical parameter.
    Length of a need to be `mesh.cellCount()`.
    If None given default is 1.

isVector : bool [False]
    We want to solve for vector valued problems. Resulting SparseMatrix is
    a SparseMapMatrix and have the dimension
    `(nNodes x nDims, nNodes x nDims)` with `nNodes = mesh.nodeCount()` and
    `nDims = mesh.dimension()`.

Returns
-------
A : :gimliapi:`GIMLI::SparseMatrix` | SparseMapMatrix
    Stiffness matrix, with real or complex values.

[docstring: pygimli.solver.solver.createMassMatrix (pygimli/solver/solver.py, line 2000)]
signature: def createMassMatrix(mesh, b=None):

Create the mass matrix.

Calculates the Mass matrix (Finite element identity) for the given mesh.

..math::
        ...

Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`

    Arbitrary mesh to calculate the mass element matrix.
    Type of base and shape functions depends on the cell types.

b : array
    Per cell values. If None given default is 1.

Returns
-------
A : :gimliapi:`GIMLI::SparseMatrix`
    Mass element matrix

[docstring: pygimli.solver.solver.intDomain (pygimli/solver/solver.py, line 2052)]
signature: def intDomain(u, mesh=None):

Return integral over nodal solution :math:`u`.

.. math::
    \int_{\Omega} u

TODO
----
    * refactor
    * better name?
    * Documentation

[docstring: pygimli.solver.solver._feNorm (pygimli/solver/solver.py, line 2070)]
signature: def _feNorm(u, mat):

Create a norm within a Finite Element space.

Create the Finite Element Norm with a preassembled system matrix.

[docstring: pygimli.solver.solver.normL2 (pygimli/solver/solver.py, line 2078)]
signature: def normL2(u, mat=None, mesh=None):

Create Lebesgue (L2) norm for finite element space.

Find the L2 Norm for a solution for the finite element space. :math:`u`
exact solution     :math:`{\bf M}` Mass matrix, i.e., Finite element
identity matrix.

.. math::

    L2(f(x)) = || f(x) ||_{L^2} & = (\int |f(x)|^2 \mathrm{d}\:x)^{1/2} \\
                                & \approx h (\sum |f(x)|^2 )^{1/2} \\
    L2(u) = || u ||_{L^2} & = (\int |u|^2 \mathrm{d}\:x)^{1/2} \\
                          & \approx (\sum M (u))^{1/2} \\
    e_{L2_rel} = \frac{L2(u)}{L2(u)} & =
                           \frac{(\sum M(u))^{1/2}}{(\sum M u)^{1/2}}

The error for any approximated solution :math:`u_h` correlates to the L2
norm of 'L2Norm(u - u_h, M)'. If you like relative values, you can also
normalize this error with 'L2Norm(u - u_h, M) / L2Norm(u, M)*100'.

Parameters
----------
u : iterable
    Node based value to compute the L2 norm for.

mat : Matrix
    Mass element matrix.

mesh : :gimliapi:`GIMLI::Mesh`
    Mesh with the FE space to generate M if necessary.

Returns
-------
ret : float
    :math:`L2(u)` norm.

[docstring: pygimli.solver.solver.normH1 (pygimli/solver/solver.py, line 2132)]
signature: def normH1(u, mat=None, mesh=None):

Create (H1) norm for the finite element space.

Parameters
----------
u : iterable
    Node based value to compute the H1 norm for.

mat : Matrix
    Stiffness matrix.

mesh : :gimliapi:`GIMLI::Mesh`
    Mesh with the FE space to generate S if necessary.

Returns
-------
ret : float
    :math:`H1(u)` norm.

[docstring: pygimli.solver.solver.solve (pygimli/solver/solver.py, line 2165)]
signature: def solve(mesh, **kwargs):

Solve partial differential equation.

This is a syntactic sugar convenience function for solving partial
differential equation on a given mesh.
Using the best guess method for the given parameter.
Currently only Finite Element calculation using
:py:mod:`pygimli.solver.solveFiniteElements`

TODO
:py:mod:`pygimli.solver.solveFiniteVolume`

[docstring: pygimli.solver.solver.solveFiniteElements (pygimli/solver/solver.py, line 2181)]
signature: def solveFiniteElements(mesh, a=1.0, b=None, f=0.0, bc=None, times=None, c=1.0, userData={}, verbose=False, **kwargs):

Solve partial differential equation with Finite Elements.

This is a syntactic sugar convenience function for using the Finite Element
functionality of the library core to solve partial differential equation
(PDE) that match the following form:

.. math::

    c \frac{\partial u}{\partial t} & = \nabla\cdot(a \nabla u)
    + b u + f(\mathbf{r},t)~~|~~\Omega_{\text{Mesh}}\\
    u & = h~~|~~\Gamma_{\text{Dirichlet}}\\
    a\frac{\partial u}{\partial \mathbf{n}} & =
    g~~|~~\Gamma_{\text{Neumann}}\\
    \alpha u + \beta\frac{\partial u}{\partial \mathbf{n}} & =
    \gamma~~|~~\Gamma_{\text{Robin}}\\
    \frac{\partial u}{\partial \mathbf{n}} & =
    \alpha(u_0-u)~~|~~\Gamma_{\text{Robin}}

for the scalar :math:`u(\mathbf{r}, t)` or vector
:math:`\mathbf(u)(\mathbf{r}, t)` solution at each node of a given mesh.
The Domain :math:`\Omega` and the Boundary :math:`\Gamma` are defined
through the mesh with appropriate boundary marker.

To ensure vector solution, either set vector forces or at least one
vector component boundary condition.

TODO
----
* unsteady ub and dub
* 'Infinity' Boundary condition (u vanishes at infinity)

Parameters
----------
mesh: :gimliapi:`GIMLI::Mesh`
    Mesh represents spatial discretization of the calculation domain
a: value | array | callable(cell, userData)
    Cell values of type float or complex can be scalar, anisotropy matrix
    or elastic tensor.
b: value | array | callable(cell, userData) [None]
    Cell values. None means the term is unused.
c: value | array | callable(cell, userData) [None]
    Scale the unsteady term, only for times is not None.
f: value | array(cells) | array(nodes) | callable(args, kwargs)
    force values, for vector fields use (n x dim) values.
bc: dict()
    Dictionary of boundary conditions.
    Current supported boundary conditions by dictionary keys:
    ``Dirichlet``, ``Neumann``, ``Robin``, ``Node``.

    The dictionary can contain multiple `key: Arg`. `Arg` will be parsed
    by :py:mod:`pygimli.solver.solver.parseArgPairToBoundaryArray`

    If the dictionary key is ``Node`` then fixed values for single node
    indices can by be given. e.g., `bc={'Node': [nodeID, value]}`.
    Note this is only a shortcut
    for `bc={'Dirichlet': [mesh.node(nodeID), value]}`.

    The parameter `a` for Neumann boundary condition is chosen
    automatically from the diffusivity parameter `a` of the associated cell.

times: array [None]
    Solve as time dependent problem for the given times.

Keyword Arguments
-----------------
**kwargs
    u0: value | array | callable(pos, userData)
        Node values
    theta: float [1]
        * :math:`\theta = 0` means explicit Euler, maybe stable for
            :math:`\Delta t \quad\text{near}\quad h`
        * :math:`\theta = 0.5`, Crank-Nicolson scheme, maybe instable
        * :math:`\theta = 2/3`, Galerkin scheme
        * :math:`\theta = 1`, implicit Euler

        If unsure choose :math:`\theta = 0.5 + \epsilon` (probably stable).

    dynamic: bool [False]
        Boundary conditions for time depending problems will be considered
        dynamic for each time step.
    stats: bool
        Give some statistics.
    progress: bool
        Give some calculation progress.
    assembleOnly: bool
        Stops after matrix asssemblation.
        Returns the system matrix A and the rhs vector.
    fixPureNeumann: bool [auto]
        If set or detected automatic, we add the additional condition:
        :math:`\int_\Omega u dv = 0` making elliptic problems well-posed.
    rhs: iterable
        Pre assembled rhs. Will preferred on any f settings.
    ws: dict
        The WorkSpace is a dictionary that will get
        some temporary data during the calculation.
        Any keyvalue 'u' in the dictionary is used for the resulting array.
    vectorValued: bool (False)
        Solution forced to vector valued, in case the auto detection fails

Returns
-------
u: array
    Returns the solution u either 1,n array for stationary problems or
    for m,n array for m time steps

See also
--------
:ref:`tut:modelling` and :py:mod:`pygimli.solver.solve`

Examples
--------
>>> # no need to import matplotlib, pygimli show does.
>>> import pygimli as pg
>>> import pygimli.meshtools as mt
>>> world = mt.createWorld(start=[-10, 0], end=[10, -10],
...                        marker=1, worldMarker=False)
>>> c1 = mt.createCircle(pos=[0.0, -5.0], radius=3.0, area=.1, marker=2)
>>> mesh = mt.createMesh([world, c1], quality=34.3)
>>> u = pg.solver.solveFiniteElements(mesh, a={1: 100.0, 2: 1.0},
...                                   bc={'Dirichlet':{4: 1.0, 3: 0.0}})
>>> ax = pg.show(mesh, u, showMesh=True)[0]
>>> _ = pg.show(c1, ax=ax, fillRegion=False)

[docstring: pygimli.solver.solver.checkCFL (pygimli/solver/solver.py, line 2548)]
signature: def checkCFL(times, mesh, vMax, verbose=False):

Check Courant-Friedrichs-Lewy condition.

For advection and flow problems. CFL Number should be lower then 1 to
ensure stability.

Parameters
----------

[docstring: pygimli.solver.solver.crankNicolson (pygimli/solver/solver.py, line 2584)]
signature: def crankNicolson(times, S, I, f=None, u0=None, theta=1.0, dirichlet=None, solver=None, progress=None):

Solve time dependent problems using Crank-Nicolson scheme.

Limitations so far:
    S = Needs to be constant over time (i.e. no change in coefficients)
    f = constant over time (would need assembling in every step)

Args
----
times: iterable(float)
    Timeteps to solve for. Give at least 2.
S: Matrix
    Systemmatrix holds your discrete equations and boundary conditions
I: Matrix
    Identity matrix (FD, FV) or Masselementmatrix (FE) to handle solution
    vector
u0: iterable [None]
    Starting condition. zero if not given
f: iterable (float) [None]
    External forces. Note f might also contain compensation values due to
    algebraic Dirichlet correction of S
theta: float [1.0]
    * 0: Backward difference scheme (implicit)
    * 1: Forward difference scheme (explicit)
        strong time steps dependency .. will be unstable for to small values
    * 0.5: probably best tradeoff but can also be unstable

dirichlet: dirichlet generator
    Generator object to apply dirichlet boundary conditions
solver: LinSolver [None]
    Provide a pre configured solver if you want some special.
progress: Progress [None]
    Provide progress object if you want to see some.

Returns
-------
np.ndarray:
    Solution for each time steps

[docstring: pygimli.solver.solver.RungeKutta (pygimli/solver/solver.py, line 2709)]
signature: class RungeKutta(object):

TODO DOCUMENT ME

[docstring: pygimli.solver.solver.RungeKutta.__init__ (pygimli/solver/solver.py, line 2727)]
signature: def __init__(self, solver, verbose=False):

TODO DOCUMENT_ME

[docstring: pygimli.solver.solver.RungeKutta.run (pygimli/solver/solver.py, line 2739)]
signature: def run(self, u0, dt, tMax=1):

TODO DOCUMENT_ME

[docstring: pygimli.solver.solver.RungeKutta.start (pygimli/solver/solver.py, line 2748)]
signature: def start(self, u0, dt, tMax=1):

TODO DOCUMENT_ME

[docstring: pygimli.solver.solver.RungeKutta.step (pygimli/solver/solver.py, line 2763)]
signature: def step(self):

TODO DOCUMENT ME
