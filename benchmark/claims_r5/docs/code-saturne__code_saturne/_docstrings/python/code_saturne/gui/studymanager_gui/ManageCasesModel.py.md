# Docstrings from python/code_saturne/gui/studymanager_gui/ManageCasesModel.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 1)]
signature: module python.code_saturne.gui.studymanager_gui.ManageCasesModel

This module manages studies and cases :

This module defines the following classes:
- ManageCasesModel

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.__init__ (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 51)]
signature: def __init__(self, case):

Constructor.

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel._defaultValues (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 65)]
signature: def _defaultValues(self):

Return in a dictionary which contains default values

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.__get_post_script_node__ (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 84)]
signature: def __get_post_script_node__(self, study_name, case_idx, script_idx):

Get post script node for a given script index.
This assumes we are sure the node ies present.

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getCaseList (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 102)]
signature: def getCaseList(self, name):

Get list of case name for a study

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.addCase (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 113)]
signature: def addCase(self, study, name):

Add case name from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.addStudy (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 124)]
signature: def addStudy(self, name):

Add study name from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.loadCases (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 135)]
signature: def loadCases(self, study):

load cases

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.deleteStudy (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 152)]
signature: def deleteStudy(self, study):

delete study name from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.deleteCase (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 166)]
signature: def deleteCase(self, study, idx):

delete case name from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.duplicateCase (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 177)]
signature: def duplicateCase(self, study, idx):

duplicate case name from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getCaseName (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 226)]
signature: def getCaseName(self, study_name, idx):

Get case name from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getStudyStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 236)]
signature: def getStudyStatus(self, study_name):

Get study status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setStudyStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 248)]
signature: def setStudyStatus(self, study_name, status):

Put study status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getStudyTags (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 257)]
signature: def getStudyTags(self, study_name):

Get study tags from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setStudyTags (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 268)]
signature: def setStudyTags(self, study_name, tags):

Put study tags from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getComputeStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 278)]
signature: def getComputeStatus(self, study_name, idx):

Get compute status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setComputeStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 292)]
signature: def setComputeStatus(self, study_name, idx, status):

Put compute status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getPostStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 303)]
signature: def getPostStatus(self, study_name, idx):

Get post status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setPostStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 317)]
signature: def setPostStatus(self, study_name, idx, status):

Put post status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 328)]
signature: def getStatus(self, study_name, idx):

Get general status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 342)]
signature: def setStatus(self, study_name, idx, status):

Put general status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getRunId (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 353)]
signature: def getRunId(self, study_name, idx):

Get run_id from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setRunId (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 366)]
signature: def setRunId(self, study_name, idx, run_id):

Put run_id from node with index
Return False if the name is already taken

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getTags (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 382)]
signature: def getTags(self, study_name, idx):

Get tags from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setTags (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 395)]
signature: def setTags(self, study_name, idx, tags):

Put tags from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getExpTime (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 406)]
signature: def getExpTime(self, study_name, idx):

Get expected time from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setExpTime (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 419)]
signature: def setExpTime(self, study_name, idx, exp_time):

Put expected time from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getNProcs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 430)]
signature: def getNProcs(self, study_name, idx):

Get number of procs from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setNProcs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 442)]
signature: def setNProcs(self, study_name, idx, n_procs):

Put number of procs from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getCompareStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 453)]
signature: def getCompareStatus(self, study_name, idx):

Get post script status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setCompareStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 471)]
signature: def setCompareStatus(self, study_name, idx, status):

Put post script status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getNotebookArgs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 483)]
signature: def getNotebookArgs(self, study_name, idx):

Get notebook arguments from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setNotebookArgs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 500)]
signature: def setNotebookArgs(self, study_name, idx, args):

Put notebook arguments from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getParametricArgs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 516)]
signature: def getParametricArgs(self, study_name, idx):

Get notebook arguments from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setParametricArgs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 533)]
signature: def setParametricArgs(self, study_name, idx, args):

Put notebook arguments from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getKwArgs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 549)]
signature: def getKwArgs(self, study_name, idx):

Get notebook arguments from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setKwArgs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 566)]
signature: def setKwArgs(self, study_name, idx, args):

Put notebook arguments from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getPostScripts (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 583)]
signature: def getPostScripts(self, study_name, case_idx):

Get list of postprocessing scripts for a given study or case/run_id.

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setPostScriptStatus (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 616)]
signature: def setPostScriptStatus(self, study_name, case_idx, script_idx, status):

Set post script status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setPostScriptArgs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 626)]
signature: def setPostScriptArgs(self, study_name, case_idx, script_idx, args):

Put post script status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.addPostScript (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 635)]
signature: def addPostScript(self, study_name, case_idx, label):

Put post script status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.removePostScript (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 653)]
signature: def removePostScript(self, study_name, case_idx, script_idx):

Remove post script

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getPostInput (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 662)]
signature: def getPostInput(self, study_name, case_idx):

Get post script status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.addPostInput (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 680)]
signature: def addPostInput(self, study_name, case_idx, name):

Put post script status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.removePostInput (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 699)]
signature: def removePostInput(self, study_name, case_idx, name):

Put post script status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.getCompareArgs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 716)]
signature: def getCompareArgs(self, study_name, idx):

Get prepro script status from node with index

[docstring: python.code_saturne.gui.studymanager_gui.ManageCasesModel.ManageCasesModel.setCompareArgs (python/code_saturne/gui/studymanager_gui/ManageCasesModel.py, line 730)]
signature: def setCompareArgs(self, study_name, idx, args):

Put prepro script status from node with index
