# Docstrings from python/code_saturne/gui/case/StartRestartView.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.StartRestartView (python/code_saturne/gui/case/StartRestartView.py, line 1)]
signature: module python.code_saturne.gui.case.StartRestartView

This module defines the 'Start/Restart' page.

This module contains the following classes:
- StartRestartAdvancedDialogView
- StartRestartView

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartAdvancedDialogView (python/code_saturne/gui/case/StartRestartView.py, line 74)]
signature: class StartRestartAdvancedDialogView(QDialog, Ui_StartRestartAdvancedDialogForm):

Building of popup window for advanced options.

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartAdvancedDialogView.__init__ (python/code_saturne/gui/case/StartRestartView.py, line 78)]
signature: def __init__(self, parent, case, default):

Constructor

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartAdvancedDialogView.slotFreq (python/code_saturne/gui/case/StartRestartView.py, line 150)]
signature: def slotFreq(self, idx):

Creation of popup window's widgets

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartAdvancedDialogView.accept (python/code_saturne/gui/case/StartRestartView.py, line 187)]
signature: def accept(self):

What to do when user clicks on 'OK'.

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartAdvancedDialogView.reject (python/code_saturne/gui/case/StartRestartView.py, line 203)]
signature: def reject(self):

Method called when 'Cancel' button is clicked

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartAdvancedDialogView.get_result (python/code_saturne/gui/case/StartRestartView.py, line 210)]
signature: def get_result(self):

Method to get the result

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartView (python/code_saturne/gui/case/StartRestartView.py, line 221)]
signature: class StartRestartView(QWidget, Ui_StartRestartForm):

This page is devoted to the start/restart control.

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartView.__init__ (python/code_saturne/gui/case/StartRestartView.py, line 225)]
signature: def __init__(self, parent, case):

Constructor

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartView.updateRestartTimes (python/code_saturne/gui/case/StartRestartView.py, line 295)]
signature: def updateRestartTimes(self):

Update information on restart times

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartView.updateRestartMeshBehavior (python/code_saturne/gui/case/StartRestartView.py, line 350)]
signature: def updateRestartMeshBehavior(self):

Update information on restart mesh behavior

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartView.slotSearchRestartDirectory (python/code_saturne/gui/case/StartRestartView.py, line 359)]
signature: def slotSearchRestartDirectory(self):

Search restart file (directory) in list of directories

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartView.slotStartRestart (python/code_saturne/gui/case/StartRestartView.py, line 409)]
signature: def slotStartRestart(self):

Handle restart.

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartView.slotRestartMesh (python/code_saturne/gui/case/StartRestartView.py, line 449)]
signature: def slotRestartMesh(self, idx):

Define restart mesh behavior.

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartView.slotFrozenField (python/code_saturne/gui/case/StartRestartView.py, line 462)]
signature: def slotFrozenField(self):

Input if calculation on frozen velocity and pressure fields or not

[docstring: python.code_saturne.gui.case.StartRestartView.StartRestartView.slotAdvancedOptions (python/code_saturne/gui/case/StartRestartView.py, line 473)]
signature: def slotAdvancedOptions(self):

Ask one popup for advanced specifications
