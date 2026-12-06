# Docstrings from pygimli/frameworks/timelapse.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling (pygimli/frameworks/timelapse.py, line 8)]
signature: class MultiFrameModelling(MeshModelling):

Full frame (multiple fop parallel) forward modelling.

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.__init__ (pygimli/frameworks/timelapse.py, line 11)]
signature: def __init__(self, modellingOperator, scalef=1.0, **ini):

Init class and jacobian matrix.

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.setData (pygimli/frameworks/timelapse.py, line 23)]
signature: def setData(self, data, modellingOperator=None, **ini):

Distribute the data containers amongst the fops.

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.setMeshPost (pygimli/frameworks/timelapse.py, line 35)]
signature: def setMeshPost(self, mesh):

Set mesh to all forward operators.

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.setDefaultBackground (pygimli/frameworks/timelapse.py, line 44)]
signature: def setDefaultBackground(self):

Set the default background behaviour.

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.parameterCount (pygimli/frameworks/timelapse.py, line 57)]
signature: def parameterCount(self):

Return number of parameters.

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.prepareJacobian (pygimli/frameworks/timelapse.py, line 65)]
signature: def prepareJacobian(self):

Build up Jacobian block matrix (once the sizes are known).

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.createConstraints (pygimli/frameworks/timelapse.py, line 82)]
signature: def createConstraints(self, C=None):

Create constraint matrix (special type for this).

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.response (pygimli/frameworks/timelapse.py, line 104)]
signature: def response(self, model):

Forward response.

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.createJacobian (pygimli/frameworks/timelapse.py, line 110)]
signature: def createJacobian(self, model):

Create Jacobian matrix.

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.createDefaultStartModel (pygimli/frameworks/timelapse.py, line 116)]
signature: def createDefaultStartModel(self):

Create standard starting model.

[docstring: pygimli.frameworks.timelapse.MultiFrameModelling.createStartModel (pygimli/frameworks/timelapse.py, line 120)]
signature: def createStartModel(self, dataVals):

Create a starting model from mean data values.
