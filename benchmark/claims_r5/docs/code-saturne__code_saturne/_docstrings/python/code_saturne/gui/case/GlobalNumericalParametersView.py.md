# Docstrings from python/code_saturne/gui/case/GlobalNumericalParametersView.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 1)]
signature: module python.code_saturne.gui.case.GlobalNumericalParametersView

This module defines the 'Global numerical parameters' page.

This module contains the following classes:
- GlobalNumericalParametersAdvancedOptionsDialogView
- GlobalNumericalParametersView

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersAdvancedOptionsDialogView (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 72)]
signature: class GlobalNumericalParametersAdvancedOptionsDialogView(QDialog, Ui_GlobalNumericalParametersAdvancedOptionsDialog):

Advanced global numerical parameters layout.

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersAdvancedOptionsDialogView.__init__ (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 76)]
signature: def __init__(self, parent, case, default):

Constructor

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersAdvancedOptionsDialogView.get_result (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 130)]
signature: def get_result(self):

Method to get the result

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersAdvancedOptionsDialogView.accept (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 137)]
signature: def accept(self):

Method called when user clicks 'OK'

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersAdvancedOptionsDialogView.reject (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 158)]
signature: def reject(self):

Method called when user clicks 'Cancel'

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 169)]
signature: class GlobalNumericalParametersView(QWidget, Ui_GlobalNumericalParameters):

Global numerical parameters layout.

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.__init__ (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 173)]
signature: def __init__(self, parent, case):

Constructor

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotRestart (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 291)]
signature: def slotRestart(self):

Input if restart time step if not converged

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotPotentialState (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 321)]
signature: def slotPotentialState(self):

Input if restart time step if not converged

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotMultigrid (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 332)]
signature: def slotMultigrid(self):

Input if multigrid for pressure

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotMinimumPressure (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 343)]
signature: def slotMinimumPressure(self, text):

Input value of minimum pressure

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotMaximumPressure (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 353)]
signature: def slotMaximumPressure(self, text):

Input value of maximum pressure

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotAdvancedOptions (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 363)]
signature: def slotAdvancedOptions(self):

Ask one popup for advanced specifications

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotMaxRestart (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 387)]
signature: def slotMaxRestart(self, text):

Input value of Maximum number of restart

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotTimeSplitting (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 397)]
signature: def slotTimeSplitting(self, text):

Input value of time-step splitting

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotPressureRelaxation (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 407)]
signature: def slotPressureRelaxation(self, text):

Input value of pressure increment relaxation

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotUpwindAlphaEnergy (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 417)]
signature: def slotUpwindAlphaEnergy(self):

Input if upwind scheme for mass and energy

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotStopRestart (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 428)]
signature: def slotStopRestart(self):

Input if stop if no convergence

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotVelocityAlgorithm (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 439)]
signature: def slotVelocityAlgorithm(self, idx):

Input velocity algorithm model

[docstring: python.code_saturne.gui.case.GlobalNumericalParametersView.GlobalNumericalParametersView.slotRegulateBadCells (python/code_saturne/gui/case/GlobalNumericalParametersView.py, line 449)]
signature: def slotRegulateBadCells(self):

Activate bad cells regulations.
