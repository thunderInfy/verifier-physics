# Docstrings from pygimli/frameworks/modelling.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.frameworks.modelling (pygimli/frameworks/modelling.py, line 1)]
signature: module pygimli.frameworks.modelling

pyGIMLi Modelling Frameworks.

[docstring: pygimli.frameworks.modelling.Modelling (pygimli/frameworks/modelling.py, line 35)]
signature: class Modelling(pg.core.ModellingBase):

Abstract Forward Operator.

Abstract Forward Operator, i.e. base class for deriving forward operators
that are or that use a Modelling instance.

Todo
----
    * Doc:
        - describe members (model transformation,
                            dictionary of region properties)
    * think about splitting all mesh related into MeshModelling
    * clarify difference: setData(array|DC), setDataContainer(DC),
                          setDataValues(array)
    * clarify dataSpace(comp. ModelSpace):
        The unique spatial or temporal origin of a datapoint
        (time, coordinates, receiver/transmitter indices, counter)
        - Every inversion needs, dataValues and dataSpace
        - DataContainer contain, dataValues and dataSpace
        - initialize both with initDataSpace(), initModelSpace
    * createJacobian should also return J

[docstring: pygimli.frameworks.modelling.Modelling.__init__ (pygimli/frameworks/modelling.py, line 58)]
signature: def __init__(self, **kwargs):

Initialize.

Attributes
----------
fop : pg.frameworks.Modelling

data : pg.DataContainer

modelTrans : [pg.trans.TransLog()]

Keyword Arguments
-----------------
**kwargs:
    fop: Modelling

[docstring: pygimli.frameworks.modelling.Modelling.__hash__ (pygimli/frameworks/modelling.py, line 92)]
signature: def __hash__(self):

Create a hash for Method Manager.

[docstring: pygimli.frameworks.modelling.Modelling.Sx (pygimli/frameworks/modelling.py, line 101)]
signature: def Sx(self, x):

Right-hand side multiplication of Jacobian J*x.

By default, uses self.jacobian().mult(x)
Overwrite for efficient use with gradient-type inversion.

[docstring: pygimli.frameworks.modelling.Modelling.STy (pygimli/frameworks/modelling.py, line 110)]
signature: def STy(self, y):

Right-hand side multiplication of Jacobian J.T*y.

By default, uses self.jacobian().transMult(x)
Overwrite for efficient use with gradient-type inversion.

[docstring: pygimli.frameworks.modelling.Modelling.__call__ (pygimli/frameworks/modelling.py, line 119)]
signature: def __call__(self, *args, **kwargs):

Call forward operator.

[docstring: pygimli.frameworks.modelling.Modelling.fop (pygimli/frameworks/modelling.py, line 125)]
signature: def fop(self):

Forward operator.

[docstring: pygimli.frameworks.modelling.Modelling.fop (pygimli/frameworks/modelling.py, line 131)]
signature: def fop(self, fop):

Set forward operator.

[docstring: pygimli.frameworks.modelling.Modelling.data (pygimli/frameworks/modelling.py, line 142)]
signature: def data(self):

Return data.

[docstring: pygimli.frameworks.modelling.Modelling.data (pygimli/frameworks/modelling.py, line 148)]
signature: def data(self, d):

Set data (short property setter).

[docstring: pygimli.frameworks.modelling.Modelling.setData (pygimli/frameworks/modelling.py, line 153)]
signature: def setData(self, data):

Set data (actual version).

[docstring: pygimli.frameworks.modelling.Modelling.setDataPost (pygimli/frameworks/modelling.py, line 161)]
signature: def setDataPost(self, data):

Call when the dataContainer has been set successfully.

[docstring: pygimli.frameworks.modelling.Modelling.setDataContainer (pygimli/frameworks/modelling.py, line 166)]
signature: def setDataContainer(self, data):

Set Data container.

[docstring: pygimli.frameworks.modelling.Modelling.modelTrans (pygimli/frameworks/modelling.py, line 179)]
signature: def modelTrans(self):

Return model transformation.

[docstring: pygimli.frameworks.modelling.Modelling.modelTrans (pygimli/frameworks/modelling.py, line 188)]
signature: def modelTrans(self, tm):

Set model transformation.

[docstring: pygimli.frameworks.modelling.Modelling.regionManager (pygimli/frameworks/modelling.py, line 196)]
signature: def regionManager(self):

Region manager.

[docstring: pygimli.frameworks.modelling.Modelling.parameterCount (pygimli/frameworks/modelling.py, line 207)]
signature: def parameterCount(self):

Return parameter count.

[docstring: pygimli.frameworks.modelling.Modelling.ensureContent (pygimli/frameworks/modelling.py, line 216)]
signature: def ensureContent(self):

Whatever this is.

[docstring: pygimli.frameworks.modelling.Modelling.initModelSpace (pygimli/frameworks/modelling.py, line 221)]
signature: def initModelSpace(self, **kwargs):

TODO.

[docstring: pygimli.frameworks.modelling.Modelling.createDefaultStartModel (pygimli/frameworks/modelling.py, line 226)]
signature: def createDefaultStartModel(self, dataVals):

Create the default startmodel as the median of the data values.

[docstring: pygimli.frameworks.modelling.Modelling.createStartModel (pygimli/frameworks/modelling.py, line 231)]
signature: def createStartModel(self, dataVals=None):

Create the default startmodel as the median of the data values.

Overwriting might be a good idea.
Its used by inversion to create a valid startmodel if there are
no starting values from the regions.

[docstring: pygimli.frameworks.modelling.Modelling.clearRegionProperties (pygimli/frameworks/modelling.py, line 247)]
signature: def clearRegionProperties(self):

Clear all region parameter.

[docstring: pygimli.frameworks.modelling.Modelling.regionProperties (pygimli/frameworks/modelling.py, line 253)]
signature: def regionProperties(self, regionNr=None):

Return dictionary of all properties for region number regionNr.

[docstring: pygimli.frameworks.modelling.Modelling.setRegionProperties (pygimli/frameworks/modelling.py, line 265)]
signature: def setRegionProperties(self, regionNr, **kwargs):

Set region properties. regionNr can be '*' for all regions.

    startModel=None, limits=None, trans=None,
    cType=None, zWeight=None, modelControl=None,
    background=None, fix=None, single=None,
    correlationLengths=None, dip=None, strike=None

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

[docstring: pygimli.frameworks.modelling.Modelling.setInterRegionCoupling (pygimli/frameworks/modelling.py, line 334)]
signature: def setInterRegionCoupling(self, region1, region2, weight=1.0):

Set the weighting for constraints across regions.

[docstring: pygimli.frameworks.modelling.Modelling._applyRegionProperties (pygimli/frameworks/modelling.py, line 348)]
signature: def _applyRegionProperties(self):

Apply the region properties from dictionary into the region man.

[docstring: pygimli.frameworks.modelling.Modelling.setDataSpace (pygimli/frameworks/modelling.py, line 407)]
signature: def setDataSpace(self, **kwargs):

Set data space, e.g., DataContainer, times, coordinates.

[docstring: pygimli.frameworks.modelling.Modelling.estimateError (pygimli/frameworks/modelling.py, line 421)]
signature: def estimateError(self, data, **kwargs):

Create data error fallback when the data error is not known.

Should be implemented method-specific.

[docstring: pygimli.frameworks.modelling.Modelling.drawModel (pygimli/frameworks/modelling.py, line 430)]
signature: def drawModel(self, ax, model, **kwargs):

Draw a model into a given axis.

[docstring: pygimli.frameworks.modelling.Modelling.drawData (pygimli/frameworks/modelling.py, line 439)]
signature: def drawData(self, ax, data, **kwargs):

Draw data into a given axis.

[docstring: pygimli.frameworks.modelling.LinearModelling (pygimli/frameworks/modelling.py, line 448)]
signature: class LinearModelling(Modelling):

Modelling class for linearized problems with a given matrix.

[docstring: pygimli.frameworks.modelling.LinearModelling.__init__ (pygimli/frameworks/modelling.py, line 451)]
signature: def __init__(self, A):

Initialize by storing the (reference to the) matrix.

[docstring: pygimli.frameworks.modelling.LinearModelling.response (pygimli/frameworks/modelling.py, line 457)]
signature: def response(self, model):

Linearized forward modelling by matrix-vector product.

[docstring: pygimli.frameworks.modelling.LinearModelling.createJacobian (pygimli/frameworks/modelling.py, line 461)]
signature: def createJacobian(self, model):

Do not compute a jacobian (linear).

[docstring: pygimli.frameworks.modelling.LinearModelling.parameterCount (pygimli/frameworks/modelling.py, line 466)]
signature: def parameterCount(self):

Define the number of parameters from the matrix size.

[docstring: pygimli.frameworks.modelling.Block1DModelling (pygimli/frameworks/modelling.py, line 471)]
signature: class Block1DModelling(Modelling):

General forward operator for 1D layered models.

Model space: [thickness_i, parameter_jk],
with i = 0 - nLayers-1, j = (0 .. nLayers), k=(0 .. nPara)

[docstring: pygimli.frameworks.modelling.Block1DModelling.__init__ (pygimli/frameworks/modelling.py, line 478)]
signature: def __init__(self, nPara=1, nLayers=4, **kwargs):

Initialize by setting up model space from layers and parameters.

Parameters
----------
nLayers : int [4]
    Number of layers.
nPara : int [1]
    Number of parameters per layer
    (e.g. nPara=2 for resistivity and phase)

[docstring: pygimli.frameworks.modelling.Block1DModelling.nPara (pygimli/frameworks/modelling.py, line 497)]
signature: def nPara(self):

Number of parameters.

[docstring: pygimli.frameworks.modelling.Block1DModelling.nLayers (pygimli/frameworks/modelling.py, line 502)]
signature: def nLayers(self):

Number of layers.

[docstring: pygimli.frameworks.modelling.Block1DModelling.nLayers (pygimli/frameworks/modelling.py, line 507)]
signature: def nLayers(self, nLayers):

Set number of layers.

[docstring: pygimli.frameworks.modelling.Block1DModelling.initModelSpace (pygimli/frameworks/modelling.py, line 511)]
signature: def initModelSpace(self, nLayers):

Set number of layers for the 1D block model.

[docstring: pygimli.frameworks.modelling.Block1DModelling.drawModel (pygimli/frameworks/modelling.py, line 532)]
signature: def drawModel(self, ax, model, **kwargs):

Draw model into a given axis.

[docstring: pygimli.frameworks.modelling.Block1DModelling.drawData (pygimli/frameworks/modelling.py, line 542)]
signature: def drawData(self, ax, data, err=None, label=None, **kwargs):

Draw the data by default method.

Probably ugly and you should overwrite it in your derived class.
Modelling creates the data and should know best how to draw them.

[docstring: pygimli.frameworks.modelling.MeshModelling (pygimli/frameworks/modelling.py, line 569)]
signature: class MeshModelling(Modelling):

Modelling class with a mesh discretization.

[docstring: pygimli.frameworks.modelling.MeshModelling.__init__ (pygimli/frameworks/modelling.py, line 572)]
signature: def __init__(self, **kwargs):

Initialise the mesh-based modelling operator.

Parameters
----------
**kwargs :
    Forwarded to :class:`Modelling`.

[docstring: pygimli.frameworks.modelling.MeshModelling.__hash__ (pygimli/frameworks/modelling.py, line 591)]
signature: def __hash__(self):

Return unique hash for caching.

[docstring: pygimli.frameworks.modelling.MeshModelling.paraDomain (pygimli/frameworks/modelling.py, line 597)]
signature: def paraDomain(self):

Return parameter (inverse) mesh.

[docstring: pygimli.frameworks.modelling.MeshModelling.setCustomConstraints (pygimli/frameworks/modelling.py, line 608)]
signature: def setCustomConstraints(self, C):

Set custom constraints matrix for lazy evaluation.

To remove them set it to 'None' again.

[docstring: pygimli.frameworks.modelling.MeshModelling.createConstraints (pygimli/frameworks/modelling.py, line 616)]
signature: def createConstraints(self):

Create constraint matrix.

[docstring: pygimli.frameworks.modelling.MeshModelling.paraModel (pygimli/frameworks/modelling.py, line 652)]
signature: def paraModel(self, model):

Return parameter model, i.e. model mapped back with cell markers.

[docstring: pygimli.frameworks.modelling.MeshModelling.ensureContent (pygimli/frameworks/modelling.py, line 663)]
signature: def ensureContent(self):

Ensure there is a valid initialized mesh.

Initialization means the cell marker are recounted and/or there was a
mesh refinement or boundary enlargement, all to fit the needs for the
method-depending forward problem.

[docstring: pygimli.frameworks.modelling.MeshModelling.setMeshPost (pygimli/frameworks/modelling.py, line 674)]
signature: def setMeshPost(self, mesh):

Set mesh, called when the mesh has been set successfully.

Might be overwritten by child classes.

[docstring: pygimli.frameworks.modelling.MeshModelling.createRefinedFwdMesh (pygimli/frameworks/modelling.py, line 682)]
signature: def createRefinedFwdMesh(self, mesh):

Refine the current mesh for higher accuracy.

This is called automatic when accessing self.mesh() so it ensures any
effect of changing region properties (background, single).

[docstring: pygimli.frameworks.modelling.MeshModelling.createFwdMesh_ (pygimli/frameworks/modelling.py, line 701)]
signature: def createFwdMesh_(self):

Create forward mesh.

[docstring: pygimli.frameworks.modelling.MeshModelling.mesh (pygimli/frameworks/modelling.py, line 726)]
signature: def mesh(self):

Return currently used mesh.

[docstring: pygimli.frameworks.modelling.MeshModelling.setMesh (pygimli/frameworks/modelling.py, line 736)]
signature: def setMesh(self, mesh, ignoreRegionManager=False):

Set mesh and specify whether region manager can be ignored.

[docstring: pygimli.frameworks.modelling.MeshModelling.setDefaultBackground (pygimli/frameworks/modelling.py, line 759)]
signature: def setDefaultBackground(self):

Set the lowest region to background if several exist.

[docstring: pygimli.frameworks.modelling.MeshModelling.drawModel (pygimli/frameworks/modelling.py, line 770)]
signature: def drawModel(self, ax, model, **kwargs):

Draw the model as mesh-based distribution.

[docstring: pygimli.frameworks.modelling.PetroModelling (pygimli/frameworks/modelling.py, line 820)]
signature: class PetroModelling(MeshModelling):

Combine petrophysical relation with the modelling class f(p).

Combine petrophysical relation :math:`p(m)` with a modelling class
:math:`f(p)` to invert for the petrophysical model :math:`p` instead
of the geophysical model :math:`m`.

:math:`p` be the petrophysical model, e.g., porosity, saturation, ...
:math:`m` be the geophysical model, e.g., slowness, resistivity, ...

[docstring: pygimli.frameworks.modelling.PetroModelling.__init__ (pygimli/frameworks/modelling.py, line 831)]
signature: def __init__(self, fop, petro, **kwargs):

Save forward class and transformation, create Jacobian matrix.

[docstring: pygimli.frameworks.modelling.PetroModelling.petro (pygimli/frameworks/modelling.py, line 847)]
signature: def petro(self):

Petrophysical model transformation.

[docstring: pygimli.frameworks.modelling.PetroModelling.setMeshPost (pygimli/frameworks/modelling.py, line 851)]
signature: def setMeshPost(self, mesh):

Set mesh after init.

[docstring: pygimli.frameworks.modelling.PetroModelling.setDataPost (pygimli/frameworks/modelling.py, line 855)]
signature: def setDataPost(self, data):

Set data after init.

[docstring: pygimli.frameworks.modelling.PetroModelling.createStartModel (pygimli/frameworks/modelling.py, line 859)]
signature: def createStartModel(self, data):

Use inverse transformation to get m(p) for the starting model.

[docstring: pygimli.frameworks.modelling.PetroModelling.response (pygimli/frameworks/modelling.py, line 865)]
signature: def response(self, model):

Use transformation to get p(m) and compute response f(p).

[docstring: pygimli.frameworks.modelling.PetroModelling.createJacobian (pygimli/frameworks/modelling.py, line 871)]
signature: def createJacobian(self, model):

Fill the individual jacobian matrices.

J = dF(m) / dm = dF(m) / dp  * dp / dm

[docstring: pygimli.frameworks.modelling.JointModelling (pygimli/frameworks/modelling.py, line 889)]
signature: class JointModelling(MeshModelling):

Cumulative (joint) forward operator.

[docstring: pygimli.frameworks.modelling.JointModelling.__init__ (pygimli/frameworks/modelling.py, line 892)]
signature: def __init__(self, fopList):

Initialize with lists of forward operators.

[docstring: pygimli.frameworks.modelling.JointModelling.createStartModel (pygimli/frameworks/modelling.py, line 903)]
signature: def createStartModel(self, data):

Use inverse transformation to get m(p) for the starting model.

[docstring: pygimli.frameworks.modelling.JointModelling.response (pygimli/frameworks/modelling.py, line 909)]
signature: def response(self, model):

Concatenate responses for all fops.

[docstring: pygimli.frameworks.modelling.JointModelling.createJacobian (pygimli/frameworks/modelling.py, line 916)]
signature: def createJacobian(self, model):

Fill the individual Jacobian matrices.

[docstring: pygimli.frameworks.modelling.JointModelling.setData (pygimli/frameworks/modelling.py, line 922)]
signature: def setData(self, data):

Distribute list of data to the forward operators.

[docstring: pygimli.frameworks.modelling.JointModelling.setMesh (pygimli/frameworks/modelling.py, line 935)]
signature: def setMesh(self, mesh, **kwargs):

Set the parameter mesh to all fops.

[docstring: pygimli.frameworks.modelling.LCModelling (pygimli/frameworks/modelling.py, line 947)]
signature: class LCModelling(Modelling):

2D Laterally constrained (LC) modelling.

2D Laterally constrained (LC) modelling based on BlockMatrices.

[docstring: pygimli.frameworks.modelling.LCModelling.__init__ (pygimli/frameworks/modelling.py, line 953)]
signature: def __init__(self, fop, **kwargs):

Parameters: fop class .

[docstring: pygimli.frameworks.modelling.LCModelling.setDataBasis (pygimli/frameworks/modelling.py, line 967)]
signature: def setDataBasis(self, **kwargs):

Set homogeneous data basis.

Set a common data basis to all forward operators.
If you want individual you need to set them manually.

[docstring: pygimli.frameworks.modelling.LCModelling.initModelSpace (pygimli/frameworks/modelling.py, line 976)]
signature: def initModelSpace(self, nLayers):

Initialize model space.

[docstring: pygimli.frameworks.modelling.LCModelling.createDefaultStartModel (pygimli/frameworks/modelling.py, line 981)]
signature: def createDefaultStartModel(self, models):

Create default starting model.

[docstring: pygimli.frameworks.modelling.LCModelling.response (pygimli/frameworks/modelling.py, line 988)]
signature: def response(self, par):

Cut together forward responses of all soundings.

[docstring: pygimli.frameworks.modelling.LCModelling.createJacobian (pygimli/frameworks/modelling.py, line 1000)]
signature: def createJacobian(self, par):

Create Jacobian matrix by creating individual Jacobians.

[docstring: pygimli.frameworks.modelling.LCModelling.createParametrization (pygimli/frameworks/modelling.py, line 1007)]
signature: def createParametrization(self, nSoundings, nLayers=4, nPar=1):

Create LCI mesh and suitable constraints information.

Parameters
----------
nLayers : int
    Numbers of depth layers

nSoundings : int
    Numbers of 1D measurements to laterally constrain

nPar : int
    Numbers of independent parameter types,
    e.g., nPar = 1 for VES (invert for resisitivies),
    nPar = 2 for VESC (invert for resisitivies and phases)

[docstring: pygimli.frameworks.modelling.LCModelling.initJacobian (pygimli/frameworks/modelling.py, line 1055)]
signature: def initJacobian(self, dataVals, nLayers, nPar=None):

Initialize Jacobian matrix.

Parameters
----------
dataVals : ndarray | RMatrix | list
    Data values of size (nSounding x Data per sounding).
    All data per sounding need to be equal in length.
    If they don't fit into a matrix use list of sounding data.

[docstring: pygimli.frameworks.modelling.LCModelling.drawModel (pygimli/frameworks/modelling.py, line 1108)]
signature: def drawModel(self, ax, model, **kwargs):

Draw models as stitched 1D model section.

[docstring: pygimli.frameworks.modelling.ParameterModelling (pygimli/frameworks/modelling.py, line 1117)]
signature: class ParameterModelling(Modelling):

Model with symbolic parameter names instead of numbers.

[docstring: pygimli.frameworks.modelling.ParameterModelling.__init__ (pygimli/frameworks/modelling.py, line 1120)]
signature: def __init__(self, funct=None, **kwargs):

Initialize, optionally with given function.

[docstring: pygimli.frameworks.modelling.ParameterModelling.params (pygimli/frameworks/modelling.py, line 1133)]
signature: def params(self):

Return number of parameters.

[docstring: pygimli.frameworks.modelling.ParameterModelling._initFunction (pygimli/frameworks/modelling.py, line 1137)]
signature: def _initFunction(self, funct):

Init any function and interpret possible args and kwargs.

[docstring: pygimli.frameworks.modelling.ParameterModelling.response (pygimli/frameworks/modelling.py, line 1159)]
signature: def response(self, params):

Compute and return model response.

[docstring: pygimli.frameworks.modelling.ParameterModelling.setRegionProperties (pygimli/frameworks/modelling.py, line 1170)]
signature: def setRegionProperties(self, k, **kwargs):

Set Region Properties by parameter name.

[docstring: pygimli.frameworks.modelling.ParameterModelling.addParameter (pygimli/frameworks/modelling.py, line 1177)]
signature: def addParameter(self, name, id=None, **kwargs):

Add a parameter.

[docstring: pygimli.frameworks.modelling.ParameterModelling.drawModel (pygimli/frameworks/modelling.py, line 1186)]
signature: def drawModel(self, ax, model):

Draw model.

[docstring: pygimli.frameworks.modelling.PriorModelling (pygimli/frameworks/modelling.py, line 1194)]
signature: class PriorModelling(MeshModelling):

Forward operator for grabbing values out of a mesh (prior data).

[docstring: pygimli.frameworks.modelling.PriorModelling.__init__ (pygimli/frameworks/modelling.py, line 1197)]
signature: def __init__(self, mesh=None, pos=None, **kwargs):

Init with mesh and some positions that are converted into ids.

[docstring: pygimli.frameworks.modelling.PriorModelling.setMesh (pygimli/frameworks/modelling.py, line 1204)]
signature: def setMesh(self, mesh):

Set mesh, save index vector and compute Jacobian.

[docstring: pygimli.frameworks.modelling.PriorModelling.response (pygimli/frameworks/modelling.py, line 1223)]
signature: def response(self, model):

Return values at the indexed cells.

[docstring: pygimli.frameworks.modelling.PriorModelling.createJacobian (pygimli/frameworks/modelling.py, line 1227)]
signature: def createJacobian(self, model):

Do nothing (linear).

[docstring: pygimli.frameworks.modelling.PriorModelling.createRefinedFwdMesh (pygimli/frameworks/modelling.py, line 1231)]
signature: def createRefinedFwdMesh(self, mesh):

Create refined forward mesh: do nothing here to prevent this.
