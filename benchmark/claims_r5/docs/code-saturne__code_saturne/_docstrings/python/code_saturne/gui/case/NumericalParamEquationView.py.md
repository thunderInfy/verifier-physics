# Docstrings from python/code_saturne/gui/case/NumericalParamEquationView.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.NumericalParamEquationView (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1)]
signature: module python.code_saturne.gui.case.NumericalParamEquationView

This module contains the following classes and function:
- StandardItemModelScheme
- StandardItemModelSolver
- NumericalParamEquationView

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.SolverChoiceDelegate (python/code_saturne/gui/case/NumericalParamEquationView.py, line 69)]
signature: class SolverChoiceDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.PreconditioningChoiceDelegate (python/code_saturne/gui/case/NumericalParamEquationView.py, line 135)]
signature: class PreconditioningChoiceDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.SchemeOrderDelegate (python/code_saturne/gui/case/NumericalParamEquationView.py, line 287)]
signature: class SchemeOrderDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.SchemeSlopeTestDelegate (python/code_saturne/gui/case/NumericalParamEquationView.py, line 337)]
signature: class SchemeSlopeTestDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.SchemeNVDLimiterDelegate (python/code_saturne/gui/case/NumericalParamEquationView.py, line 380)]
signature: class SchemeNVDLimiterDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.SchemeFluxReconstructionDelegate (python/code_saturne/gui/case/NumericalParamEquationView.py, line 444)]
signature: class SchemeFluxReconstructionDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.SchemeBoundaryDiffFluxDelegate (python/code_saturne/gui/case/NumericalParamEquationView.py, line 490)]
signature: class SchemeBoundaryDiffFluxDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.StandardItemModelScheme.__init__ (python/code_saturne/gui/case/NumericalParamEquationView.py, line 533)]
signature: def __init__(self, NPE):

        

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.GradientTypeDelegate (python/code_saturne/gui/case/NumericalParamEquationView.py, line 875)]
signature: class GradientTypeDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.GradientLimiterDelegate (python/code_saturne/gui/case/NumericalParamEquationView.py, line 925)]
signature: class GradientLimiterDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.StandardItemModelGradient.__init__ (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1002)]
signature: def __init__(self, NPE):

        

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.StandardItemModelSolver (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1218)]
signature: class StandardItemModelSolver(QStandardItemModel):

Model associated with a QTableView.

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.StandardItemModelSolver.__init__ (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1222)]
signature: def __init__(self, NPE):

        

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.StandardItemModelClipping (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1514)]
signature: class StandardItemModelClipping(QStandardItemModel):

    

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.StandardItemModelClipping.__init__ (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1517)]
signature: def __init__(self, parent, NPE):

        

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.StandardItemModelClipping.checkMinMax (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1612)]
signature: def checkMinMax(self, name, mini, maxi):

Verify the coherence between mini and maxi

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.NumericalParamEquationView (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1633)]
signature: class NumericalParamEquationView(QWidget, Ui_NumericalParamEquationForm):

    

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.NumericalParamEquationView.__init__ (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1636)]
signature: def __init__(self, parent, case):

Constructor

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.NumericalParamEquationView.slotchanged (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1770)]
signature: def slotchanged(self, index):

Changed tab

[docstring: python.code_saturne.gui.case.NumericalParamEquationView.NumericalParamEquationView._tableViewLayout (python/code_saturne/gui/case/NumericalParamEquationView.py, line 1777)]
signature: def _tableViewLayout(self):

Configure QTableView column number
