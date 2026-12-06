# Docstrings from pygimli/frameworks/inversion.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.frameworks.inversion (pygimli/frameworks/inversion.py, line 1)]
signature: module pygimli.frameworks.inversion

pyGIMLi - Inversion Frameworks.

Basic inversion frameworks that usually needs a forward operator to run.

[docstring: pygimli.frameworks.inversion.InversionBase (pygimli/frameworks/inversion.py, line 15)]
signature: class InversionBase:

Inversion base class for all inversions.

New inversion frame not using RInversion anymore.

[docstring: pygimli.frameworks.inversion.InversionBase.__init__ (pygimli/frameworks/inversion.py, line 21)]
signature: def __init__(self, fop=None, **kwargs):

Initialize inversion base class.

[docstring: pygimli.frameworks.inversion.InversionBase.fop (pygimli/frameworks/inversion.py, line 55)]
signature: def fop(self):

Forward operator.

[docstring: pygimli.frameworks.inversion.InversionBase.fop (pygimli/frameworks/inversion.py, line 60)]
signature: def fop(self, f):

Set forward operator.

[docstring: pygimli.frameworks.inversion.InversionBase.setForwardOperator (pygimli/frameworks/inversion.py, line 64)]
signature: def setForwardOperator(self, fop):

Set forward operator.

[docstring: pygimli.frameworks.inversion.InversionBase.verbose (pygimli/frameworks/inversion.py, line 71)]
signature: def verbose(self):

Verbosity level.

[docstring: pygimli.frameworks.inversion.InversionBase.verbose (pygimli/frameworks/inversion.py, line 76)]
signature: def verbose(self, v):

Set verbosity level for both forward operator and inversion.

[docstring: pygimli.frameworks.inversion.InversionBase.dataTrans (pygimli/frameworks/inversion.py, line 82)]
signature: def dataTrans(self):

Data transformation.

[docstring: pygimli.frameworks.inversion.InversionBase.dataTrans (pygimli/frameworks/inversion.py, line 87)]
signature: def dataTrans(self, dt):

Set data transformation.

[docstring: pygimli.frameworks.inversion.InversionBase.modelTrans (pygimli/frameworks/inversion.py, line 95)]
signature: def modelTrans(self):

Model transformation.

[docstring: pygimli.frameworks.inversion.InversionBase.modelTrans (pygimli/frameworks/inversion.py, line 100)]
signature: def modelTrans(self, mt):

Set model transformation.

[docstring: pygimli.frameworks.inversion.InversionBase.model (pygimli/frameworks/inversion.py, line 108)]
signature: def model(self):

The last active, i.e., current model.

[docstring: pygimli.frameworks.inversion.InversionBase.model (pygimli/frameworks/inversion.py, line 113)]
signature: def model(self, m):

Set model.

Arguments
---------
m: [float,]
    Model used as current model.

[docstring: pygimli.frameworks.inversion.InversionBase.modelVector (pygimli/frameworks/inversion.py, line 129)]
signature: def modelVector(self):

Return model vector as used in inversion (with trans).

[docstring: pygimli.frameworks.inversion.InversionBase.dataVector (pygimli/frameworks/inversion.py, line 133)]
signature: def dataVector(self):

Return data vector as used in inversion (with trans).

[docstring: pygimli.frameworks.inversion.InversionBase.response (pygimli/frameworks/inversion.py, line 138)]
signature: def response(self):

Return last forward response.

[docstring: pygimli.frameworks.inversion.InversionBase.response (pygimli/frameworks/inversion.py, line 146)]
signature: def response(self, v):

Set response vector from outside (e.g. postprocessing).

[docstring: pygimli.frameworks.inversion.InversionBase.dataVals (pygimli/frameworks/inversion.py, line 153)]
signature: def dataVals(self):

Data vector (deprecated).

[docstring: pygimli.frameworks.inversion.InversionBase.dataVals (pygimli/frameworks/inversion.py, line 162)]
signature: def dataVals(self, d):

Set mandatory data values.

Values == 0.0 will be set to tolerance

[docstring: pygimli.frameworks.inversion.InversionBase.errorVals (pygimli/frameworks/inversion.py, line 173)]
signature: def errorVals(self):

Errors vector (deprecated).

[docstring: pygimli.frameworks.inversion.InversionBase.errorVals (pygimli/frameworks/inversion.py, line 179)]
signature: def errorVals(self, d):

Set mandatory error values.

Values == 0.0 will be set to tolerance.

[docstring: pygimli.frameworks.inversion.InversionBase.echoStatus (pygimli/frameworks/inversion.py, line 197)]
signature: def echoStatus(self):

Echo inversion status (model, response, rms, chi^2, phi).

[docstring: pygimli.frameworks.inversion.InversionBase.setPostStep (pygimli/frameworks/inversion.py, line 201)]
signature: def setPostStep(self, p: callable):

Set a function to be called after each iteration.

Arguments
---------
p: callable
    Function to be called after each iteration.
    called with `p(IterationNumber:int, self:InversionBase)`

[docstring: pygimli.frameworks.inversion.InversionBase.setPreStep (pygimli/frameworks/inversion.py, line 213)]
signature: def setPreStep(self, p: callable):

Set a function to be called before each iteration.

Arguments
---------
p: callable
    Function to be called before each iteration.
    called with `p(IterationNumber:int, self:InversionBase)`

[docstring: pygimli.frameworks.inversion.InversionBase.setData (pygimli/frameworks/inversion.py, line 224)]
signature: def setData(self, data):

Set data.

[docstring: pygimli.frameworks.inversion.InversionBase.chi2 (pygimli/frameworks/inversion.py, line 233)]
signature: def chi2(self, response=None):

Chi-squared misfit (mean of squared error-weighted misfit).

[docstring: pygimli.frameworks.inversion.InversionBase.phiData (pygimli/frameworks/inversion.py, line 237)]
signature: def phiData(self, response=None):

Return data objective function (sum of squared error-weighted misfit).

[docstring: pygimli.frameworks.inversion.InversionBase.roughness (pygimli/frameworks/inversion.py, line 248)]
signature: def roughness(self, model=None, weighted=True):

Return (weighted) roughness vector.

[docstring: pygimli.frameworks.inversion.InversionBase.pureRoughness (pygimli/frameworks/inversion.py, line 259)]
signature: def pureRoughness(self, model=None):

Return pure (unweighted) roughness (backward comp to SCCI).

[docstring: pygimli.frameworks.inversion.InversionBase.phiModel (pygimli/frameworks/inversion.py, line 263)]
signature: def phiModel(self, model=None):

Model objective function (norm of regularization term).

[docstring: pygimli.frameworks.inversion.InversionBase.phi (pygimli/frameworks/inversion.py, line 271)]
signature: def phi(self, model=None, response=None):

Total objective function (phiD + lambda * phiM).

[docstring: pygimli.frameworks.inversion.InversionBase.relrms (pygimli/frameworks/inversion.py, line 282)]
signature: def relrms(self):

Relative root-mean-square misfit of the last run.

[docstring: pygimli.frameworks.inversion.InversionBase.absrms (pygimli/frameworks/inversion.py, line 286)]
signature: def absrms(self):

Absolute root-mean-square misfit of the last run.

[docstring: pygimli.frameworks.inversion.InversionBase.setRegularization (pygimli/frameworks/inversion.py, line 290)]
signature: def setRegularization(self, *args, **kwargs):

Set regularization properties for the inverse problem.

This can be for specific regions (args) or all regions (no args).

Parameters
----------
regionNr : int, [ints], '*'
    Region number, list of numbers, or wildcard "*" for all.

startModel : float
    starting model value
limits : [float, float]
    lower and upper limit for value using a barrier transform
trans : str
    transformation for model barrier: "log", "cot", "lin"
cType : int
    constraint (regularization) type
zWeight : float
    relative weight for vertical boundaries
background : bool
    exclude region from inversion completely (prolongation)
fix : float
    exclude region from inversion completely (fix to value)
single : bool
    reduce region to one unknown
correlationLengths : [floats]
    correlation lengths for geostatistical inversion (x', y', z')
dip : float [0]
    angle between x and x' (first correlation length)
strike : float [0]
    angle between y and y' (second correlation length)

[docstring: pygimli.frameworks.inversion.InversionBase.setInterRegionConstraint (pygimli/frameworks/inversion.py, line 334)]
signature: def setInterRegionConstraint(self, region1, region2, strength):

Set constraints between neighboring regions.

Parameters
----------
region1, region2 : int|'*'
    Region IDs
strength : float
    weighting factor for roughness across regions

[docstring: pygimli.frameworks.inversion.InversionBase.setInterfaceConstraint (pygimli/frameworks/inversion.py, line 347)]
signature: def setInterfaceConstraint(self, marker, strength):

Set regularization strength on specific interface.

Parameters
----------
marker : int
    Boundary marker of the interface
strength : float
    weighting factor for roughness across boundary

[docstring: pygimli.frameworks.inversion.InversionBase.setConstraintWeights (pygimli/frameworks/inversion.py, line 360)]
signature: def setConstraintWeights(self, cWeight):

Set weighting factors for the individual rows of the C matrix.

[docstring: pygimli.frameworks.inversion.InversionBase.reset (pygimli/frameworks/inversion.py, line 364)]
signature: def reset(self):

Reset function currently called at beginning of every inversion.

[docstring: pygimli.frameworks.inversion.InversionBase.oneStep (pygimli/frameworks/inversion.py, line 376)]
signature: def oneStep(self):

Carry out one iteration step (e.g. good for coupling etc.).

[docstring: pygimli.frameworks.inversion.InversionBase.convertStartModel (pygimli/frameworks/inversion.py, line 396)]
signature: def convertStartModel(self, model):

Convert scalar or array into startmodel vector.

Use valid range or self.fop.parameterCount, if possible.

Arguments
---------
model: float|int|array|None
    starting model value or array

[docstring: pygimli.frameworks.inversion.InversionBase.start (pygimli/frameworks/inversion.py, line 420)]
signature: def start(self, dataVals, model=None, errorVals=None, response=None, **kwargs):

Initialize inversion run by setting data, model and response.

Parameters
----------
dataVals : iterable
    Data values
model : iterable
    Model values, if not given, the fops start model will be used.
errorVals : iterable
    Relative error values. dv / v
    Can be omitted if absoluteError and/or relativeError kwargs given
response : iterable
    Response vector, if not given, it is computed from the model.

Keyword Arguments
-----------------
absoluteError : float | iterable
    absolute error in units of dataVals
relativeError : float | iterable
    relative error related to dataVals

[docstring: pygimli.frameworks.inversion.InversionBase.run (pygimli/frameworks/inversion.py, line 470)]
signature: def run(self, dataVals, errorVals=None, **kwargs):

Run inversion.

The inversion will always start from the starting model taken from
the forward operator.
If you want to run the inversion from a specified prior model,
e.g., from a other run, set this model as starting model to the FOP
(fop.setStartModel).

Parameters
----------
dataVals : iterable
    Data values
errorVals : iterable
    Relative error values. dv / v
    Can be omitted if absoluteError and/or relativeError kwargs given

Keyword Arguments
-----------------
absoluteError : float | iterable
    absolute error in units of dataVals
relativeError : float | iterable
    relative error related to dataVals
maxIter : int
    Overwrite class settings for maximal iterations number.
dPhi : float [1]
    Overwrite class settings for delta data phi aborting criteria.
    Default is 1%
cType: int [1]
    Temporary global constraint type for all regions.
startModel: array
    Temporary starting model for the current inversion run.
lam: float
    Temporary regularization parameter lambda.
lambdaFactor : float [1]
    Factor to change lam with every iteration
robustData : bool
    Robust (L1 norm mimicking) data reweighting
blockyModel : bool
    Robust (L1 norm mimicking) model roughness reweighting
isReference : bool [False]
    Starting model is also a reference to constrain against
showProgress : bool
    Show progress in form of updating models
verbose : bool
    Verbose output on the console
debug : bool
    Even more verbose console and file output

[docstring: pygimli.frameworks.inversion.InversionBase.jacobianMatrix (pygimli/frameworks/inversion.py, line 654)]
signature: def jacobianMatrix(self, error_weighted=False, numpy_matrix=False):

Jacobian matrix of the inverse (data/model-transformed) problem.

Whereas the forward operator holds the Jacobian matrix of the forward,
i.e. the intrinsic (untransformed) problem, this function returns the
Jacobian of the (transformed) inverse problem, i.e. taking model and
data transformations into account by using their inner derivatives.

Parameters
----------
self : pg.Inversion
    inversion instance with model, response and fop.jacobian
error_weighted : bool
    add error weighting according to data transform
numpy_matrix : bool
    return numpy matrix instead of MultLeftRightMatrix

[docstring: pygimli.frameworks.inversion.InversionBase.residual (pygimli/frameworks/inversion.py, line 683)]
signature: def residual(self):

Residual vector (data-reponse)/error using data transform.

[docstring: pygimli.frameworks.inversion.InversionBase.dataGradientFormal (pygimli/frameworks/inversion.py, line 689)]
signature: def dataGradientFormal(self):

Return data gradient from Jacobian and residual, i.e. J^T * dData.

[docstring: pygimli.frameworks.inversion.InversionBase.dataGradient (pygimli/frameworks/inversion.py, line 694)]
signature: def dataGradient(self, error_weighted=True):

Return data gradient from jacobian and residual, i.e. J^T * dData.

[docstring: pygimli.frameworks.inversion.InversionBase.modelGradient (pygimli/frameworks/inversion.py, line 703)]
signature: def modelGradient(self):

Model gradient, i.e. C^T * C * (m - m0).

[docstring: pygimli.frameworks.inversion.InversionBase.gradient (pygimli/frameworks/inversion.py, line 713)]
signature: def gradient(self):

Gradient of the objective function.

[docstring: pygimli.frameworks.inversion.GaussNewtonInversion (pygimli/frameworks/inversion.py, line 718)]
signature: class GaussNewtonInversion(InversionBase):

Gauss-Newton based inversion.

[docstring: pygimli.frameworks.inversion.GaussNewtonInversion.__init__ (pygimli/frameworks/inversion.py, line 721)]
signature: def __init__(self, fop=None, **kwargs):

Initialize Gauss-Newton inversion.

Arguments
---------
fop : ForwardOperator
    Forward operator to be used for the inversion.

[docstring: pygimli.frameworks.inversion.GaussNewtonInversion.modelUpdate (pygimli/frameworks/inversion.py, line 731)]
signature: def modelUpdate(self):

Compute (full) model update from inverse.

[docstring: pygimli.frameworks.inversion.DescentInversion (pygimli/frameworks/inversion.py, line 783)]
signature: class DescentInversion(InversionBase):

Steepest-descent-based minimization.

[docstring: pygimli.frameworks.inversion.DescentInversion.__init__ (pygimli/frameworks/inversion.py, line 786)]
signature: def __init__(self, **kwargs):

Initialize.

[docstring: pygimli.frameworks.inversion.DescentInversion.triggerJacobian (pygimli/frameworks/inversion.py, line 790)]
signature: def triggerJacobian(self):

.

[docstring: pygimli.frameworks.inversion.DescentInversion.modelUpdate (pygimli/frameworks/inversion.py, line 799)]
signature: def modelUpdate(self):

Return negative gradient of objective function as search direction.

[docstring: pygimli.frameworks.inversion.NLCGInversion (pygimli/frameworks/inversion.py, line 806)]
signature: class NLCGInversion(DescentInversion):

Non-linear conjugate-gradient minimization.

[docstring: pygimli.frameworks.inversion.NLCGInversion.__init__ (pygimli/frameworks/inversion.py, line 809)]
signature: def __init__(self, **kwargs):

Initialize.

[docstring: pygimli.frameworks.inversion.NLCGInversion.modelUpdate (pygimli/frameworks/inversion.py, line 815)]
signature: def modelUpdate(self):

Initialize.

[docstring: pygimli.frameworks.inversion.LBFGSInversion (pygimli/frameworks/inversion.py, line 826)]
signature: class LBFGSInversion(InversionBase):

Limited-memory BFGS (L-BFGS) minimization.

[docstring: pygimli.frameworks.inversion.LBFGSInversion.__init__ (pygimli/frameworks/inversion.py, line 829)]
signature: def __init__(self, **kwargs):

Initialise the L-BFGS inversion.

Parameters
----------
**kwargs :
    Forwarded to :class:`InversionBase`.

[docstring: pygimli.frameworks.inversion.LBFGSInversion.modelUpdate (pygimli/frameworks/inversion.py, line 839)]
signature: def modelUpdate(self):

Update model.

[docstring: pygimli.frameworks.inversion.ClassicInversion (pygimli/frameworks/inversion.py, line 846)]
signature: class ClassicInversion:

Basic Gauss-Newton based inversion framework (to be removed).

Changes to prior Versions (remove me)

    * holds the starting model itself, forward operator only provides a
    method to create it: fop.createStartModel(dataValues)

Attributes
----------
verbose : bool
    Give verbose output
debug : bool
    Give debug output
startModel : float|array|None
    Current starting model that can be set in the init or as property.
    If not set explicitly, it will be estimated from the forward operator
    methods. This property will be recalulated for every run call if not
    set explicitly with self.startModel = float|array, or None to reforce
    autogeneration. Note that the run call accepts a temporary startModel
    (for the current calculation only).
model : array
    Holds the last active model
maxIter : int [20]
    Maximal iteration number.
stopAtChi1 : bool [True]
    Stop iteration when chi² is one. If set to False the iteration stops
    after maxIter or convergence reached (self.inv.deltaPhiAbortPercent())

[docstring: pygimli.frameworks.inversion.ClassicInversion.__init__ (pygimli/frameworks/inversion.py, line 876)]
signature: def __init__(self, fop=None, inv=None, **kwargs):

Initialise the classic inversion framework.

Parameters
----------
fop : forward operator, optional
    Forward operator to use.
inv : inversion object, optional
    Pre-built C++ inversion object; constructed automatically if None.
**kwargs :
    Recognised keys: ``verbose`` (bool), ``debug`` (bool).

[docstring: pygimli.frameworks.inversion.ClassicInversion.reset (pygimli/frameworks/inversion.py, line 930)]
signature: def reset(self):

Reset function currently called at beginning of every inversion.

[docstring: pygimli.frameworks.inversion.ClassicInversion.iter (pygimli/frameworks/inversion.py, line 943)]
signature: def iter(self):

Number of iterations.

[docstring: pygimli.frameworks.inversion.ClassicInversion.inv (pygimli/frameworks/inversion.py, line 948)]
signature: def inv(self):

Return (core) inversion object.

[docstring: pygimli.frameworks.inversion.ClassicInversion.fop (pygimli/frameworks/inversion.py, line 953)]
signature: def fop(self):

Forward operator.

[docstring: pygimli.frameworks.inversion.ClassicInversion.fop (pygimli/frameworks/inversion.py, line 958)]
signature: def fop(self, f):

Set forward operator.

[docstring: pygimli.frameworks.inversion.ClassicInversion.setForwardOperator (pygimli/frameworks/inversion.py, line 962)]
signature: def setForwardOperator(self, fop):

Set forward operator.

[docstring: pygimli.frameworks.inversion.ClassicInversion.verbose (pygimli/frameworks/inversion.py, line 970)]
signature: def verbose(self):

Verbosity level.

[docstring: pygimli.frameworks.inversion.ClassicInversion.verbose (pygimli/frameworks/inversion.py, line 975)]
signature: def verbose(self, v):

Set verbosity level for both forward operator and inversion.

[docstring: pygimli.frameworks.inversion.ClassicInversion.debug (pygimli/frameworks/inversion.py, line 982)]
signature: def debug(self):

Debug level.

[docstring: pygimli.frameworks.inversion.ClassicInversion.debug (pygimli/frameworks/inversion.py, line 987)]
signature: def debug(self, v):

Set debug (output and files) level for both inversion.

[docstring: pygimli.frameworks.inversion.ClassicInversion.dataTrans (pygimli/frameworks/inversion.py, line 993)]
signature: def dataTrans(self):

Data transformation.

[docstring: pygimli.frameworks.inversion.ClassicInversion.dataTrans (pygimli/frameworks/inversion.py, line 998)]
signature: def dataTrans(self, dt):

Set data transformation.

[docstring: pygimli.frameworks.inversion.ClassicInversion.modelTrans (pygimli/frameworks/inversion.py, line 1007)]
signature: def modelTrans(self):

Model transformation.

[docstring: pygimli.frameworks.inversion.ClassicInversion.modelTrans (pygimli/frameworks/inversion.py, line 1012)]
signature: def modelTrans(self, mt):

Set model transformation.

[docstring: pygimli.frameworks.inversion.ClassicInversion.startModel (pygimli/frameworks/inversion.py, line 1020)]
signature: def startModel(self):

Return current default starting model.

Returns the current default starting model or
calls `fop.createStartmodel()` if none is defined.

[docstring: pygimli.frameworks.inversion.ClassicInversion.startModel (pygimli/frameworks/inversion.py, line 1046)]
signature: def startModel(self, model):

Set starting model.

model: [float] | float
    Model used as starting model.
    Float value is used as constant model.

[docstring: pygimli.frameworks.inversion.ClassicInversion.convertStartModel (pygimli/frameworks/inversion.py, line 1060)]
signature: def convertStartModel(self, model):

Convert scalar or array into startmodel vector.

Use valid range or self.fop.parameterCount, if possible.

Attributes
----------
model: float|int|array|None
    starting model value or array

[docstring: pygimli.frameworks.inversion.ClassicInversion.model (pygimli/frameworks/inversion.py, line 1085)]
signature: def model(self):

The last active (i.e. current) model.

[docstring: pygimli.frameworks.inversion.ClassicInversion.response (pygimli/frameworks/inversion.py, line 1104)]
signature: def response(self):

Return last forward response.

[docstring: pygimli.frameworks.inversion.ClassicInversion.response (pygimli/frameworks/inversion.py, line 1112)]
signature: def response(self, v):

Set response vector in the inside RInversion.

[docstring: pygimli.frameworks.inversion.ClassicInversion.dataErrs (pygimli/frameworks/inversion.py, line 1118)]
signature: def dataErrs(self):

Data errors (deprecated).

[docstring: pygimli.frameworks.inversion.ClassicInversion.dataErrs (pygimli/frameworks/inversion.py, line 1124)]
signature: def dataErrs(self, v):

Set data errors (deprecated).

[docstring: pygimli.frameworks.inversion.ClassicInversion.dataVals (pygimli/frameworks/inversion.py, line 1130)]
signature: def dataVals(self):

Data vector (deprecated).

[docstring: pygimli.frameworks.inversion.ClassicInversion.dataVals (pygimli/frameworks/inversion.py, line 1135)]
signature: def dataVals(self, d):

Set mandatory data values.

Values == 0.0 will be set to tolerance

[docstring: pygimli.frameworks.inversion.ClassicInversion.errorVals (pygimli/frameworks/inversion.py, line 1155)]
signature: def errorVals(self):

Errors vector (deprecated).

[docstring: pygimli.frameworks.inversion.ClassicInversion.errorVals (pygimli/frameworks/inversion.py, line 1160)]
signature: def errorVals(self, d):

Set mandatory error values.

Values == 0.0. Will be set to Tolerance

[docstring: pygimli.frameworks.inversion.ClassicInversion.robustData (pygimli/frameworks/inversion.py, line 1178)]
signature: def robustData(self):

Return robust data reweighting (IRLS L1 scheme) bool.

[docstring: pygimli.frameworks.inversion.ClassicInversion.robustData (pygimli/frameworks/inversion.py, line 1183)]
signature: def robustData(self, v):

Set robust data reweighting (IRLS L1 scheme) True or False.

[docstring: pygimli.frameworks.inversion.ClassicInversion.blockyModel (pygimli/frameworks/inversion.py, line 1189)]
signature: def blockyModel(self):

Return blocky model roughness reweighting (IRLS L1 scheme) bool.

[docstring: pygimli.frameworks.inversion.ClassicInversion.blockyModel (pygimli/frameworks/inversion.py, line 1194)]
signature: def blockyModel(self, v):

Set blocky model roughness reweighting (IRLS L1 scheme) bool.

[docstring: pygimli.frameworks.inversion.ClassicInversion.maxIter (pygimli/frameworks/inversion.py, line 1200)]
signature: def maxIter(self):

Maximum iterations.

[docstring: pygimli.frameworks.inversion.ClassicInversion.maxIter (pygimli/frameworks/inversion.py, line 1205)]
signature: def maxIter(self, v):

Set maximum iterations.

[docstring: pygimli.frameworks.inversion.ClassicInversion.stopAtChi1 (pygimli/frameworks/inversion.py, line 1211)]
signature: def stopAtChi1(self):

Stop at chi^2=1 behaviour (bool).

[docstring: pygimli.frameworks.inversion.ClassicInversion.stopAtChi1 (pygimli/frameworks/inversion.py, line 1216)]
signature: def stopAtChi1(self, b):

Define whether to stop at chi^2=1.

[docstring: pygimli.frameworks.inversion.ClassicInversion.minDPhi (pygimli/frameworks/inversion.py, line 1221)]
signature: def minDPhi(self):

Minimum data objective function decrease.

[docstring: pygimli.frameworks.inversion.ClassicInversion.minDPhi (pygimli/frameworks/inversion.py, line 1226)]
signature: def minDPhi(self, dPhi):

Set minimum data objective function decrease.

[docstring: pygimli.frameworks.inversion.ClassicInversion.lam (pygimli/frameworks/inversion.py, line 1231)]
signature: def lam(self):

Return regularization strength.

[docstring: pygimli.frameworks.inversion.ClassicInversion.lam (pygimli/frameworks/inversion.py, line 1236)]
signature: def lam(self, lam):

Set regularization strength.

[docstring: pygimli.frameworks.inversion.ClassicInversion.setDeltaPhiStop (pygimli/frameworks/inversion.py, line 1241)]
signature: def setDeltaPhiStop(self, it):

Define minimum relative decrease in objective function to stop.

[docstring: pygimli.frameworks.inversion.ClassicInversion.setDeltaChiStop (pygimli/frameworks/inversion.py, line 1246)]
signature: def setDeltaChiStop(self, it):

Set data fit change level (deprecated).

[docstring: pygimli.frameworks.inversion.ClassicInversion.echoStatus (pygimli/frameworks/inversion.py, line 1250)]
signature: def echoStatus(self):

Echo inversion status (model, response, rms, chi^2, phi).

[docstring: pygimli.frameworks.inversion.ClassicInversion.setPostStep (pygimli/frameworks/inversion.py, line 1254)]
signature: def setPostStep(self, p):

Set a function to be called after each iteration.

The function is called with p(IterationNumber, self).

[docstring: pygimli.frameworks.inversion.ClassicInversion.setPreStep (pygimli/frameworks/inversion.py, line 1261)]
signature: def setPreStep(self, p):

Set a function to be called before each iteration.

[docstring: pygimli.frameworks.inversion.ClassicInversion.setData (pygimli/frameworks/inversion.py, line 1265)]
signature: def setData(self, data):

Set data.

[docstring: pygimli.frameworks.inversion.ClassicInversion.chi2 (pygimli/frameworks/inversion.py, line 1274)]
signature: def chi2(self, response=None):

Chi-squared misfit (mean of squared error-weighted misfit).

[docstring: pygimli.frameworks.inversion.ClassicInversion.phiData (pygimli/frameworks/inversion.py, line 1278)]
signature: def phiData(self, response=None):

Return data objective function (sum of squared error-weighted misfit).

[docstring: pygimli.frameworks.inversion.ClassicInversion.phiModel (pygimli/frameworks/inversion.py, line 1289)]
signature: def phiModel(self, model=None):

Model objective function (norm of regularization term).

[docstring: pygimli.frameworks.inversion.ClassicInversion.phi (pygimli/frameworks/inversion.py, line 1297)]
signature: def phi(self, model=None, response=None):

Total objective function (phiD + lambda * phiM).

[docstring: pygimli.frameworks.inversion.ClassicInversion.relrms (pygimli/frameworks/inversion.py, line 1305)]
signature: def relrms(self):

Relative root-mean-square misfit of the last run.

[docstring: pygimli.frameworks.inversion.ClassicInversion.absrms (pygimli/frameworks/inversion.py, line 1309)]
signature: def absrms(self):

Absolute root-mean-square misfit of the last run.

[docstring: pygimli.frameworks.inversion.ClassicInversion.setRegularization (pygimli/frameworks/inversion.py, line 1313)]
signature: def setRegularization(self, *args, **kwargs):

Set regularization properties for the inverse problem.

This can be for specific regions (args) or all regions (no args).

Parameters
----------
regionNr : int, [ints], '*'
    Region number, list of numbers, or wildcard "*" for all.

startModel : float
    starting model value
limits : [float, float]
    lower and upper limit for value using a barrier transform
trans : str
    transformation for model barrier: "log", "cot", "lin"
cType : int
    constraint (regularization) type
zWeight : float
    relative weight for vertical boundaries
background : bool
    exclude region from inversion completely (prolongation)
fix : float
    exclude region from inversion completely (fix to value)
single : bool
    reduce region to one unknown
correlationLengths : [floats]
    correlation lengths for geostatistical inversion (x', y', z')
dip : float [0]
    angle between x and x' (first correlation length)
strike : float [0]
    angle between y and y' (second correlation length)

[docstring: pygimli.frameworks.inversion.ClassicInversion.setInterRegionConstraint (pygimli/frameworks/inversion.py, line 1357)]
signature: def setInterRegionConstraint(self, region1, region2, strength):

Set constraints between neighboring regions.

Parameters
----------
region1, region2 : int|'*'
    Region IDs
strength : float
    weighting factor for roughness across regions

[docstring: pygimli.frameworks.inversion.ClassicInversion.setInterfaceConstraint (pygimli/frameworks/inversion.py, line 1370)]
signature: def setInterfaceConstraint(self, marker, strength):

Set regularization strength on specific interface.

Parameters
----------
marker : int
    Boundary marker of the interface
strength : float
    weighting factor for roughness across boundary

[docstring: pygimli.frameworks.inversion.ClassicInversion.setConstraintWeights (pygimli/frameworks/inversion.py, line 1383)]
signature: def setConstraintWeights(self, cWeight):

Set weighting factors for the individual rows of the C matrix.

[docstring: pygimli.frameworks.inversion.ClassicInversion.run (pygimli/frameworks/inversion.py, line 1387)]
signature: def run(self, dataVals, errorVals=None, **kwargs):

Run inversion.

The inversion will always start from the starting model taken from
the forward operator.
If you want to run the inversion from a specified prior model,
e.g., from a other run, set this model as starting model to the FOP
(fop.setStartModel).
Any self.inv.setModel() settings will be overwritten.

Parameters
----------
dataVals : iterable
    Data values
errorVals : iterable
    Relative error values. dv / v
    Can be omitted if absoluteError and/or relativeError kwargs given

Keyword Arguments
-----------------
absoluteError : float | iterable
    absolute error in units of dataVals
relativeError : float | iterable
    relative error related to dataVals
maxIter : int
    Overwrite class settings for maximal iterations number.
dPhi : float [1]
    Overwrite class settings for delta data phi aborting criteria.
    Default is 1%
cType: int [1]
    Temporary global constraint type for all regions.
startModel: array
    Temporary starting model for the current inversion run.
lam: float
    Temporary regularization parameter lambda.
lambdaFactor : float [1]
    Factor to change lam with every iteration
robustData : bool
    Robust (L1 norm mimicking) data reweighting
blockyModel : bool
    Robust (L1 norm mimicking) model roughness reweighting
isReference : bool [False]
    Starting model is also a reference to constrain against
showProgress : bool
    Show progress in form of updating models
verbose : bool
    Verbose output on the console
debug : bool
    Even more verbose console and file output

[docstring: pygimli.frameworks.inversion.ClassicInversion.showProgress (pygimli/frameworks/inversion.py, line 1629)]
signature: def showProgress(self, style='all'):

Show inversion progress after every iteration.

Can show models if `drawModel` method exists. The default fallback is
plotting the :math:`\chi^2` fit as a function of iterations. Called if
`showProgress=True` is set for the inversion run.

[docstring: pygimli.frameworks.inversion.ClassicInversion.jacobianMatrix (pygimli/frameworks/inversion.py, line 1694)]
signature: def jacobianMatrix(self, error_weighted=False, numpy_matrix=False):

Jacobian matrix of the inverse (data/model-transformed) problem.

Whereas the forward operator holds the Jacobian matrix of the forward,
i.e. the intrinsic (untransformed) problem, this function returns the
Jacobian of the (transformed) inverse problem, i.e. taking model and
data transformations into account by using their inner derivatives.

Parameters
----------
self : pg.Inversion
    inversion instance with model, response and fop.jacobian
error_weighted : bool
    add error weighting according to data transform
numpy_matrix : bool
    return numpy matrix instead of MultLeftRightMatrix

[docstring: pygimli.frameworks.inversion.ClassicInversion.residual (pygimli/frameworks/inversion.py, line 1727)]
signature: def residual(self):

Residual vector (data-reponse)/error using data transform.

[docstring: pygimli.frameworks.inversion.ClassicInversion.dataGradient (pygimli/frameworks/inversion.py, line 1732)]
signature: def dataGradient(self):

Return data gradient from jacobian and residual, i.e. J^T * dData.

[docstring: pygimli.frameworks.inversion.ClassicInversion.modelGradient (pygimli/frameworks/inversion.py, line 1736)]
signature: def modelGradient(self):

Return model gradient, i.e. C^T * C * (m - m0).

[docstring: pygimli.frameworks.inversion.ClassicInversion.gradient (pygimli/frameworks/inversion.py, line 1743)]
signature: def gradient(self):

Return (total) gradient of the objective function.

[docstring: pygimli.frameworks.inversion.MarquardtInversion (pygimli/frameworks/inversion.py, line 1754)]
signature: class MarquardtInversion(Inversion):

Marquardt scheme, i.e. local damping with decreasing strength.

[docstring: pygimli.frameworks.inversion.MarquardtInversion.__init__ (pygimli/frameworks/inversion.py, line 1757)]
signature: def __init__(self, fop=None, **kwargs):

Initialise the Marquardt inversion.

Parameters
----------
fop : forward operator, optional
    Forward operator to use.
**kwargs :
    Forwarded to :class:`Inversion`.

[docstring: pygimli.frameworks.inversion.MarquardtInversion.run (pygimli/frameworks/inversion.py, line 1773)]
signature: def run(self, dataVals, errorVals=None, **kwargs):

Run inversion with given data and error vectors.

Parameters
----------
dataVals : iterable
    data vector
errorVals : iterable
    error vector (relative errors), can also be computed from
absoluteError : float | iterable
    absolute error in units of dataVals
relativeError : float | iterable
    relative error related to dataVals
**kwargs:
    Forwarded to the parent class.
    See: :py:mod:`pygimli.modelling.Inversion`

[docstring: pygimli.frameworks.inversion.Block1DInversion (pygimli/frameworks/inversion.py, line 1803)]
signature: class Block1DInversion(MarquardtInversion):

Inversion of layered models (including layer thickness).

Attributes
----------
nLayers : int

[docstring: pygimli.frameworks.inversion.Block1DInversion.__init__ (pygimli/frameworks/inversion.py, line 1811)]
signature: def __init__(self, fop=None, **kwargs):

Initialise the 1-D block model inversion.

Parameters
----------
fop : pg.frameworks.Block1DModelling, optional
    Forward operator.  Must be an instance of Block1DModelling.
**kwargs :
    Forwarded to :class:`MarquardtInversion`.

[docstring: pygimli.frameworks.inversion.Block1DInversion.setForwardOperator (pygimli/frameworks/inversion.py, line 1824)]
signature: def setForwardOperator(self, fop):

Set forward operator.

[docstring: pygimli.frameworks.inversion.Block1DInversion.fixLayers (pygimli/frameworks/inversion.py, line 1832)]
signature: def fixLayers(self, fixLayers):

Fix layer thicknesses.

Parameters
----------
fixLayers : bool | [float]
    Fix all layers to the last value or set the fix layer
    thickness for all layers

[docstring: pygimli.frameworks.inversion.Block1DInversion.setLayerLimits (pygimli/frameworks/inversion.py, line 1854)]
signature: def setLayerLimits(self, limits):

Set min and max layer thickness.

Parameters
----------
limits : False | [min, max]

[docstring: pygimli.frameworks.inversion.Block1DInversion.setParaLimits (pygimli/frameworks/inversion.py, line 1866)]
signature: def setParaLimits(self, limits):

Set the limits for each parameter region.

[docstring: pygimli.frameworks.inversion.Block1DInversion.run (pygimli/frameworks/inversion.py, line 1875)]
signature: def run(self, dataVals, errorVals, nLayers=None, fixLayers=None, layerLimits=None, paraLimits=None, **kwargs):

Run inversion with given data and error vectors.

Parameters
----------
nLayers : int [4]
    Number of layers.
fixLayers : bool | [thicknesses]
    See: :py:mod:`pygimli.modelling.Block1DInversion.fixLayers`
    For fixLayers=None, preset or defaults are uses.
layerLimits : [min, max]
    Limits the thickness off all layers.
    For layerLimits=None, preset or defaults are uses.
paraLimits : [min, max] | [[min, max],...]
    Limits the range of the model parameter. If you have multiple
    parameters you can set them with a list of limits.

**kwargs:
    Forwarded to the parent class.
    See: :py:mod:`pygimli.modelling.MarquardtInversion`

[docstring: pygimli.frameworks.inversion.MeshInversion (pygimli/frameworks/inversion.py, line 1917)]
signature: class MeshInversion(Inversion):

Mesh-based inversion.

** UNUSED ** TO BE REMOVED or reactivated?

Attributes
----------
zWeight : float
    relative vertical weight

[docstring: pygimli.frameworks.inversion.MeshInversion.setForwardOperator (pygimli/frameworks/inversion.py, line 1933)]
signature: def setForwardOperator(self, fop):

Set forward operator.

[docstring: pygimli.frameworks.inversion.MeshInversion.run (pygimli/frameworks/inversion.py, line 1941)]
signature: def run(self, dataVals, errorVals, mesh=None, zWeight=None, **kwargs):

Run inversion with given data and error values.

[docstring: pygimli.frameworks.inversion.PetroInversion (pygimli/frameworks/inversion.py, line 1964)]
signature: class PetroInversion(Inversion):

Inversion of a petrophysically related property instead of intrinsic.

[docstring: pygimli.frameworks.inversion.PetroInversion.__init__ (pygimli/frameworks/inversion.py, line 1967)]
signature: def __init__(self, petro, fop=None, **kwargs):

Initialize inversion.

Parameters
----------
petro : transformation object (pg.trans)
    petrophysical transformation
fop : forward operator (pg.Modelling)
    underlying forward operator to be combined with petrophysics

[docstring: pygimli.frameworks.inversion.PetroInversion.setForwardOperator (pygimli/frameworks/inversion.py, line 1983)]
signature: def setForwardOperator(self, fop):

Set forward operator.

[docstring: pygimli.frameworks.inversion.PetroInversion.run (pygimli/frameworks/inversion.py, line 1991)]
signature: def run(self, dataVals, errorVals, **kwargs):

Run inversion with given data and error vectors.

[docstring: pygimli.frameworks.inversion.LCInversion (pygimli/frameworks/inversion.py, line 2006)]
signature: class LCInversion(Inversion):

Quasi-2D Laterally constrained inversion (LCI) framework.

[docstring: pygimli.frameworks.inversion.LCInversion.__init__ (pygimli/frameworks/inversion.py, line 2009)]
signature: def __init__(self, fop=None, **kwargs):

Initialise the laterally constrained inversion.

Parameters
----------
fop : forward operator, optional
    Wrapped automatically in :class:`~pygimli.frameworks.LCModelling`.
**kwargs :
    Forwarded to :class:`Inversion` and :class:`LCModelling`.

[docstring: pygimli.frameworks.inversion.LCInversion.prepare (pygimli/frameworks/inversion.py, line 2026)]
signature: def prepare(self, dataVals, errorVals, nLayers=4, **kwargs):

Prepare inversion with given data and error vectors.

[docstring: pygimli.frameworks.inversion.LCInversion.run (pygimli/frameworks/inversion.py, line 2068)]
signature: def run(self, dataVals, errorVals, nLayers=4, **kwargs):

Run inversion with given data and error vectors.
