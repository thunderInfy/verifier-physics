# Docstrings from adflow/pyADflow.py (Python; signature line and docstring only, code bodies not shown)

[docstring: adflow.pyADflow (adflow/pyADflow.py, line 1)]
signature: module adflow.pyADflow

pyADflow - A Python interface to ADflow.

Copyright (c) 2008 by Mr.C.A (Sandy) Mader
All rights reserved. Not to be used for commercial purposes.
Revision: 1.0   $Date: 03/07/2008 11:00$

Developers:
-----------
- Dr. Gaetan K.W. Kenway (GKK)
- Mr. C.A.(Sandy) Mader (SM)
- Dr. Ruben E. Perez (RP)

History
-------
v. 1.0  - Original pyAero Framework Implementation (RP,SM 2008)

[docstring: adflow.pyADflow.ADFLOWWarning (adflow/pyADflow.py, line 38)]
signature: class ADFLOWWarning(object):

Format a warning message

[docstring: adflow.pyADflow.ADFLOW (adflow/pyADflow.py, line 60)]
signature: class ADFLOW(AeroSolver):

Create the ADflow object.

Parameters
----------
comm : MPI intra comm
    The communicator on which to create ADflow. If not given, defaults
    to MPI.COMM_WORLD.
options : dict
    The list of options to use with ADflow. This keyword argument
    is NOT OPTIONAL. It must always be provided. It must contain, at least
    the 'gridFile' entry for the filename of the grid to load
debug : bool
    Set this flag to true when debugging with a symbolic
    debugger. The MExt module deletes the copied .so file when not
    required which causes issues debugging.
dtype : str
    String type for float: 'd' or 'D'. Not needed to be used by user.

[docstring: adflow.pyADflow.ADFLOW.__del__ (adflow/pyADflow.py, line 363)]
signature: def __del__(self):

Clean up allocated memory if necessary

[docstring: adflow.pyADflow.ADFLOW.setMesh (adflow/pyADflow.py, line 380)]
signature: def setMesh(self, mesh):

Set the mesh object to the aero_solver to do geometric deformations

Parameters
----------
mesh : MBMesh or USMesh object
    The mesh object for doing the warping

[docstring: adflow.pyADflow.ADFLOW.getSolverMeshIndices (adflow/pyADflow.py, line 407)]
signature: def getSolverMeshIndices(self):

Get the list of indices to pass to the mesh object for the
volume mesh mapping

[docstring: adflow.pyADflow.ADFLOW.setDisplacements (adflow/pyADflow.py, line 417)]
signature: def setDisplacements(self, aeroProblem, dispFile):

This function allows the user to perform aerodynamic
analysis/optimization while using a fixed set of displacements
computed from a previous structural analysis. Essentially this
allows the jig shape to designed, but performing analysis on
the flying shape.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
   The AP object that the displacements should be applied to.
dispFile : str
   The file contaning the displacements. This file should have
   been obtained from TACS

Notes
-----
The fixed set of displacements do not affect the sensitivities,
since they are fixed and not affected by any DVs.

Also, in the case where the current surface mesh was not used
to generate the displacements file, a nearest neighbor search
is used to apply the displacements.

[docstring: adflow.pyADflow.ADFLOW.addLiftDistribution (adflow/pyADflow.py, line 470)]
signature: def addLiftDistribution(self, nSegments, direction, groupName=None):

Add a lift distribution to the surface output.

Parameters
----------
nSegments : int
    Number of slices to use for the distribution. Typically
    150-250 is sufficient

direction : str {'x', 'y', 'z'}
    The normal of the slice direction. If you have z-axis 'out the wing'
    you would use 'z'

groupName: str
    The family group to use for the lift distribution. Default
    of None corresponds to all wall surfaces.

[docstring: adflow.pyADflow.ADFLOW.addSlices (adflow/pyADflow.py, line 516)]
signature: def addSlices(self, direction, positions, sliceType='relative', groupName=None):

Add parametric slice positions. Slices are taken of the wing
at time addParaSlices() is called and the parametric positions
of the intersections on the surface mesh are stored. On
subsequent output, the position of the slice moves as the mesh
moves/deforms. This effectively tracks the same location on
the wing.

Parameters
----------
direction : str {'x', 'y', 'z'}
    The normal of the slice direction. If you have z-axis 'out the wing'
    you would use 'z'
positions : float or array
    The list of slice positions *along the axis given by direction*.
sliceType : str {'relative', 'absolute'}
    Relative slices are 'sliced' at the beginning and then parametrically
    move as the geometry deforms. As a result, the slice through the
    geometry may not remain planar. An absolute slice is re-sliced for
    every output so is always exactly planar and always at the initial
    position the user indicated.
groupName : str
     The family to use for the slices. Default is None corresponding to all
     wall groups.

[docstring: adflow.pyADflow.ADFLOW.addArbitrarySlices (adflow/pyADflow.py, line 580)]
signature: def addArbitrarySlices(self, normals, points, sliceType='relative', groupName=None, sliceDir=None):

Add slices that vary arbitrarily in space. This is a generalization
of the :meth:`addSlices <.addSlices>` routine, where we have the user specify a list of "normals"
and "points" that define slice planes. Rest of the code is the same.
This way users can add slices that follow the dihedral of a wing for example.

Parameters
----------
normals : 3-d array or ndarray (nSlice, 3)
    The normals of the slice directions. If an array of size 3 is passed,
    we use the same normal for all slices. if an array of multiple normals
    are passed, we use the individual normals for each point. in this case,
    the numbers of points and normals must match.
points : ndarray (nSlice, 3)
    Point coordinates that define a slicing plane along with the normals
sliceDir : ndarray (nSlice, 3)
    If this is provided, only the intersections that is in this direction
    starting from the normal is kept. This is useful if you are slicing a
    closed geometry and only want to keep one side of it. It is similar to
    the functionality provided in :meth:`addCylindricalSlices <.addCylindricalSlices>`.
sliceType : str {'relative', 'absolute'}
    Relative slices are 'sliced' at the beginning and then parametrically
    move as the geometry deforms. As a result, the slice through the
    geometry may not remain planar. An absolute slice is re-sliced for
    every output so is always exactly planar and always at the initial
    position the user indicated.
groupName : str
     The family to use for the slices. Default is None corresponding to all
     wall groups.

[docstring: adflow.pyADflow.ADFLOW.addCylindricalSlices (adflow/pyADflow.py, line 655)]
signature: def addCylindricalSlices(self, pt1, pt2, nSlice=25, sliceBeg=0.0, sliceEnd=360.0, sliceType='relative', groupName=None):

Add cylindrical projection slices. The cylindrical projection axis is defined
from pt1 to pt2. Then we start from the lift direction and rotate around this
axis until we are back at the beginning. The rotation direction follows the
right hand rule; we rotate the plane in the direction of vectors from pt1 to
pt2 crossed with the lift direction. This routine will not work as is if the
cylinder axis is exactly aligned with the lift direction. If that use case is
needed, consider using :meth:`addArbitrarySlices <.addArbitrarySlices>`.

Parameters
----------
pt1 : numpy array, length 3
    beginning point of the vector that defines the rotation axis
pt2 : numpy array, length 3
    end point of the vector that defines the rotation axis
nSlice : int
    number of slices around a 360 degree full rotation.
sliceBeg : float
    beginning of the slices in the rotation direction in degrees
sliceEnd : float
    end of the slices in the rotation direction in degrees
sliceType : str {'relative', 'absolute'}
    Relative slices are 'sliced' at the beginning and then parametrically
    move as the geometry deforms. As a result, the slice through the
    geometry may not remain planar. An absolute slice is re-sliced for
    every output so is always exactly planar and always at the initial
    position the user indicated.
groupName : str
     The family to use for the slices. Default is None corresponding to all
     wall groups.

[docstring: adflow.pyADflow.ADFLOW._preprocessSliceInput (adflow/pyADflow.py, line 761)]
signature: def _preprocessSliceInput(self, sliceType, groupName):

Preprocessing routine that holds some of the duplicated code required for 3 types of slice methods.

[docstring: adflow.pyADflow.ADFLOW.addIntegrationSurface (adflow/pyADflow.py, line 780)]
signature: def addIntegrationSurface(self, fileName, familyName, isInflow=True, coordXfer=None):

Add a specific integration surface for performing massflow-like
computations.

Parameters
----------
fileName : str
   Surface Plot 3D file (may have multiple zones) defining
   integration surface.

familyName : str
   User supplied name to use for this family. It should not
   already be a name that is defined by the surfaces of the
   CGNS file.

isInflow : bool
   Flag to treat momentum forces as if it is an inflow or outflow
   face. Default is True

coordXfer : function
    A callback function that performs a coordinate transformation
    between the original reference frame and any other reference
    frame relevant to the current CFD case. This allows user to apply
    arbitrary modifications to the loaded plot3d surface. The call
    signature is documented in DVGeometry's :meth:`addPointset <pygeo:pygeo.parameterization.DVGeo.DVGeometry.addPointSet>` method.

[docstring: adflow.pyADflow.ADFLOW.addActuatorRegion (adflow/pyADflow.py, line 831)]
signature: def addActuatorRegion(self, fileName, axis1, axis2, familyName, thrust=0.0, torque=0.0, heat=0.0, relaxStart=None, relaxEnd=None, coordXfer=None):

Add an actuator disk zone defined by the supplied closed surface in the
plot3d file "fileName". This surface defines the physical extent of the
region over which to apply the source terms. The plot3d file may be
multi-block but all the surface normals must point outside and no
additional surfaces can be inside. Internally, we find all of the CFD
volume cells that have their center inside this closed surface and
apply the source terms over these cells. This surface is only used with
the original mesh coordinates to mark the internal CFD cells, and we
keep using these cells even if the geometric design and the mesh
coordinates change. For example, the marked cells can lie outside of
the original closed surface after a large design change, but we will
still use the cells that were inside the surface with the baseline
design.

axis1 and axis2 define the vector that we use to determine the
direction of the thrust addition. Internally, we compute a
vector by $axisVec = axis2-axis1$ and then we normalize this
vector. When adding the thrust terms, the direction of the thrust
is obtained by multiplying the thrust magnitude by this vector.

Optionally, the source terms in the actuator zone can be
gradually ramped up as the solution converges. This continuation
approach can be more robust but the users should be careful with
the side effects of partially converged solutions. This behavior
can be controlled by relaxStart and relaxEnd parameters. By
default, the full magnitude of the source terms are added.
relaxStart controls when the continuation starts ramping up.
The value represents the relative convergence in a log10 basis.
So relaxStart = 2 means the source terms will be inactive until
the residual is decreased by a factor of 100 compared to free
stream conditions. The source terms are ramped to the full
magnitude at relaxEnd. E.g., a relaxEnd value of 4 would
result in the full source terms after a relative reduction of
1e4 in the total residuals. If relaxStart is not provided, but
relaxEnd is provided, then the relaxStart is assumed to be 0.
If both are not provided, we do not do ramping and just activate
the full source terms from the beginning. When this continuation
is used, we internally ramp up the magnitude of the source terms
monotonically to prevent oscillations; i.e., decrease in the total
residuals increase the source term magnitudes, but an increase
in the residuals do not reduce the source terms back down.

Parameters
----------
fileName : str
   Surface Plot 3D file (multiblock ascii) defining the closed
   region over which the integration is to be applied.

axis1 : numpy array, length 3
   The physical location of the start of the axis

axis2 : numpy array, length 4
   The physical location of the end of the axis

familyName : str
   The name to be associated with the functions defined on this
   region.

thrust : scalar, float
   The total amount of axial force to apply to this region, in the direction
   of axis1 -> axis2

torque : scalar, float
   The total amount of torque to apply to the region, about the
   specified axis.

heat : scalar, float
    The total amount of head added in the actuator zone with source terms

relaxStart : scalar, float
    The start of the relaxation in terms of
    orders of magnitude of relative convergence

relaxEnd : scalar, float
    The end of the relaxation in terms of
    orders of magnitude of relative convergence

coordXfer : function
    A callback function that performs a coordinate transformation
    between the original reference frame and any other reference
    frame relevant to the current CFD case. This allows user to apply
    arbitrary modifications to the loaded plot3d surface. The call
    signature is documented in DVGeometry's :meth:`addPointset <pygeo:pygeo.parameterization.DVGeo.DVGeometry.addPointSet>` method.

[docstring: adflow.pyADflow.ADFLOW.writeActuatorRegions (adflow/pyADflow.py, line 975)]
signature: def writeActuatorRegions(self, fileName, outputDir=None):

Debug method that writes the cells included in actuator regions
to a tecplot file. This routine should be called on all of the
procs in self.comm. The output can then be used to verify that
the actuator zones are defined correctly.

Parameters
----------
fileName : str
    Name of the output file

outputDir : str
    output directory. If not provided, defaults to the output
    directory defined with the aero_options

[docstring: adflow.pyADflow.ADFLOW.addUserFunction (adflow/pyADflow.py, line 1005)]
signature: def addUserFunction(self, funcName, functions, callBack):

Add a new function to ADflow by combining existing functions in a
user-supplied way. The allows the user to define a function
such as L/D while only requiring a single adjoint solution.

Parameters
----------
funcName : str
    The name of user-supplied function
functions : list of strings
    The exisitng function strings which are the input to the
    callBack function
callBack : python function handle
    The user supplied function that will produce the user function.
    This routine must be complex-step safe for the purpose of
    computing sensitivities.

Examples
--------
[code block removed]

[docstring: adflow.pyADflow.ADFLOW.addFunction (adflow/pyADflow.py, line 1048)]
signature: def addFunction(self, funcName, groupName, name=None):

Add a "new" function to ADflow by restricting the integration of an
existing ADflow function by a section of the mesh defined by
'groupName'. The function will be named 'funcName_groupName'
provided that the 'name' keyword argument is not given. It is
is, the function will be use that name. If necessary, this
routine may be used to "change the name" of a function. For
example,

>>> addFunction("cd", None, "super_cd")

will add a function that is the same as 'cd', but called
'super_cd'.

Parameters
----------
funcName : str or list
    The name of the built-in adflow function
groupName : str or list
    The family or group of families to use for the function
Name : str or list
    An overwrite name.

Returns
-------
names : list
   The names if the functions that were added

[docstring: adflow.pyADflow.ADFLOW.addFunctions (adflow/pyADflow.py, line 1081)]
signature: def addFunctions(self, funcNames, groupNames, names=None):

Add a series of new functions to ADflow. This is a vector version of
the addFunction() routine. See that routine for more documentation.

[docstring: adflow.pyADflow.ADFLOW.setRotationRate (adflow/pyADflow.py, line 1122)]
signature: def setRotationRate(self, rotCenter, rotRate, cgnsBlocks=None):

Set the rotational rate for the grid:

rotCenter: 3-vectorThe center of rotation for steady motion
rotRate: 3-vector or aeroProblem: If it is a 3-vector, take
the rotations to about x-y-z, if it is an aeroProblem with
p,q,r, defined, use that to compute rotations.  cgnsBlocks:
The list of blocks to set. NOTE: This must be in 1-based ordering!

[docstring: adflow.pyADflow.ADFLOW.checkPartitioning (adflow/pyADflow.py, line 1161)]
signature: def checkPartitioning(self, nprocs):

This function determines the potential load balancing for
nprocs. The intent is this function can be run in serial
to determine the best number of procs for load balancing. The
grid is never actually loaded so this function can be run with
VERY large grids without issue.

Parameters
----------
nProcs : int
    The number of procs check partitioning on

Returns
-------
loadInbalance : float
    The fraction of inbalance for cells. 0 is good. 1.0 is really bad
faceInbalance : float
    The fraction of inbalance for faces. This gives an idea of
    communication code. 0 is god. 1.0 is really bad.

[docstring: adflow.pyADflow.ADFLOW.__call__ (adflow/pyADflow.py, line 1185)]
signature: def __call__(self, aeroProblem, **kwargs):

Common routine for solving the problem specified in
aeroProblem.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The complete description of the problem to solve
mdCallBack : python function
    Call back for doing unsteady aeroelastic. Currently
    not supported.
writeSolution : bool
    Flag to override any solution writing parameters. This
    is used in a multidisciplinary environment when the outer
    solver can suppress all I/O during intermediate solves.

[docstring: adflow.pyADflow.ADFLOW._solverunsteady (adflow/pyADflow.py, line 1351)]
signature: def _solverunsteady(self, surfaceMeshCallback=None, volumeMeshCallback=None):

This routine is intended for time accurate simulation, including
- Unsteady problem with (possibly) prescribed mesh motion
- Unsteady problem with warping mesh
- Unsteady problem with rigidly translating/rotating mesh (N/A yet)
The latter two require ALE.

Parameters
----------
surfaceMeshCallback : Python function handle
    Computes new surface coordinates for mesh warping

volumeMeshCallback : Python function handle
    Computes new volume coordinates for mesh moving

[docstring: adflow.pyADflow.ADFLOW.getConvergenceHistory (adflow/pyADflow.py, line 1404)]
signature: def getConvergenceHistory(self, workUnitTime=None):

Retrieve the convergence history from the fortran level.

This information is printed to the terminal during a run.
It is iterTot, IterType, CFL, Step, Linear Res, and CPU time (if added as a monitor variable)
and the data for each monitor variable.

Parameters
----------
workUnitTime : float
    The scaling factor specific to the processor.
    If provided and CPU time is a monitor variable (`showcpu` is true), the work units
    (a processor independent time unit) ~will be added to the returned dict too.

Returns
-------
convergeDict : dict
    A dictionary of arrays and lists. The keys are the data types.
    The indices of the arrays are the major iteration numbers.

Examples
--------
>>> CFDsolver(ap)
>>> CFDsolver.evalFunctions(ap1, funcs, ["cl", "cd"])
>>> hist = CFDSolver.getConvergenceHistory()
>>> if MPI.COMM_WORLD.rank == 0:
>>>     with open(os.path.join(output_dir, "convergence_history.pkl"), "wb") as f:
>>>         pickle.dump(hist, f)

[docstring: adflow.pyADflow.ADFLOW._trimHistoryData (adflow/pyADflow.py, line 1495)]
signature: def _trimHistoryData(self, data_array):

Trim the convergence history data to the number of iterations actually run.
and remove the extra dimensions if only one time spectral instance was used.

[docstring: adflow.pyADflow.ADFLOW.advanceTimeStepCounter (adflow/pyADflow.py, line 1514)]
signature: def advanceTimeStepCounter(self):

Advance one unit of timestep and physical time.

[docstring: adflow.pyADflow.ADFLOW.solveTimeStep (adflow/pyADflow.py, line 1526)]
signature: def solveTimeStep(self):

Solve the current time step, and write solutions if necessary

[docstring: adflow.pyADflow.ADFLOW.evalFunctions (adflow/pyADflow.py, line 1536)]
signature: def evalFunctions(self, aeroProblem, funcs, evalFuncs=None, ignoreMissing=False):

Evaluate the desired functions given in iterable object,
'evalFuncs' and add them to the dictionary 'funcs'. The keys
in the funcs dictionary will be have an ``<ap.name>_`` prepended to
them.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The aerodynamic problem to to get the solution for

funcs : dict
    Dictionary into which the functions are saved.

evalFuncs : iterable object containing strings
  If not None, use these functions to evaluate.

ignoreMissing : bool
    Flag to suppress checking for a valid function. Please use
    this option with caution.

Examples
--------
>>> funcs = {}
>>> CFDsolver(ap)
>>> CFDsolver.evalFunctions(ap1, funcs, ["cl", "cd"])
>>> funcs
>>> # Result will look like (if aeroProblem, ap1, has name of 'wing'):
>>> # {'wing_cl':0.501, 'wing_cd':0.02750}

[docstring: adflow.pyADflow.ADFLOW.evalFunctionsSens (adflow/pyADflow.py, line 1673)]
signature: def evalFunctionsSens(self, aeroProblem, funcsSens, evalFuncs=None):

Evaluate the sensitivity of the desired functions given in
iterable object, 'evalFuncs' and add them to the dictionary
'funcSens'. The keys in the 'funcsSens' dictionary will be have an
``<ap.name>_`` prepended to them.

Parameters
----------
funcSens : dict
    Dictionary into which the function derivatives are saved.

evalFuncs : iterable object containing strings
    The additional functions the user wants returned that are
    not already defined in the aeroProblem

Examples
--------
>>> funcSens = {}
>>> CFDsolver.evalFunctionsSens(ap1, funcSens, ["cl", "cd"])

[docstring: adflow.pyADflow.ADFLOW.propagateUncertainty (adflow/pyADflow.py, line 1784)]
signature: def propagateUncertainty(self, aeroProblem, evalFuncs=None, UQDict=None):

Use the first order second moment method to predict output uncertainties for the current solution.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The aerodynamic problem to solve

evalFuncs : iterable object containing strings
    The functions the user wants the uncertainty of

UQDict : dict
    Dictionary containing the mean and std dev. of the input parameters that are providing the uncertain input.

[docstring: adflow.pyADflow.ADFLOW.solveCL (adflow/pyADflow.py, line 1847)]
signature: def solveCL(self, aeroProblem, CLStar, alpha0=None, CLalphaGuess=None, delta=0.5, tol=0.001, autoReset=False, maxIter=20, relaxCLa=1.0, relaxAlpha=1.0, L2ConvRel=None, stopOnStall=False, writeSolution=False, workUnitTime=None, updateCutoff=1e-16):

This is a simple secant method search for solving for a
fixed CL. This really should only be used to determine the
starting alpha for a lift constraint in an optimization.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The aerodynamic problem to solve
CLStar : float
    The desired target CL
alpha0 : angle (deg)
    Initial guess for secant search (deg). If None, use the
    value in the aeroProblem
CLalphaGuess : float or None
    The user can provide an estimate for the lift curve slope
    in order to accelerate convergence. If the user supply a
    value to this option, it will not use the delta value anymore
    to select the angle of attack of the second run. The value
    should be in 1/deg.
delta : angle (deg)
    Initial step direction for secant search
tol : float
    Desired tolerance for CL
autoReset : bool
    Flag to reset flow between solves. The Euler NK method has
    issues when only the alpha is changed (Martois effect we
    think). This will reset the flow after each solve which
    solves this problem. Not necessary (or desired) when using
    the RK solver. The useCorrection option is the preferred
    way of addressing this issue with the NK/ANK methods.
    If solver still struggles after restarts with the correction,
    this option can be used.
maxIter : int
    Maximum number of secant solver iterations.
relaxCLa : float
    Relaxation factor for the CLalpha update. Value of 1.0
    will give the standard secant solver. A lower value will
    damp the update to the CL alpha. Useful when the CL output
    is expected to be noisy.
relaxAlpha : float
    Relaxation factor for the alpha update. Value of 1.0
    will give the standard secant solver. A lower value will
    damp the alpha update. Useful to prevent large changes to
    alpha.
L2ConvRel : float or list or None
    Temporary relative L2 convergence for each iteration of the
    CL solver. If the option is set to None, we don't modify the
    L2ConvergenceRel option. If a float is provided, we use this
    value as the target relative L2 convergence for each iteration.
    If a list of floats is provided, we iterate over the values
    and set the relative L2 convergence target separately for
    each iteration. If the list length is less than the maximum
    number of iterations we can perform, we keep using the last
    value of the list until we run out of iterations.
stopOnStall : bool
    Flag to determine if we want to stop early if the solver
    fails to achieve the relative or total L2 convergence. This
    is useful when the solver is expected to converge to the target
    L2 tolerances at each call.
writeSolution : bool
    Flag to enable a call to self.writeSolution as the CL solver
    is finished.
workUnitTime : float or None
    Optional parameter that will be passed to getConvergenceHistory
    after each adflow call.
updateCutoff : float
    Required change in alpha to trigger the clalpha update with the
    Secant method. If the change in alpha is smaller than this option
    we don't even bother changing clalpha and keep using the clalpha
    value from the last iteration. This prevents clalpha from getting
    bad updates due to noisy cl outputs that result from small alpha
    changes.

Returns
-------
resultsDict : dictionary
    Dictionary that contains various results from the cl solve. The
    dictionary contains the following data:

    converged : bool
        Flag indicating cl solver convergence. True means both the
        CL solver target tolerance AND the overall target L2 convergence
        is achieved. False means either one or both of the tolerances
        are not reached.
    iterations : int
        Number of iterations ran.
    l2convergence : float
        Final relative L2 convergence of the solver w.r.t. free
        stream residual. Useful to check overall CFD convergence.
    alpha : float
        Final angle of attack value
    cl : float
        Final CL value.
    clstar : float
        The original target CL. returned for convenience.
    error : float
        Error in cl value.
    clalpha : float
        Estimate to clalpha used in the last solver iteration
    time : float
        Total time the solver needed, in seconds
    history : list
        List of solver convergence histories. Each entry
        in the list contains the convergence history of the
        solver from each CL Solve iteration. The history
        is returned using the "getConvergenceHistory" method.

[docstring: adflow.pyADflow.ADFLOW.solveTrimCL (adflow/pyADflow.py, line 2236)]
signature: def solveTrimCL(self, aeroProblem, trimFunc, trimDV, dvIndex, CLStar, trimStar=0.0, alpha0=None, trim0=None, da=0.001, deta=0.01, tol=0.0001, nIter=10, Jac0=None, liftFunc='cl'):

Solve the trim-Cl problem using a Broyden method.

Parameters
----------
ASProblem : ASProblem instance
    The aerostructural problem to be solved
trimFunc : str
    Solution variable to use for trim. Usually 'cmy' or 'cmz'
trimDV : str
    Dame of DVGeo design variable to control trim
dvIndex : int
    Index of the trimDV function to use for trim
CLStar : float
     Desired CL value
trimStar : float
    Desired trimFunc value
alpha0 : float or None
    Starting alpha. If None, use what is in the aeroProblem
trim0 : float or None
    Starting trim value. If None, use what is in the DVGeo object
da : float
    Initial alpha step for Jacobian
deta : float
    Initial  stet in the 'eta' or trim dv function
tol : float
    Tolerance for trimCL solve solution
nIter : int
    Maximum number of iterations.
Jac0 : 2x2 numpy array
    Initial guess for the trim-cl Jacobian. Usually obtained
    from a previous analysis and saves two function
    evaluations to produce the initial Jacobian.
liftFunc : str
    Solution variable to use for lift. Usually 'cl' or a
    custom function created from cl.

[docstring: adflow.pyADflow.ADFLOW.solveTargetFuncs (adflow/pyADflow.py, line 2369)]
signature: def solveTargetFuncs(self, aeroProblem, funcDict, tol=0.0001, nIter=10, Jac0=None):

Solve the an arbitrary set of function-dv sets using a Broyden method.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The aerodynamic problem to be solved
funcDict : dict
    Dictionary of function DV pairs to solve:
    {'func':{'dv':str, 'dvIdx':idx,'target':val,'initVal':val,'initStep':val}}
    func : Name of function that is being solved for
    dv : design variable that has dominant control of this function value
    dvIdx : index into dv array if dv is not scalar
    target : target function value
    initVal : initial design variable value
    initStep : initial step for this dv in when generating finite difference starting jacobian
tol : float
    Tolerance for the L2 norm of function error from target values
nIter : int
    Maximum number of iterations.
Jac0 : nxn numpy array
    Initial guess for the func-dv Jacobian. Usually obtained
    from a previous analysis and saves n function
    evaluations to produce the initial Jacobian.

[docstring: adflow.pyADflow.ADFLOW.solveSep (adflow/pyADflow.py, line 2516)]
signature: def solveSep(self, aeroProblem, sepStar, nIter=10, alpha0=None, delta=0.1, tol=0.001, expansionRatio=1.2, sepName=None):

This is a safe-guarded secant search method to determine
the alpha that yields a specified value of the separation
sensor. Since this function is highly nonlinear we use a
linear search to get the bounding range first.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The aerodynamic problem to solve
sepStar : float
    The desired target separation sensor value
nIter : int
    Maximum number of iterations
alpha0 : angle (deg) or None
    Initial guess. If none, use what is in aeroProblem.
delta : angle (deg)
    Initial step. Only the magnitude is significant
tol : float
    Desired tolerance for sepSensor

sepName : str or None
    User supplied function to use for sep sensor. May be a
    user-added group function.

Returns
-------
None, but the correct alpha is stored in the aeroProblem

[docstring: adflow.pyADflow.ADFLOW.writeSolution (adflow/pyADflow.py, line 2664)]
signature: def writeSolution(self, outputDir=None, baseName=None, number=None, writeSlices=True, writeLift=True):

This is a generic shell function that potentially writes
the various output files. The intent is that the user or
calling program can call this file and ADflow write all the
files that the user has defined. It is recommended that this
function is used along with the associated logical flags in
the options to determine the desired writing procedure

Parameters
----------
outputDir : str
    Use the supplied output directory
baseName : str
    Use this supplied string for the base filename. Typically only used from an external solver.
number : int
    Use the user supplied number to index solution. Again, only typically used from an external solver.
writeSlices : bool
    Flag to determine if the slice files are written, if we have any slices added.
writeLift : bool
    Flag to determine if the lift files are written, if we have any lift distributions added.

[docstring: adflow.pyADflow.ADFLOW.writeMeshFile (adflow/pyADflow.py, line 2741)]
signature: def writeMeshFile(self, fileName):

Write the current mesh to a CGNS file. This call isn't used
normally since the volume solution usually contains the grid

Parameters
----------
fileName : str
    Name of the mesh file

[docstring: adflow.pyADflow.ADFLOW.writeVolumeSolutionFile (adflow/pyADflow.py, line 2769)]
signature: def writeVolumeSolutionFile(self, fileName, writeGrid=True):

Write the current state of the volume flow solution to a CGNS
file. This is a lower level routine; Normally one should call
``writeSolution()``.

Parameters
----------
fileName : str
    Name of the file. Should have .cgns extension.
writeGrid : bool
    Flag specifying whether the grid should be included or if
    links should be used. Always writing the grid is
    recommended even in cases when it is not strictly necessary.
    Note that if ``writeGrid = False`` the volume files do not contain
    any grid coordinates rendering the file useless if a separate
    grid file was written out and is linked to it.

[docstring: adflow.pyADflow.ADFLOW.writeSurfaceSolutionFile (adflow/pyADflow.py, line 2805)]
signature: def writeSurfaceSolutionFile(self, fileName):

Write the current state of the surface flow solution to a CGNS file.
Keyword arguments:

Parameters
----------
fileName : str
    Name of the file. Should have .cgns extension.

[docstring: adflow.pyADflow.ADFLOW.writeSurfaceSolutionFileTecplot (adflow/pyADflow.py, line 2830)]
signature: def writeSurfaceSolutionFileTecplot(self, fileName):

Write the current state of the surface flow solution to a teclot file.

Parameters
----------
fileName : str
    Name of the file. Should have .plt extension.

[docstring: adflow.pyADflow.ADFLOW.writeLiftDistributionFile (adflow/pyADflow.py, line 2848)]
signature: def writeLiftDistributionFile(self, fileName):

Evaluate and write the lift distibution to a tecplot file.

Parameters
----------
fileName : str
    File of lift distribution. Should have .dat extension.

[docstring: adflow.pyADflow.ADFLOW.writeSlicesFile (adflow/pyADflow.py, line 2865)]
signature: def writeSlicesFile(self, fileName):

Evaluate and write the defined slice information to a
tecplot file.

Parameters
----------
fileName : str
    Slice file. Should have .dat extension.

[docstring: adflow.pyADflow.ADFLOW.writeForceFile (adflow/pyADflow.py, line 2884)]
signature: def writeForceFile(self, fileName, TS=0, groupName=None, cfdForcePts=None):

This function collects all the forces and locations and
writes them to a file with each line having: X Y Z Fx Fy Fz.
This can then be used to set a set of structural loads in TACS
for structural only optimization

Like the getForces() routine, an external set of forces may be
passed in on which to evaluate the forces. This is only
typically used in an aerostructural case.

[docstring: adflow.pyADflow.ADFLOW.writeSurfaceSensitivity (adflow/pyADflow.py, line 2962)]
signature: def writeSurfaceSensitivity(self, fileName, func, groupName=None):

Write a tecplot file of the surface sensitivity. It is up to the use
to make sure the adjoint already computed before calling this
function.

Parameters
----------
fileName : str
   String for output filename. Should end in .dat for tecplot.
func : str
   ADFlow objective string for the objective to write.
groupName : str
   Family group to use. Default to all walls if not given (None)

[docstring: adflow.pyADflow.ADFLOW.resetAdjoint (adflow/pyADflow.py, line 3059)]
signature: def resetAdjoint(self, obj):

Reset an adjoint 'obj' that is stored in the current
aeroProblem. If the adjoint does not yet exist, nothing is done

Parameters
----------
obj : str
    String identifing the objective.

[docstring: adflow.pyADflow.ADFLOW.resetFlow (adflow/pyADflow.py, line 3072)]
signature: def resetFlow(self, aeroProblem, releaseAdjointMemory=True):

Reset the flow after a failure or for a complex step
derivative operation.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The aeroproblem with the flow information we would like
    to reset the flow to.

[docstring: adflow.pyADflow.ADFLOW.resetANKCFL (adflow/pyADflow.py, line 3113)]
signature: def resetANKCFL(self, aeroProblem):

Resets the ANK CFL of the aeroProblem to the value set by "ANKCFL0" option.
During the first ANK iteration that follows, this will be overwritten
by the ANK solver itself with the CFL Min logic based on relative
convergence. This is useful if keeping a really high ANK CFL is not desired.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The aeroproblem whose ANK CFL will be reset.

[docstring: adflow.pyADflow.ADFLOW.getSolution (adflow/pyADflow.py, line 3127)]
signature: def getSolution(self, groupName=None):

Retrieve the basic solution variables from the solver. This will
return all variables defined in basicCostFunctions for the
specified group. This is a lower level function than
evalFunctions() which should be used for optimization.

Parameters
----------
groupName : str
    The family group on which to evaluate the functions.

[docstring: adflow.pyADflow.ADFLOW.getPointSetName (adflow/pyADflow.py, line 3201)]
signature: def getPointSetName(self, apName):

Take the apName and return the mangled point set name.

[docstring: adflow.pyADflow.ADFLOW.setSurfaceCoordinates (adflow/pyADflow.py, line 3208)]
signature: def setSurfaceCoordinates(self, coordinates, groupName=None):

Set the updated surface coordinates for a particular group.

Parameters
----------
coordinates : numpy array
    Numpy array of size Nx3, where N is the number of coordinates on this processor.
    This array must have the same shape as the array obtained with getSurfaceCoordinates()

groupName : str
    Name of family or group of families for which to return coordinates for.

[docstring: adflow.pyADflow.ADFLOW.setAeroProblem (adflow/pyADflow.py, line 3240)]
signature: def setAeroProblem(self, aeroProblem, releaseAdjointMemory=True):

Set the supplied aeroProblem to be used in ADflow.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The supplied aeroproblem to be set.
releaseAdjointMemory : bool, optional
    Flag to release the adjoint memory when setting a new aeroproblem, by default True

[docstring: adflow.pyADflow.ADFLOW._setAeroProblemData (adflow/pyADflow.py, line 3438)]
signature: def _setAeroProblemData(self, aeroProblem, firstCall=False):

After an aeroProblem has been associated with self.curAP, set
all the updated information in ADflow.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The current aeroProblem object.
firstCall : bool, optional
    Flag that signifies this is being called for the first time, by default False

[docstring: adflow.pyADflow.ADFLOW.getForces (adflow/pyADflow.py, line 3723)]
signature: def getForces(self, groupName=None, TS=0):

Return the forces on this processor on the families defined by groupName.

Parameters
----------
groupName : str
    Group identifier to get only forces cooresponding to the
    desired group. The group must be a family or a user-supplied
    group of families. The default is None which corresponds to
    all wall-type surfaces.

TS : int
    Spectral instance for which to get the forces

Returns
-------
forces : array (N,3)
    Forces (or tractions depending on that forceAsTractions
    options) on this processor. Note that N may be 0, and an
    empty array of shape (0, 3) can be returned.

[docstring: adflow.pyADflow.ADFLOW.getHeatFluxes (adflow/pyADflow.py, line 3755)]
signature: def getHeatFluxes(self, groupName=None, TS=0):

Return the heat fluxes for isothermal walls on the families
defined by group name on this processor.

Parameters
----------
groupName : str
    Group identifier to get only heat fluxes cooresponding to
    the desired group. The group must be a family or a
    user-supplied group of families. The default is None which
    corresponds to all wall-type surfaces.

TS : int
    Spectral instance for which to get the fluxes.

Returns
-------
heatFluxes : array (N)
    HeatFluxes on this processor. Note that N may be 0, and an
    empty array of shape (0) can be returned.

[docstring: adflow.pyADflow.ADFLOW.setWallTemperature (adflow/pyADflow.py, line 3793)]
signature: def setWallTemperature(self, temperature, groupName=None, TS=0):

Set the temperature of the isothermal walls.

Parameters
----------
temperature : numpy array

    Dimensional temperature to set for wall. This size must
    correpsond to the size of the heat flux obtained using the
    same groupName.

groupName : str

    Group identifier to set only temperatures corresponding to
    the desired group. The group must be a family or a
    user-supplied group of families. The default is None which
    corresponds to all wall-type surfaces.

TS : int
    Time spectral instance to set.

[docstring: adflow.pyADflow.ADFLOW.setTargetCp (adflow/pyADflow.py, line 3827)]
signature: def setTargetCp(self, CpTargets, groupName=None, TS=0):

Set the CpTarget distribution for am inverse design problem.

Parameters
----------
CpSurf :  numpy array

    Array of CP targets to set for the surface. This size must
    correpsond to the size of the surface obtained using the
    same groupName.

groupName : str

    Group identifier to set only CPtargets corresponding to
    the desired group. The group must be a family or a
    user-supplied group of families. The default is None which
    corresponds to all wall-type surfaces.

TS : int
    Time spectral instance to set.

[docstring: adflow.pyADflow.ADFLOW.getSurfacePoints (adflow/pyADflow.py, line 3862)]
signature: def getSurfacePoints(self, groupName=None, includeZipper=True, TS=0):

Return the coordinates for the surfaces defined by groupName.

Parameters
----------
groupName : str
    Group identifier to get only coordinates cooresponding to
    the desired group. The group must be a family or a
    user-supplied group of families. The default is None which
    corresponds to all wall-type surfaces.

TS : int
    The time spectral instance to use for the forces.

[docstring: adflow.pyADflow.ADFLOW.getSurfaceConnectivity (adflow/pyADflow.py, line 3895)]
signature: def getSurfaceConnectivity(self, groupName=None, includeZipper=True, includeCGNS=False):

Return the connectivity dinates at which the forces (or tractions) are
defined. This is the complement of getForces() which returns
the forces at the locations returned in this routine.

Parameters
----------
groupName : str
    Group identifier to get only forces cooresponding to the
    desired group. The group must be a family or a user-supplied
    group of families. The default is None which corresponds to
    all wall-type surfaces.

includeCGNS : bool
    Whether or not this function should return the indices of the CGNS blocks
    that each face patch belongs to. Zipper mesh patches will have cgnsBlockID = -1.

[docstring: adflow.pyADflow.ADFLOW._expandGroupNames (adflow/pyADflow.py, line 3943)]
signature: def _expandGroupNames(self, groupNames):

Take a list of family (group) names and return a 2D array of the
fortran group numbers of the following form:

[ 2 | y y x x x ]
[ 1 | y x x x x ]
[ 5 | y y y y y ]

The first column is the number of significant family entries.
 The 'y' variables are the actual group numbers and the 'x'
 values are irrelevant.

[docstring: adflow.pyADflow.ADFLOW.globalNKPreCon (adflow/pyADflow.py, line 3968)]
signature: def globalNKPreCon(self, inVec, outVec):

This function is ONLY used as a preconditioner to the
global Aero-Structural system. This computes outVec =
M^(-1)*inVec where M^(-1) is the approximate inverse
application of the preconditing matrix.

Parameters
----------
inVec : array
    inVec must be size self.getStateSize()

Returns
-------
outVec : array
    Preconditioned vector

[docstring: adflow.pyADflow.ADFLOW.globalAdjointPreCon (adflow/pyADflow.py, line 3986)]
signature: def globalAdjointPreCon(self, inVec, outVec):

This function is ONLY used as a preconditioner to the
global Aero-Structural ADJOINT system. This computes outVec =
M^(-1)*inVec where M^(-1) is the approximate inverse
application of the preconditing matrix.

Parameters
----------
inVec : array
    inVec must be size self.getAdjointStateSize()

Returns
-------
outVec : array
    Preconditioned vector

[docstring: adflow.pyADflow.ADFLOW._addAeroDV (adflow/pyADflow.py, line 4004)]
signature: def _addAeroDV(self, dv):

Add a single design variable that ADflow knows about.

Parameters
----------
dv : str
    dv name. Must be in the self.possibleAeroDVs list

[docstring: adflow.pyADflow.ADFLOW._setupAdjoint (adflow/pyADflow.py, line 4023)]
signature: def _setupAdjoint(self, reform=False):

Setup the data structures required to solve the adjoint problem

[docstring: adflow.pyADflow.ADFLOW.releaseAdjointMemory (adflow/pyADflow.py, line 4044)]
signature: def releaseAdjointMemory(self):

Release the PETSc Memory that have been allocated

[docstring: adflow.pyADflow.ADFLOW._processAeroDerivatives (adflow/pyADflow.py, line 4123)]
signature: def _processAeroDerivatives(self, dIda, dIdBC):

This internal furncion is used to convert the raw array ouput from
the matrix-free product bwd routine into the required
dictionary format.

[docstring: adflow.pyADflow.ADFLOW._setAeroDVs (adflow/pyADflow.py, line 4195)]
signature: def _setAeroDVs(self):

Do everything that is required to deal with aerodynamic
design variables in ADflow

[docstring: adflow.pyADflow.ADFLOW.solveAdjointForRHS (adflow/pyADflow.py, line 4222)]
signature: def solveAdjointForRHS(self, inVec, relTol=None):

Solve the adjoint system with an arbitary RHS vector.

Parameters
----------
inVec : numpy array
    Array of size w

Returns
-------
outVec : numpy array
    Solution vector of size w

[docstring: adflow.pyADflow.ADFLOW.solveDirectForRHS (adflow/pyADflow.py, line 4242)]
signature: def solveDirectForRHS(self, inVec, relTol=None):

Solve the direct system with an arbitary RHS vector.

Parameters
----------
inVec : numpy array
    Array of size w

Returns
-------
outVec : numpy array
    Solution vector of size w

[docstring: adflow.pyADflow.ADFLOW.saveAdjointMatrix (adflow/pyADflow.py, line 4262)]
signature: def saveAdjointMatrix(self, baseFileName):

Save the adjoint matrix to a binary petsc file for
possible future external testing

Parameters
----------
basefileName : str
    Filename to use. The Adjoint matrix, PC matrix(if it exists)
    and RHS  will be written

[docstring: adflow.pyADflow.ADFLOW.computeStabilityParameters (adflow/pyADflow.py, line 4288)]
signature: def computeStabilityParameters(self):

Run the stability derivative driver to compute the stability parameters
from the time spectral solution

[docstring: adflow.pyADflow.ADFLOW.updateGeometryInfo (adflow/pyADflow.py, line 4295)]
signature: def updateGeometryInfo(self, warpMesh=True):

Update the ADflow internal geometry info.

[docstring: adflow.pyADflow.ADFLOW._oversetCutCallback (adflow/pyADflow.py, line 4370)]
signature: def _oversetCutCallback(self, flag):

This routine goes through the explicit callback routine provided by the user
and modifies the flag array in place. The most common use case for this is to
blank out the cells on the wrong side of the symmetry plane.

Parameters
----------
flag : ndarray
    Array that is used as a mask to select the explicitly blanked cells.
    This is modified in place.

[docstring: adflow.pyADflow.ADFLOW._initializeExplicitSurfaceCallback (adflow/pyADflow.py, line 4388)]
signature: def _initializeExplicitSurfaceCallback(self):

Routine that loads the external surfaces provided by the user for explicit blanking.
We can do this just once because there may be subsequent calls with the same surfaces.

[docstring: adflow.pyADflow.ADFLOW._oversetExplicitSurfaceCallback (adflow/pyADflow.py, line 4428)]
signature: def _oversetExplicitSurfaceCallback(self, flag):

This routine runs the explicit surface callback algorithm if user adds
surfaces that define the boundaries of the compute domain. This approach
will work more robustly than the automated flooding algorithm for complex
grids.

Parameters
----------
flag : ndarray
    Array that is used as a mask to select the explicitly blanked cells.
    This is modified in place.

[docstring: adflow.pyADflow.ADFLOW.getAdjointResNorms (adflow/pyADflow.py, line 4481)]
signature: def getAdjointResNorms(self):

Return the following adjoint residual norms:
initRes Norm: Norm the adjoint RHS
startRes Norm: Norm at the start of adjoint call (with possible non-zero restart)
finalCFD Norm: Norm at the end of adjoint solve

[docstring: adflow.pyADflow.ADFLOW.getResNorms (adflow/pyADflow.py, line 4495)]
signature: def getResNorms(self):

Return the initial, starting and final Res Norms. Typically
used by an external solver.

[docstring: adflow.pyADflow.ADFLOW.setResNorms (adflow/pyADflow.py, line 4505)]
signature: def setResNorms(self, initNorm=None, startNorm=None, finalNorm=None):

Set one of these norms if not None. Typlically used by an
external solver

[docstring: adflow.pyADflow.ADFLOW._prescribedTSMotion (adflow/pyADflow.py, line 4516)]
signature: def _prescribedTSMotion(self):

Determine if we have prescribed motion timespectral analysis

[docstring: adflow.pyADflow.ADFLOW._isAeroObjective (adflow/pyADflow.py, line 4532)]
signature: def _isAeroObjective(self, objective):

This function takes in an external objective string and determines
if the string is a valid function in ADflow. The function returns
a boolean.

Parameters
----------
objective: string
    The objective to be tested.

[docstring: adflow.pyADflow.ADFLOW.computeJacobianVectorProductFwd (adflow/pyADflow.py, line 4557)]
signature: def computeJacobianVectorProductFwd(self, xDvDot=None, xSDot=None, xVDot=None, wDot=None, residualDeriv=False, funcDeriv=False, fDeriv=False, groupName=None, mode='AD', h=None, evalFuncs=None):

This the main python gateway for producing forward mode jacobian
vector products. It is not generally called by the user by
rather internally or from another solver. A DVGeo object and a
mesh object must both be set for this routine.

Parameters
----------
xDvDot : dict
    Perturbation on the geometric design variables defined in DVGeo.
xSDot : numpy array
    Perturbation on the surface
xVDot : numpy array
    Perturbation on the volume
wDot : numpy array
    Perturbation the state variables
residualDeriv : bool
    Flag specifiying if the residualDerivative (dwDot) should be returned
funcDeriv : bool
    Flag specifiying if the derviative of the cost functions
    (as defined in the current aeroproblem) should be returned.
fderiv : bool
    Flag specifiying if the derviative of the surface forces (tractions)
    should be returned
groupName : str
    Optional group name to use for evaluating functions. Defaults to all
    surfaces.
mode : str ["AD", "FD", or "CS"]
    Specifies how the jacobian vector products will be computed.
h : float
    Step sized used when the mode is "FD" or "CS

Returns
-------
dwdot, funcsdot, fDot : array, dict, array
    One or more of the these are return depending on the ``*Deriv`` flags

[docstring: adflow.pyADflow.ADFLOW.computeJacobianVectorProductBwd (adflow/pyADflow.py, line 4814)]
signature: def computeJacobianVectorProductBwd(self, resBar=None, funcsBar=None, fBar=None, wDeriv=None, xVDeriv=None, xSDeriv=None, xDvDeriv=None, xDvDerivAero=None):

This the main python gateway for producing reverse mode jacobian
vector products. It is not generally called by the user by
rather internally or from another solver. A mesh object must
be present for the ``xSDeriv=True`` flag and a mesh and DVGeo
object must be present for ``xDvDeriv=True`` flag. Note that more
than one of the specified return flags may be spcified. If
more than one return is specified, the order of return is :
``(wDeriv, xVDeriv, XsDeriv, xDvDeriv, dXdvDerivAero)``.

Parameters
----------
resBar : numpy array
    Seed for the residuals (dwb in adflow)
funcsBar : dict
    Dictionary of functions with reverse seeds. Only nonzero seeds
    need to be provided. All other seeds will be taken as zero.
fBar : numpy array
    Seed for the forces (or tractions depending on the option value) to use
    in reverse mode.

wDeriv : bool
    Flag specifiying if the state (w) derivative (wb) should be returned
xVDeriv : bool
    Flag specifiying if the volume node (xV) derivative should be returned
xSDeriv : bool
    Flag specifiying if the surface node (xS) derivative should be returned.
xDvDeriv : bool
    Flag specifiying if the design variable (xDv) derviatives should
    be returned. This will include both geometric *and* aerodynamic derivatives
xDvDerivAero : bool
    Flag to return *just* the aerodynamic derivatives. If this is True and
    xDvDeriv is False,*just* the aerodynamic derivatives are returned.

Returns
-------
wbar, xvbar, xsbar, xdvbar, xdvaerobar : array, array, array, dict, dict
    One or more of these are returned depending on the ``*Deriv`` flags provided.

[docstring: adflow.pyADflow.ADFLOW.computeJacobianVectorProductBwdFast (adflow/pyADflow.py, line 5023)]
signature: def computeJacobianVectorProductBwdFast(self, resBar=None):

This fast routine computes only the derivatives of the residuals with respect to the states.
This is the operator used for the matrix-free solution of the adjoint system.

Parameters
----------
resBar : numpy array
    Seed for the residuals (dwb in adflow)

Returns
-------
wbar: array
    state derivative seeds

[docstring: adflow.pyADflow.ADFLOW.mapVector (adflow/pyADflow.py, line 5045)]
signature: def mapVector(self, vec1, groupName1, groupName2, vec2=None, includeZipper=True):

This is the main workhorse routine of everything that deals with
families in ADflow. The purpose of this routine is to convert a
vector 'vec1' (of size Nx3) that was evaluated with
'groupName1' and expand or contract it (and adjust the
ordering) to produce 'vec2' evaluated on groupName2.

A little ascii art might help. Consider the following "mesh"
. Family 'fam1' has 9 points, 'fam2' has 10 pts and 'fam3' has
5 points.  Consider that we have also also added two
additional groups: 'f12' containing 'fam1' and 'fam2' and a
group 'f23' that contains families 'fam2' and 'fam3'. The vector
we want to map is 'vec1'. It is length 9+10. All the 'x's are
significant values.

The call: mapVector(vec1, 'f12', 'f23')

will produce the "returned vec" array, containing the
significant values from 'fam2', where the two groups overlap,
and the new values from 'fam3' set to zero. The values from
fam1 are lost. The returned vec has size 15.

::

        fam1     fam2      fam3
    |---------+----------+------|

    |xxxxxxxxx xxxxxxxxxx|        <- vec1
              |xxxxxxxxxx 000000| <- returned vec (vec2)

It is also possible to pass in vec2 into this routine. For
that case, the existing values in the array will not be
kept. In the previous examples, the values corresponding to
fam3 will retain their original values.

Parameters
----------
vec1 : Numpy array
    Array of size Nx3 that will be mapped to a different family set.

groupName1 : str
    The family group where the vector vec1 is currently defined

groupName2 : str
    The family group where we want to the vector to mapped into

vec2 : Numpy array or None
    Array containing existing values in the output vector we want to keep.
    If this vector is not given, the values will be filled with zeros.

Returns
-------
vec2 : Numpy array
    The input vector maped to the families defined in groupName2.

[docstring: adflow.pyADflow.ADFLOW.getStateSize (adflow/pyADflow.py, line 5128)]
signature: def getStateSize(self):

Return the number of degrees of freedom (states) that are on this
processor. This is (number of states)*(number of
cells)*(number of spectral instances)

[docstring: adflow.pyADflow.ADFLOW.getAdjointStateSize (adflow/pyADflow.py, line 5141)]
signature: def getAdjointStateSize(self):

Return the number of ADJOINT degrees of freedom (states)
that are on this processor. The reason this is different from
getStateSize() is that if frozenTurbulence is used for RANS,
the nonlinear system has 5+neq turb states per cell, while the
adjoint still has 5.

[docstring: adflow.pyADflow.ADFLOW.getSpatialSize (adflow/pyADflow.py, line 5158)]
signature: def getSpatialSize(self):

Return the number of degrees of spatial degrees of freedom
on this processor. This is (number of nodes)*(number of
spectral instances)*3

[docstring: adflow.pyADflow.ADFLOW.getNCells (adflow/pyADflow.py, line 5169)]
signature: def getNCells(self):

Return the total number of cells in the mesh

[docstring: adflow.pyADflow.ADFLOW.getStates (adflow/pyADflow.py, line 5174)]
signature: def getStates(self):

Return the states on this processor. Used in aerostructural
analysis

[docstring: adflow.pyADflow.ADFLOW.setStates (adflow/pyADflow.py, line 5181)]
signature: def setStates(self, states):

Set the states on this processor. Used in aerostructural analysis
and for switching aeroproblems

[docstring: adflow.pyADflow.ADFLOW.getSurfacePerturbation (adflow/pyADflow.py, line 5187)]
signature: def getSurfacePerturbation(self, seed=314):

This is is a debugging routine only. It is used only in regression
tests when it is necessary to compute a consistent random
surface perturbation seed that is independent of per-processor
block distribution.

Parameters
----------
seed : integer
    Seed to use for random number. Only significant on root processor

[docstring: adflow.pyADflow.ADFLOW.getStatePerturbation (adflow/pyADflow.py, line 5207)]
signature: def getStatePerturbation(self, seed=314):

This is is a debugging routine only. It is used only in regression
tests when it is necessary to compute a consistent random
state vector seed that is independent of per-processor block
distribution. This routine is *not* memory scalable as a
complete state vector is generated on each process.

Parameters
----------
seed : integer
    Seed to use for random number. Only significant on root processor

[docstring: adflow.pyADflow.ADFLOW.getSpatialPerturbation (adflow/pyADflow.py, line 5231)]
signature: def getSpatialPerturbation(self, seed=314):

This is is a debugging routine only. It is used only in regression
tests when it is necessary to compute a consistent random
spatial vector seed that is independent of per-processor block
distribution.

Parameters
----------
seed : integer
    Seed to use for random number. Only significant on root processor

[docstring: adflow.pyADflow.ADFLOW.getUniqueSpatialPerturbationNorm (adflow/pyADflow.py, line 5289)]
signature: def getUniqueSpatialPerturbationNorm(self, dXv):

This is is a debugging routine only. It is used only in regression
tests when it is necessary to compute the norm of a spatial
perturbuation on meshes that are split. This will unique-ify
the nodes and accumulate onto the unique nodes thus giving the
same norm independent of the block splits. Again, this routine
is not memory scalable and should only be used for debugging
purposes.

Parameters
----------
dXv : numpy vector
    Spatial perturbation of size getSpatialSize()

[docstring: adflow.pyADflow.ADFLOW._getInfo (adflow/pyADflow.py, line 5331)]
signature: def _getInfo(self):

Get the haloed state vector, pressure (and viscocities). Used to
save "state" between aeroProblems

[docstring: adflow.pyADflow.ADFLOW._setInfo (adflow/pyADflow.py, line 5338)]
signature: def _setInfo(self, info):

Set the haloed state vector, pressure (and viscocities). Used to
restore "state" between aeroProblems

[docstring: adflow.pyADflow.ADFLOW.setAdjoint (adflow/pyADflow.py, line 5344)]
signature: def setAdjoint(self, adjoint, objective=None):

Sets the adjoint vector externally. Used in coupled solver

[docstring: adflow.pyADflow.ADFLOW.getAdjoint (adflow/pyADflow.py, line 5349)]
signature: def getAdjoint(self, objective):

Return the adjoint values for objective if they
exist. Otherwise just return zeros

[docstring: adflow.pyADflow.ADFLOW.getResidual (adflow/pyADflow.py, line 5359)]
signature: def getResidual(self, aeroProblem, res=None, releaseAdjointMemory=True):

Return the residual on this processor. Used in aerostructural
analysis

[docstring: adflow.pyADflow.ADFLOW.solveErrorEstimate (adflow/pyADflow.py, line 5370)]
signature: def solveErrorEstimate(self, aeroProblem, funcError, evalFuncs=None):

Evaluate the desired function errors given in iterable object
'evalFuncs', and add them to the dictionary 'funcError'. The keys
in the funcError dictionary will be have an ``<ap.name>_`` prepended to them.

Parameters
----------
aeroProblem : :class:`~baseclasses:baseclasses.problems.pyAero_problem.AeroProblem`
    The aerodynamic problem to get the error for

funcError : dict
    Dictionary into which the function errors are saved.
    We define error to be :math:`\epsilon = f^\ast - f`, where
    :math:`f^\ast` is the converged solution and :math:`f` is the unconverged solution.

evalFuncs : iterable object containing strings
    If not None, use these functions to evaluate.

Examples
--------
>>> CFDsolver(ap)
>>> funcsSens = {}
>>> CFDSolver.evalFunctionsSens(ap, funcsSens)
>>> funcError = {}
>>> CFDsolver.solveErrorEstimate(ap, funcError)
>>> # Result will look like (if aeroProblem, ap, has name of 'wing'):
>>> print(funcError)
>>> # {'wing_cl':0.00085, 'wing_cd':0.000021}

[docstring: adflow.pyADflow.ADFLOW._getSurfaceSize (adflow/pyADflow.py, line 5427)]
signature: def _getSurfaceSize(self, groupName, includeZipper=True):

Internal routine to return the size of a particular surface. This
does *NOT* set the actual family group

[docstring: adflow.pyADflow.ADFLOW.rootSetOption (adflow/pyADflow.py, line 5441)]
signature: def rootSetOption(self, name, value, reset=False):

Set ADflow options from the root proc.
The option will be broadcast to all procs when __call__ is invoked.

Parameters
----------
name : str
    The name of the option
value : Any
    The value of the option
reset : Bool
    If True, we reset all previously-set rootChangedOptions.

See Also
--------
:func:`setOption`

[docstring: adflow.pyADflow.ADFLOW.setOption (adflow/pyADflow.py, line 5463)]
signature: def setOption(self, name, value):

Set Solver Option Value

[docstring: adflow.pyADflow.ADFLOW._getImmutableOptions (adflow/pyADflow.py, line 5941)]
signature: def _getImmutableOptions(self):

We define the list of options that *cannot* be changed after the
object is created. ADflow will raise an error if a user tries to
change these. The strings for these options are placed in a set

[docstring: adflow.pyADflow.ADFLOW._getOptionMap (adflow/pyADflow.py, line 5974)]
signature: def _getOptionMap(self):

The ADflow option map and module mapping

[docstring: adflow.pyADflow.ADFLOW._getSpecialOptionLists (adflow/pyADflow.py, line 6388)]
signature: def _getSpecialOptionLists(self):

Lists of special options

[docstring: adflow.pyADflow.ADFLOW._setUnsteadyFileParameters (adflow/pyADflow.py, line 6591)]
signature: def _setUnsteadyFileParameters(self):

This is a temporary function that sets the appropriate filenames
when using the unsteady equations and the bdf time integration scheme.
This function should drop out when unsteady solver is stepped through python
TEMPORARY

[docstring: adflow.pyADflow.ADFLOW._createZipperMesh (adflow/pyADflow.py, line 6652)]
signature: def _createZipperMesh(self):

Internal routine for generating the zipper mesh. This operation is
postposted as long as possible and now it cannot wait any longer.

[docstring: adflow.pyADflow.ADFLOW._expandString (adflow/pyADflow.py, line 6696)]
signature: def _expandString(self, s):

Expand a supplied string 's' to be of the constants.maxstring
length so we can set them in fortran

[docstring: adflow.pyADflow.ADFLOW._createFortranStringArray (adflow/pyADflow.py, line 6702)]
signature: def _createFortranStringArray(self, strList):

Setting arrays of strings in Fortran can be kinda nasty. This
takesa list of strings and returns the array

[docstring: adflow.pyADflow.ADFLOW._convertFortranStringArrayToList (adflow/pyADflow.py, line 6715)]
signature: def _convertFortranStringArrayToList(self, fortArray):

Undoes the _createFotranStringArray

[docstring: adflow.pyADflow.ADFLOW._readPlot3DSurfFile (adflow/pyADflow.py, line 6728)]
signature: def _readPlot3DSurfFile(self, fileName, convertToTris=True, coordXfer=None):

Read a plot3d file and return the points and connectivity in
an unstructured mesh format

[docstring: adflow.pyADflow.adflowFlowCase (adflow/pyADflow.py, line 6808)]
signature: class adflowFlowCase(object):

Class containing the data that ADflow requires to be saved to an
aeroProblem to permit the analysis of multiple flow cases

[docstring: adflow.pyADflow.adflowUserFunc (adflow/pyADflow.py, line 6825)]
signature: class adflowUserFunc(object):

Class containing the user-supplied function information
