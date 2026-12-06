# Docstrings from pygimli/physics/ert/ertModelling.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.ert.ertModelling (pygimli/physics/ert/ertModelling.py, line 1)]
signature: module pygimli.physics.ert.ertModelling

ERT modelling operator classes.

* abstract base class providing a plotting function
* standard BERT modelling class using pygimli.core (C++) functionality
* 2.5D non-optimized totalfield forward operator for ERT (reference)

[docstring: pygimli.physics.ert.ertModelling.ERTModellingBase (pygimli/physics/ert/ertModelling.py, line 16)]
signature: class ERTModellingBase(MeshModelling):

Modelling base class for ERT modelling.

[docstring: pygimli.physics.ert.ertModelling.ERTModellingBase.drawData (pygimli/physics/ert/ertModelling.py, line 22)]
signature: def drawData(self, ax, data=None, **kwargs):

Draw data on given axes.

Args
----
ax: MPL Axe
    Axes instance to draw into.
data: iterable | :py:func:pygimli.pyhsics.ert.DataContainer`
    Datavalues to draw

    * data is array, taken as values and draw on self.data structure
    * data is Datacontainer, draw data['rhoa'] on data structure
    * data is None, draw self.data['rhoa'] on self.data structure

Keyword Args
------------
vals: iterable
    Draw vals on self.data structure if no data are given.

Remaining kwargs are forwarded to
:py:func:pygimli.pyhsics.ert.showERTData`

[docstring: pygimli.physics.ert.ertModelling.ERTModellingBase.drawModel (pygimli/physics/ert/ertModelling.py, line 64)]
signature: def drawModel(self, ax, model, **kwargs):

Draw the para domain with option model values.

[docstring: pygimli.physics.ert.ertModelling.ERTModelling (pygimli/physics/ert/ertModelling.py, line 73)]
signature: class ERTModelling(ERTModellingBase):

Forward operator for Electrical Resistivity Tomography.

Note
----
Convention for complex resistiviy inversion:
We want to use logarithm transformation for the imaginary part of model
so we need the startmodel to have positive imaginary parts.
The sign is flipped back to physical correct assumption before we call
the response function.
The Jacobian is calculated with negative imaginary parts and will
be a conjugated complex block matrix for further calculations.

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.__init__ (pygimli/physics/ert/ertModelling.py, line 87)]
signature: def __init__(self, sr=True, verbose=False):

Initialise the ERT forward operator.

Parameters
----------
sr : bool
    If True (default), use the singularity-removal scheme
    (:class:`~pygimli.core.DCSRMultiElectrodeModelling`).
verbose : bool
    Enable verbose output from the core solver.

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.setVerbose (pygimli/physics/ert/ertModelling.py, line 125)]
signature: def setVerbose(self, v):

Set verbosity.

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.setDefaultBackground (pygimli/physics/ert/ertModelling.py, line 131)]
signature: def setDefaultBackground(self):

Set the default background behavior.

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.parameterCount (pygimli/physics/ert/ertModelling.py, line 147)]
signature: def parameterCount(self):

Return number of parameters.

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.createConstraints (pygimli/physics/ert/ertModelling.py, line 152)]
signature: def createConstraints(self, C=None):

Create constraint matrix (special type for this).

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.createStartModel (pygimli/physics/ert/ertModelling.py, line 168)]
signature: def createStartModel(self, dataVals):

Create Starting model for ERT inversion.

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.flipImagPart (pygimli/physics/ert/ertModelling.py, line 188)]
signature: def flipImagPart(self, v):

Flip imaginary port (convention).

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.response (pygimli/physics/ert/ertModelling.py, line 204)]
signature: def response(self, mod):

Forward response (apparent resistivity).

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.createJacobian (pygimli/physics/ert/ertModelling.py, line 221)]
signature: def createJacobian(self, mod):

Compute Jacobian matrix and store but not return.

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.setDataPost (pygimli/physics/ert/ertModelling.py, line 240)]
signature: def setDataPost(self, data):

Set data (at a later stage).

[docstring: pygimli.physics.ert.ertModelling.ERTModelling.setMeshPost (pygimli/physics/ert/ertModelling.py, line 244)]
signature: def setMeshPost(self, mesh):

Set mesh (at a later stage).

[docstring: pygimli.physics.ert.ertModelling.ERTModellingReference (pygimli/physics/ert/ertModelling.py, line 249)]
signature: class ERTModellingReference(ERTModellingBase):

Reference implementation for 2.5D Electrical Resistivity Tomography.

[docstring: pygimli.physics.ert.ertModelling.ERTModellingReference.__init__ (pygimli/physics/ert/ertModelling.py, line 252)]
signature: def __init__(self, **kwargs):

Initialise the reference ERT forward operator.

Parameters
----------
**kwargs :
    Forwarded to :class:`ERTModellingBase`.

[docstring: pygimli.physics.ert.ertModelling.ERTModellingReference.response (pygimli/physics/ert/ertModelling.py, line 272)]
signature: def response(self, model):

Solve forward task and return apparent resistivity for self.mesh.

[docstring: pygimli.physics.ert.ertModelling.ERTModellingReference.createJacobian (pygimli/physics/ert/ertModelling.py, line 347)]
signature: def createJacobian(self, model):

Create Jacobian matrix for model and store it in self.jacobian().

[docstring: pygimli.physics.ert.ertModelling.ERTModellingReference.calcGeometricFactor (pygimli/physics/ert/ertModelling.py, line 413)]
signature: def calcGeometricFactor(self, data):

Calculate geometry factors for a given dataset.

[docstring: pygimli.physics.ert.ertModelling.ERTModellingReference.uAnalytical (pygimli/physics/ert/ertModelling.py, line 429)]
signature: def uAnalytical(self, p, sourcePos, k):

Calculate analytical potential for homogeneous halfspace.

    For sigma = 1 [S m]

[docstring: pygimli.physics.ert.ertModelling.ERTModellingReference.getIntegrationWeights (pygimli/physics/ert/ertModelling.py, line 445)]
signature: def getIntegrationWeights(self, rMin, rMax):

TODO WRITEME.

[docstring: pygimli.physics.ert.ertModelling.ERTModellingReference.mixedBC (pygimli/physics/ert/ertModelling.py, line 464)]
signature: def mixedBC(self, boundary, userData):

Apply mixed boundary conditions.

[docstring: pygimli.physics.ert.ertModelling.ERTModellingReference.pointSource (pygimli/physics/ert/ertModelling.py, line 498)]
signature: def pointSource(self, cell, f, userData):

Define function for the current source term.

:math:`\delta(x-pos), \int f(x) \delta(x-pos)=f(pos)=N(pos)`
    Right hand side entries will be shape functions(pos)

[docstring: pygimli.physics.ert.ertModelling.ERTModellingReference.createRHS (pygimli/physics/ert/ertModelling.py, line 511)]
signature: def createRHS(self, mesh, elecs):

Create right-hand-side vector.
