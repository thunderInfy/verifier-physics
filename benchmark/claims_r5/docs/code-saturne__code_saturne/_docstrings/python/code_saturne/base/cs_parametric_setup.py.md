# Docstrings from python/code_saturne/base/cs_parametric_setup.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.base.cs_parametric_setup (python/code_saturne/base/cs_parametric_setup.py, line 1)]
signature: module python.code_saturne.base.cs_parametric_setup

Update XML file with common parametric arguments.

[docstring: python.code_saturne.base.cs_parametric_setup.arg_parser (python/code_saturne/base/cs_parametric_setup.py, line 36)]
signature: def arg_parser(argv):

Build argument parser for command line arguments.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter (python/code_saturne/base/cs_parametric_setup.py, line 97)]
signature: class case_setup_filter(object):

Class to modify a code_saturne xml file

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.__init__ (python/code_saturne/base/cs_parametric_setup.py, line 104)]
signature: def __init__(self, case=None, pkg=None):

Constructor.
@param case: XML case object
@param pkg: package

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.initMeshModel (python/code_saturne/base/cs_parametric_setup.py, line 135)]
signature: def initMeshModel(self):

Initialize the SolutionDomainModel

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.initOutputModel (python/code_saturne/base/cs_parametric_setup.py, line 146)]
signature: def initOutputModel(self):

Method to initialize the outputModel data structure which handles
output parameters including monitoring points

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.initBcModel (python/code_saturne/base/cs_parametric_setup.py, line 157)]
signature: def initBcModel(self):

Initialize the BC model

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.initBndModel (python/code_saturne/base/cs_parametric_setup.py, line 168)]
signature: def initBndModel(self):

Initialize the boundary model.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.initRestartModel (python/code_saturne/base/cs_parametric_setup.py, line 179)]
signature: def initRestartModel(self):

Initialize the restart model

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.initTimeStepModel (python/code_saturne/base/cs_parametric_setup.py, line 190)]
signature: def initTimeStepModel(self):

Initialize the time step model.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.initNotebookModel (python/code_saturne/base/cs_parametric_setup.py, line 204)]
signature: def initNotebookModel(self):

Initialize the notebook model.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.initNumParamModel (python/code_saturne/base/cs_parametric_setup.py, line 215)]
signature: def initNumParamModel(self):

Initialize the numerical parameters model

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.initNumParamEquationModel (python/code_saturne/base/cs_parametric_setup.py, line 225)]
signature: def initNumParamEquationModel(self):

Initialize the numerical parameters equation model

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.cleanMeshList (python/code_saturne/base/cs_parametric_setup.py, line 235)]
signature: def cleanMeshList(self):

Empty mesh list.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.addMesh (python/code_saturne/base/cs_parametric_setup.py, line 246)]
signature: def addMesh(self, mesh, path=None):

Add a mesh to the xml file.
@param mesh : name of the mesh file
@param path : path to the mesh file if file is not in MESH folder.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setMeshInput (python/code_saturne/base/cs_parametric_setup.py, line 258)]
signature: def setMeshInput(self, mesh_input):

Define a mesh input as mesh to use.
@param mesh_input : name/path of mesh_input file

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.rotateMesh (python/code_saturne/base/cs_parametric_setup.py, line 270)]
signature: def rotateMesh(self, rotationAngle):

Define a mesh rotation operation
@param rotationAngle : angle of rotation.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.defineProbesFromCSV (python/code_saturne/base/cs_parametric_setup.py, line 281)]
signature: def defineProbesFromCSV(self, probes_file):

Method to add probes based on a csv file
@param probes_file: file containing the coordinates of the probes
to add.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.defineProbeFromCoordinates (python/code_saturne/base/cs_parametric_setup.py, line 293)]
signature: def defineProbeFromCoordinates(self, x, y, z):

Add a probe using coordinates.
@param x: first coordinate
@param y: second coordinate
@param z: third coordinate

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.removeExistingProbes (python/code_saturne/base/cs_parametric_setup.py, line 306)]
signature: def removeExistingProbes(self):

Remove all existing probes in an xml file

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setProbesFrequency (python/code_saturne/base/cs_parametric_setup.py, line 319)]
signature: def setProbesFrequency(self, time_freq=None, iter_freq=None):

Modify the output frequency of monitoring points.
@param time_freq: set physical time frequency in [s]
@param iter_freq: set iteration frequency in [iter]

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setBcType (python/code_saturne/base/cs_parametric_setup.py, line 341)]
signature: def setBcType(self, bc_label, new_type):

Set boundary condition type.
@param bc_label: name of the boundary condition
@param new_type: boundary condition type.
                 Examples: 'inlet', 'wall'

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setBcLocalization (python/code_saturne/base/cs_parametric_setup.py, line 355)]
signature: def setBcLocalization(self, bc_label, localization):

Set selection criteria for the boundary definition.
@param bc_label: name of the boundary condition.
@param localization : selection criteria.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.getBoundary (python/code_saturne/base/cs_parametric_setup.py, line 368)]
signature: def getBoundary(self, bc_label, bc_type):

Get boundary object based on name and type.
@param bc_label: name of the boundary condition
@param bc_type : boundary condition type (inlet, wall)

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setInletVelocity (python/code_saturne/base/cs_parametric_setup.py, line 383)]
signature: def setInletVelocity(self, bc_label, vel):

Set velocity value on an inlet.
@param bc_label: name of the boundary condition
@param vel     : value to set

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setInletScalar (python/code_saturne/base/cs_parametric_setup.py, line 400)]
signature: def setInletScalar(self, bc_label, scalar_name, val):

Set scalar injection value on an inlet
@param bc_label   : name of the boundary condition
@param scalar_name: scalar name
@param val        : value to set

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setRestartPath (python/code_saturne/base/cs_parametric_setup.py, line 415)]
signature: def setRestartPath(self, checkpoint_path):

Set restart path in xml file.
@param path: path to checkpoint folder

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setDifferentRestartMesh (python/code_saturne/base/cs_parametric_setup.py, line 426)]
signature: def setDifferentRestartMesh(self):

Allow a different mesh for restart data than the one used for current
computation.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.removeRestartPath (python/code_saturne/base/cs_parametric_setup.py, line 437)]
signature: def removeRestartPath(self):

Remove restart option from xml file

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setTimeIterationsNumber (python/code_saturne/base/cs_parametric_setup.py, line 448)]
signature: def setTimeIterationsNumber(self, n_iter):

Set simulation stop criterion to a given number of iterations.
@param n_iter: number of iterations to compute.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setMaxTime (python/code_saturne/base/cs_parametric_setup.py, line 459)]
signature: def setMaxTime(self, t_max):

Set simulation stop criterion to a given physical time.
@param t_max: physical time to achieve.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setTimeStep (python/code_saturne/base/cs_parametric_setup.py, line 470)]
signature: def setTimeStep(self, dt):

Set the computation time step value.
@param dt: time step value

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setUnsteadySimulation (python/code_saturne/base/cs_parametric_setup.py, line 481)]
signature: def setUnsteadySimulation(self):

Define unsteady simulation.

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.changeNotebookParameter (python/code_saturne/base/cs_parametric_setup.py, line 491)]
signature: def changeNotebookParameter(self, name, val):

Change the value of a notebook parameter.
@param name : name of the parameter
@param val  : new value to assign

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setGradientReconstruction (python/code_saturne/base/cs_parametric_setup.py, line 506)]
signature: def setGradientReconstruction(self, imrgra):

Set gradient reconstruction method.
@param imrgra : Method indicator (int)

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.setBlendingFactor (python/code_saturne/base/cs_parametric_setup.py, line 517)]
signature: def setBlendingFactor(self, varName, blencv):

Set the blending factor for a given variable.
@param varName : name of the variable
@param blencv  : Blending factor value

[docstring: python.code_saturne.base.cs_parametric_setup.case_setup_filter.find_nearest_checkpoint (python/code_saturne/base/cs_parametric_setup.py, line 530)]
signature: def find_nearest_checkpoint(self, search_path, restart_time):

Find inside a checkpoint folder the restart file which time
is closest (and smaller) to a given value.
@param search_path : path to checkpoint folder
@param restart_time: restart time which is sought for

[docstring: python.code_saturne.base.cs_parametric_setup.update_case_model (python/code_saturne/base/cs_parametric_setup.py, line 581)]
signature: def update_case_model(case, options, pkg, case_name=None):

Update a Case model in memory with given options
