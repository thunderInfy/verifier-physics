# Docstrings from python/code_saturne/gui/case/TimeStepView.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.TimeStepView (python/code_saturne/gui/case/TimeStepView.py, line 1)]
signature: module python.code_saturne.gui.case.TimeStepView

This module contains the following classes and function:
- TimeStepView

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView (python/code_saturne/gui/case/TimeStepView.py, line 66)]
signature: class TimeStepView(QWidget, Ui_TimeStepForm):

    

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.__init__ (python/code_saturne/gui/case/TimeStepView.py, line 69)]
signature: def __init__(self, parent, case, tree):

Constructor

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.__setTimePassingDisplay (python/code_saturne/gui/case/TimeStepView.py, line 245)]
signature: def __setTimePassingDisplay(self, idtvar):

Choices based on IDTVAR.

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.__setStopCritDisplay (python/code_saturne/gui/case/TimeStepView.py, line 363)]
signature: def __setStopCritDisplay(self):

Stop criterion option

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotTimePassing (python/code_saturne/gui/case/TimeStepView.py, line 380)]
signature: def slotTimePassing(self, idx):

Input IDTVAR.

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotStopCritModel (python/code_saturne/gui/case/TimeStepView.py, line 393)]
signature: def slotStopCritModel(self, idx):

Select stop criterion model

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotStopCritValue (python/code_saturne/gui/case/TimeStepView.py, line 417)]
signature: def slotStopCritValue(self, text):

Input stop criterion

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotTimeStep (python/code_saturne/gui/case/TimeStepView.py, line 435)]
signature: def slotTimeStep(self, text):

Input DTREF.

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotNTERUP (python/code_saturne/gui/case/TimeStepView.py, line 446)]
signature: def slotNTERUP(self, idx):

Set value for parameterNTERUP

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotNTERUP2 (python/code_saturne/gui/case/TimeStepView.py, line 464)]
signature: def slotNTERUP2(self, var):

Set value for velocity-pressure parameter sweep number

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotRelaxCoef (python/code_saturne/gui/case/TimeStepView.py, line 473)]
signature: def slotRelaxCoef(self, text):

Input relaxation coefficient.

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotTimeOptionCOUMAX (python/code_saturne/gui/case/TimeStepView.py, line 483)]
signature: def slotTimeOptionCOUMAX(self, text):

Input COUMAX.

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotTimeOptionFOUMAX (python/code_saturne/gui/case/TimeStepView.py, line 493)]
signature: def slotTimeOptionFOUMAX(self, text):

Input FOUMAX.

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotTimeOptionCDTMIN (python/code_saturne/gui/case/TimeStepView.py, line 503)]
signature: def slotTimeOptionCDTMIN(self, text):

Input CDTMIN.

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotTimeOptionCDTMAX (python/code_saturne/gui/case/TimeStepView.py, line 513)]
signature: def slotTimeOptionCDTMAX(self, text):

Input CDTMAX.

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotTimeOptionVARRDT (python/code_saturne/gui/case/TimeStepView.py, line 523)]
signature: def slotTimeOptionVARRDT(self, text):

Input VARRDT.

[docstring: python.code_saturne.gui.case.TimeStepView.TimeStepView.slotThermalTimeStep (python/code_saturne/gui/case/TimeStepView.py, line 533)]
signature: def slotThermalTimeStep(self):

Input IPTLRO.
