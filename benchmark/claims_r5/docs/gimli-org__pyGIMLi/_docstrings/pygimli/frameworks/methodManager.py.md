# Docstrings from pygimli/frameworks/methodManager.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.frameworks.methodManager (pygimli/frameworks/methodManager.py, line 1)]
signature: module pygimli.frameworks.methodManager

Method Manager.

Provide the end user interface with (geophysical) method-dependent
modelling and inversion as well as data and model visualization.

[docstring: pygimli.frameworks.methodManager.fit (pygimli/frameworks/methodManager.py, line 11)]
signature: def fit(funct, data, err=None, **kwargs):

Fit generic function.

Fit data to a given function.

TODO
----
    * Dictionary support for funct to submit user data..

Parameters
----------
funct: callable
    Function with the first argument as data space, e.g., x, t, f, Nr. ..
    Any following arguments are the parameters to be fit.
    Except if a verbose flag if used.
data: iterable (float)
    Data values
err: iterable (float) [None]
    Data error values in %/100. Default is 1% if None are given.

Other Parameters
----------------
*dataSpace*: iterable
    Keyword argument of the data space of len(data).
    The name need to fit the first argument of funct.

Returns
-------
model: array
    Fitted model parameter.
response: array
    Model response.

Example
-------
[code block removed]

[docstring: pygimli.frameworks.methodManager.MethodManager (pygimli/frameworks/methodManager.py, line 73)]
signature: class MethodManager:

General manager to maintenance a measurement method.

Method Manager are the interface to end-user interaction and can be seen as
simple but complete application classes which manage all tasks of
geophysical data processing.

The method manager holds one instance of a forward operator and an
appropriate inversion framework to handle modelling and data inversion.

Method Manager also helps with data import and export,
handle measurement data error estimation as well as model and data
visualization.

Attributes
----------
verbose: bool
    Give verbose output.

debug: bool
    Give debug output.

fop: :py:mod:`pygimli.frameworks.Modelling`
    Forward Operator instance .. knows the physics.
    fop is initialized by
    :py:mod:`pygimli.manager.MethodManager.initForwardOperator`
    and calls a valid
    :py:mod:`pygimli.manager.MethodManager.createForwardOperator` method
    in any derived classes.

inv: :py:mod:`pygimli.frameworks.Inversion`.
    Inversion framework instance .. knows the reconstruction approach.
    The attribute inv is initialized by default but can be changed
    overwriting
    :py:mod:`pygimli.manager.MethodManager.initInversionFramework`

[docstring: pygimli.frameworks.methodManager.MethodManager.__init__ (pygimli/frameworks/methodManager.py, line 110)]
signature: def __init__(self, fop=None, fw=None, data=None, **kwargs):

Initialize the class with given fop, inv and data.

[docstring: pygimli.frameworks.methodManager.MethodManager.__hash__ (pygimli/frameworks/methodManager.py, line 138)]
signature: def __hash__(self):

Create a hash for Method Manager.

[docstring: pygimli.frameworks.methodManager.MethodManager.verbose (pygimli/frameworks/methodManager.py, line 143)]
signature: def verbose(self):

Verbose output.

[docstring: pygimli.frameworks.methodManager.MethodManager.debug (pygimli/frameworks/methodManager.py, line 153)]
signature: def debug(self):

Debug mode (extensive output).

[docstring: pygimli.frameworks.methodManager.MethodManager.fw (pygimli/frameworks/methodManager.py, line 163)]
signature: def fw(self):

Inversion framework.

[docstring: pygimli.frameworks.methodManager.MethodManager.fop (pygimli/frameworks/methodManager.py, line 168)]
signature: def fop(self):

Forward operator.

[docstring: pygimli.frameworks.methodManager.MethodManager.inv (pygimli/frameworks/methodManager.py, line 173)]
signature: def inv(self):

Inversion instance.

[docstring: pygimli.frameworks.methodManager.MethodManager.model (pygimli/frameworks/methodManager.py, line 178)]
signature: def model(self):

Inversion model.

[docstring: pygimli.frameworks.methodManager.MethodManager.reinitForwardOperator (pygimli/frameworks/methodManager.py, line 182)]
signature: def reinitForwardOperator(self, **kwargs):

Reinitialize the forward operator.

Sometimes it can be useful to reinitialize the forward operator.
Keyword arguments will be forwarded to 'self.createForwardOperator'.

[docstring: pygimli.frameworks.methodManager.MethodManager._initForwardOperator (pygimli/frameworks/methodManager.py, line 190)]
signature: def _initForwardOperator(self, **kwargs):

Initialize or re-initialize the forward operator.

Called once in the constructor to force the manager to create the
necessary forward operator member. Can be recalled if you need to
changed the managers own forward operator object. If you want an own
instance of a valid FOP call createForwardOperator.

[docstring: pygimli.frameworks.methodManager.MethodManager.createForwardOperator (pygimli/frameworks/methodManager.py, line 209)]
signature: def createForwardOperator(self, **kwargs):

Mandatory interface for derived classes.

Here you need to specify which kind of forward operator FOP
you want to use.
This is called by any initForwardOperator() call.

Parameters
----------
**kwargs
    Any arguments that are necessary for your FOP creation.

Returns
-------
Modelling
    Instance of any kind of :py:mod:`pygimli.framework.Modelling`.

[docstring: pygimli.frameworks.methodManager.MethodManager._initInversionFramework (pygimli/frameworks/methodManager.py, line 229)]
signature: def _initInversionFramework(self, **kwargs):

Initialize or re-initialize the inversion framework.

Called once in the constructor to force the manager to create the
necessary Framework instance.

[docstring: pygimli.frameworks.methodManager.MethodManager.createInversionFramework (pygimli/frameworks/methodManager.py, line 241)]
signature: def createInversionFramework(self, **kwargs):

Create default Inversion framework.

Derived classes may overwrite this method.

Parameters
----------
**kwargs
    Any arguments that are necessary for your creation.

Returns
-------
Inversion
    Instance of any kind of :py:mod:`pygimli.framework.Inversion`.

[docstring: pygimli.frameworks.methodManager.MethodManager.load (pygimli/frameworks/methodManager.py, line 261)]
signature: def load(self, fileName):

Load API, overwrite in derived classes.

[docstring: pygimli.frameworks.methodManager.MethodManager.estimateError (pygimli/frameworks/methodManager.py, line 265)]
signature: def estimateError(self, data, errLevel=0.01, absError=None):

Estimate data error.

Create an error of estimated measurement error.
On default it returns an array of constant relative errors.
More sophisticated error estimation should be done
in specialized derived classes.

Parameters
----------
data: iterable
    Data values for which the errors should be estimated.

errLevel: float (0.01)
    Error level in percent/100 (i.e., 3% = 0.03).

absError: float (None)
    Absolute error in the unit of the data.

Returns
-------
err: array
    Returning array of size len(data)

[docstring: pygimli.frameworks.methodManager.MethodManager.simulate (pygimli/frameworks/methodManager.py, line 295)]
signature: def simulate(self, model, **kwargs):

Run a simulation aka the forward task.

Parameters
----------
model : iterable
    Model parameter values to use for the forward computation.

Keyword Arguments
-----------------
noiseLevel : float [0.0]
    Add relative Gaussian noise with this level (e.g., 0.03 for 3%).
    No noise is added if 0.
seed : int [None]
    Seed for the random number generator used when adding noise.

Returns
-------
ra : pg.Vector
    Forward response. If ``noiseLevel > 0``, returns ``(ra, err)``
    where ``err`` is the absolute error vector.

[docstring: pygimli.frameworks.methodManager.MethodManager.data (pygimli/frameworks/methodManager.py, line 332)]
signature: def data(self):

Return data vector.

[docstring: pygimli.frameworks.methodManager.MethodManager.setData (pygimli/frameworks/methodManager.py, line 340)]
signature: def setData(self, data):

Set data and distribute it to the forward operator.

[docstring: pygimli.frameworks.methodManager.MethodManager.applyData (pygimli/frameworks/methodManager.py, line 345)]
signature: def applyData(self, data):

Pass the data to the forward operator.

[docstring: pygimli.frameworks.methodManager.MethodManager.checkData (pygimli/frameworks/methodManager.py, line 349)]
signature: def checkData(self, data):

Overwrite for special checks to return data values.

[docstring: pygimli.frameworks.methodManager.MethodManager._ensureData (pygimli/frameworks/methodManager.py, line 356)]
signature: def _ensureData(self, data):

Check data validity.

[docstring: pygimli.frameworks.methodManager.MethodManager.checkError (pygimli/frameworks/methodManager.py, line 372)]
signature: def checkError(self, err, dataVals=None):

Check and return relative error.

By default we assume 'err' as relative values.
Overwrite in derived class if needed.

[docstring: pygimli.frameworks.methodManager.MethodManager._ensureError (pygimli/frameworks/methodManager.py, line 386)]
signature: def _ensureError(self, err, dataVals=None):

Check error validity.

[docstring: pygimli.frameworks.methodManager.MethodManager.preRun (pygimli/frameworks/methodManager.py, line 408)]
signature: def preRun(self, *args, **kwargs):

Fcn to be called just before the inversion run starts.

[docstring: pygimli.frameworks.methodManager.MethodManager.postRun (pygimli/frameworks/methodManager.py, line 412)]
signature: def postRun(self, *args, **kwargs):

Fcn to be called just after the inversion run.

[docstring: pygimli.frameworks.methodManager.MethodManager.invert (pygimli/frameworks/methodManager.py, line 416)]
signature: def invert(self, data=None, err=None, **kwargs):

Invert the data.

Invert the data by calling `self.inv.run()` with mandatory data and
error values.

TODO
----
    * need data mandatory? what about already loaded data

Arguments
---------
data: iterable
    Data values to be inverted.
err: iterable | float
    Error value for the given data.
    If err is float we assume this means to be a global relative
    error and force self.estimateError to be called.

[docstring: pygimli.frameworks.methodManager.MethodManager.showModel (pygimli/frameworks/methodManager.py, line 451)]
signature: def showModel(self, model, ax=None, **kwargs):

Show a model.

Draw model into a given axes or show inversion result from last run.
Forwards on default to the self.fop.drawModel function
of the modelling operator.
If there is no function given, you have to override this method.

Parameters
----------
ax: mpl axes
    Axes object to draw into. Create a new if its not given.

model: iterable
    Model data to be draw.

Returns
-------
ax, cbar

[docstring: pygimli.frameworks.methodManager.MethodManager.showData (pygimli/frameworks/methodManager.py, line 478)]
signature: def showData(self, data=None, ax=None, **kwargs):

Show the data.

Draw data values into a given axes or show the data values from
the last run.
Forwards on default to the self.fop.drawData function
of the modelling operator.
If there is no given function given, you have to override this method.

Parameters
----------
ax: mpl axes
    Axes object to draw into. Create a new if its not given.

data: iterable | pg.DataContainer
    Data values to be draw.

Returns
-------
ax, cbar

[docstring: pygimli.frameworks.methodManager.MethodManager.showResult (pygimli/frameworks/methodManager.py, line 511)]
signature: def showResult(self, model=None, ax=None, **kwargs):

Show the last inversion result.

TODO
----
 DRY: decide showModel or showResult

Parameters
----------
ax: mpl axes
    Axes object to draw into. Create a new if its not given.

model: iterable [None]
    Model values to be draw. Default is self.model from the last run

Returns
-------
ax, cbar

[docstring: pygimli.frameworks.methodManager.MethodManager.showFit (pygimli/frameworks/methodManager.py, line 535)]
signature: def showFit(self, ax=None, **kwargs):

Show the last inversion data and response.

Parameters
----------
ax : mpl axes [None]
    Axes object to draw into. Creates a new one if not given.

Keyword Arguments
-----------------
hideFittingAnnotation : bool [False]
    Do not show the rrms and chi² text annotation.
hideLegend : bool [False]
    Do not show the legend.

[docstring: pygimli.frameworks.methodManager.MethodManager.showResultAndFit (pygimli/frameworks/methodManager.py, line 572)]
signature: def showResultAndFit(self, **kwargs):

Call showResults and showFit.

Keyword Args
------------
saveFig: str[None]
    If not None save figure.
axs: [mpl.Axes]
    Give 3 axes and its plotted into them instead of creating 3 new.
figsize: tuple [(11, 6)]
    Figure size passed to ``plt.figure()``.

[docstring: pygimli.frameworks.methodManager.MethodManager.createArgParser (pygimli/frameworks/methodManager.py, line 620)]
signature: def createArgParser(dataSuffix='dat'):

Create default argument parser.

TODO move this to some kind of app class

Create default argument parser for the following options:

-Q, --quiet
-R, --robustData: options.robustData
-B, --blockyModel: options.blockyModel
-l, --lambda: options.lam
-i, --maxIter: options.maxIter
--depth: options.depth

[docstring: pygimli.frameworks.methodManager.ParameterInversionManager (pygimli/frameworks/methodManager.py, line 660)]
signature: class ParameterInversionManager(MethodManager):

Framework to invert unconstrained parameters.

[docstring: pygimli.frameworks.methodManager.ParameterInversionManager.__init__ (pygimli/frameworks/methodManager.py, line 663)]
signature: def __init__(self, funct=None, fop=None, **kwargs):

Initialize instance.

[docstring: pygimli.frameworks.methodManager.ParameterInversionManager.createInversionFramework (pygimli/frameworks/methodManager.py, line 677)]
signature: def createInversionFramework(self, **kwargs):

Create a Marquardt-type inversion framework instance.

[docstring: pygimli.frameworks.methodManager.ParameterInversionManager.invert (pygimli/frameworks/methodManager.py, line 681)]
signature: def invert(self, data=None, err=None, **kwargs):

Run inversion.

Parameters
----------
limits: {str: [min, max]}
    Set limits for parameter by parameter name.
startModel: {str: startModel}
    Set the start value for parameter by parameter name.

[docstring: pygimli.frameworks.methodManager.MethodManager1d (pygimli/frameworks/methodManager.py, line 716)]
signature: class MethodManager1d(MethodManager):

Method Manager base class for managers on a 1d discretization.

[docstring: pygimli.frameworks.methodManager.MethodManager1d.__init__ (pygimli/frameworks/methodManager.py, line 719)]
signature: def __init__(self, fop=None, **kwargs):

Initialize with fop.

[docstring: pygimli.frameworks.methodManager.MethodManager1d.createInversionFramework (pygimli/frameworks/methodManager.py, line 723)]
signature: def createInversionFramework(self, **kwargs):

Create inversion with block discretization.

[docstring: pygimli.frameworks.methodManager.MethodManager1d.invert (pygimli/frameworks/methodManager.py, line 727)]
signature: def invert(self, data=None, err=None, **kwargs):

Run inversion.

[docstring: pygimli.frameworks.methodManager.MeshMethodManager (pygimli/frameworks/methodManager.py, line 733)]
signature: class MeshMethodManager(MethodManager):

Method manager for mesh-based modelling and inversion.

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.__init__ (pygimli/frameworks/methodManager.py, line 736)]
signature: def __init__(self, **kwargs):

Initialize by calling super methods.

Attribute
---------
mesh: :gimliapi:`GIMLI::Mesh`
    Copy of the main mesh to be distributed to inversion and the fop.
    You can overwrite it with invert(mesh=mesh).

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.model (pygimli/frameworks/methodManager.py, line 750)]
signature: def model(self):

Inversion model.

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.paraDomain (pygimli/frameworks/methodManager.py, line 756)]
signature: def paraDomain(self):

Parameter (inversion) domain mesh.

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.paraModel (pygimli/frameworks/methodManager.py, line 761)]
signature: def paraModel(self, model=None):

Give the model parameter regarding the parameter mesh.

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.createMesh (pygimli/frameworks/methodManager.py, line 768)]
signature: def createMesh(self, data=None, **kwargs):

Create default inversion mesh.

Inversion mesh for traveltime inversion does not need boundary region.

Args
----
data: DataContainer
    Data container to read sensors from.

Keyword Args
------------
Forwarded to `:py:func:pygimli.meshtools.createParaMesh`

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.setMesh (pygimli/frameworks/methodManager.py, line 795)]
signature: def setMesh(self, mesh, **kwargs):

Set a mesh and distribute it to the forward operator.

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.applyMesh (pygimli/frameworks/methodManager.py, line 801)]
signature: def applyMesh(self, mesh, ignoreRegionManager=False, **kwargs):

Pass the mesh along to the forward operator.

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.invert (pygimli/frameworks/methodManager.py, line 809)]
signature: def invert(self, data=None, mesh=None, startModel=None, **kwargs):

Run the full inversion.

Parameters
----------
data: pg.DataContainer

mesh: :gimliapi:`GIMLI::Mesh` [None]

startModel: float | iterable [None]

    If set to None fop.createDefaultStartModel(dataValues) is called.

Keyword Arguments
-----------------
zWeight : float [None]
    Set zWeight or use defaults from regionManager.

correlationLengths : [float, float, float]
    Correlation lengths for geostatistical regularization

dip : float
    rotation axis between first and last dimension (x and z)

strike : float
    rotation axis between first and second dimension (x and y)

limits: [float, float]
    lower and upper value bounds for logarithmic transformation

Al other are forwarded to Inversion.run

Returns
-------
model : array
    Model mapped for match the paraDomain Cell markers.
    The calculated model vector (unmapped) is in self.fw.model.

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.showFit (pygimli/frameworks/methodManager.py, line 892)]
signature: def showFit(self, axs=None, **kwargs):

Show data and the inversion result model response.

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.coverage (pygimli/frameworks/methodManager.py, line 935)]
signature: def coverage(self):

Coverage vector considering the logarithmic transformation.

[docstring: pygimli.frameworks.methodManager.MeshMethodManager.standardizedCoverage (pygimli/frameworks/methodManager.py, line 944)]
signature: def standardizedCoverage(self, threshold=0.01):

Standardized coverage vector (0|1) using thresholding.

[docstring: pygimli.frameworks.methodManager.PetroInversionManager (pygimli/frameworks/methodManager.py, line 949)]
signature: class PetroInversionManager(MeshMethodManager):

Class for petrophysical inversion (s. Rücker et al. 2017).

[docstring: pygimli.frameworks.methodManager.PetroInversionManager.__init__ (pygimli/frameworks/methodManager.py, line 952)]
signature: def __init__(self, petro, mgr=None, **kwargs):

Initialize instance with manager and petrophysical relation.

[docstring: pygimli.frameworks.methodManager.JointPetroInversionManager (pygimli/frameworks/methodManager.py, line 977)]
signature: class JointPetroInversionManager(MeshMethodManager):

Joint inversion targeting at the same parameter through petrophysics.

This is just syntactic sugar for the combination of
:py:mod:`pygimli.frameworks.PetroModelling` and
:py:mod:`pygimli.frameworks.JointModelling`.

[docstring: pygimli.frameworks.methodManager.JointPetroInversionManager.__init__ (pygimli/frameworks/methodManager.py, line 985)]
signature: def __init__(self, petros, mgrs):

Initialize with lists of managers and transformations.

[docstring: pygimli.frameworks.methodManager.JointPetroInversionManager.checkError (pygimli/frameworks/methodManager.py, line 997)]
signature: def checkError(self, err, data=None):

Collect error values.

[docstring: pygimli.frameworks.methodManager.JointPetroInversionManager.checkData (pygimli/frameworks/methodManager.py, line 1009)]
signature: def checkData(self, data):

Collect data values.

[docstring: pygimli.frameworks.methodManager.JointPetroInversionManager.invert (pygimli/frameworks/methodManager.py, line 1024)]
signature: def invert(self, data, **kwargs):

Run inversion.
