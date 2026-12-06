# Docstrings from python/code_saturne/gui/case/TimeStepViewNeptune.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 1)]
signature: module python.code_saturne.gui.case.TimeStepViewNeptune

This module defines the 'Time step control' page.

This module contains the following classes :
- ValueDelegate
- StandardItemModelCourantFourier
- TimeStepView

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.StandardItemModelCourantFourier.__init__ (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 107)]
signature: def __init__(self, mdl):

        

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.StandardItemModelCourantFourier.newItem (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 188)]
signature: def newItem(self, fieldId):

Add/load a field in the model.

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 209)]
signature: class TimeStepView(QWidget, Ui_TimeStep):

Time step control layout.

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.__init__ (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 213)]
signature: def __init__(self, parent, case):

Constructor

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.slotTimeStepOption (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 306)]
signature: def slotTimeStepOption(self, idx):

INPUT time option

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.slotTimeStop (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 317)]
signature: def slotTimeStop(self, idx):

INPUT time stop option

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.slotReferenceTimeStep (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 338)]
signature: def slotReferenceTimeStep(self, var):

        

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.slotNumberTimeStep (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 347)]
signature: def slotNumberTimeStep(self, var):

        

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.slotTimeAnalysis (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 355)]
signature: def slotTimeAnalysis(self, var):

        

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.slotDtMin (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 364)]
signature: def slotDtMin(self, var):

        

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.slotDtMax (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 373)]
signature: def slotDtMax(self, var):

        

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.slotDtIncreasingMax (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 382)]
signature: def slotDtIncreasingMax(self, var):

        

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.slotDtDecreasingMax (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 391)]
signature: def slotDtDecreasingMax(self, var):

        

[docstring: python.code_saturne.gui.case.TimeStepViewNeptune.TimeStepView.initializeVariables (python/code_saturne/gui/case/TimeStepViewNeptune.py, line 399)]
signature: def initializeVariables(self):

Initialize when a timee step option is choosen
