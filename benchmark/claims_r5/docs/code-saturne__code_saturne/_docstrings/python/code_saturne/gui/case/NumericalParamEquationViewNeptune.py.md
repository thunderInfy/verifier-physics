# Docstrings from python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.NumericalParamEquationViewNeptune (python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py, line 1)]
signature: module python.code_saturne.gui.case.NumericalParamEquationViewNeptune

This module defines the 'Equation parameters' page.

This module contains the following classes and function:
- SchemeDelegate
- SolverDelegate
- PrecisionDelegate
- IterationDelegate
- StandardItemModelScheme
- StandardItemModelSolver
- NumericalParamEquationView

[docstring: python.code_saturne.gui.case.NumericalParamEquationViewNeptune.SchemeDelegate (python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py, line 76)]
signature: class SchemeDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationViewNeptune.SolverDelegate (python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py, line 121)]
signature: class SolverDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationViewNeptune.StandardItemModelScheme.__init__ (python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py, line 242)]
signature: def __init__(self, NPE, dicoM2V, dicoV2M):

        

[docstring: python.code_saturne.gui.case.NumericalParamEquationViewNeptune.StandardItemModelScheme.newItem (python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py, line 344)]
signature: def newItem(self, variable):

Add/load a variable in the model.

[docstring: python.code_saturne.gui.case.NumericalParamEquationViewNeptune.StandardItemModelSolver.__init__ (python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py, line 365)]
signature: def __init__(self, NPE, dicoM2V, dicoV2M):

        

[docstring: python.code_saturne.gui.case.NumericalParamEquationViewNeptune.StandardItemModelSolver.newItem (python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py, line 455)]
signature: def newItem(self, variable):

Add/load a variable in the model.

[docstring: python.code_saturne.gui.case.NumericalParamEquationViewNeptune.NumericalParamEquationView (python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py, line 475)]
signature: class NumericalParamEquationView(QWidget, Ui_NumericalParamEquation):

    

[docstring: python.code_saturne.gui.case.NumericalParamEquationViewNeptune.NumericalParamEquationView.__init__ (python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py, line 478)]
signature: def __init__(self, parent, case):

Constructor

[docstring: python.code_saturne.gui.case.NumericalParamEquationViewNeptune.NumericalParamEquationView.slotchanged (python/code_saturne/gui/case/NumericalParamEquationViewNeptune.py, line 589)]
signature: def slotchanged(self, index):

Changed tab
