# Docstrings from python/code_saturne/gui/case/MobileMeshView.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.MobileMeshView (python/code_saturne/gui/case/MobileMeshView.py, line 1)]
signature: module python.code_saturne.gui.case.MobileMeshView

This module defines the values of reference.

This module contains the following classes and function:
- MobileMeshView

[docstring: python.code_saturne.gui.case.MobileMeshView.MobileMeshView (python/code_saturne/gui/case/MobileMeshView.py, line 73)]
signature: class MobileMeshView(QWidget, Ui_MobileMeshForm):

Class to open Page.

[docstring: python.code_saturne.gui.case.MobileMeshView.MobileMeshView.__init__ (python/code_saturne/gui/case/MobileMeshView.py, line 121)]
signature: def __init__(self, parent, case, browser):

Constructor

[docstring: python.code_saturne.gui.case.MobileMeshView.MobileMeshView.slotNalinf (python/code_saturne/gui/case/MobileMeshView.py, line 174)]
signature: def slotNalinf(self, text):

Input viscosity type of mesh : isotrop or orthotrop.

[docstring: python.code_saturne.gui.case.MobileMeshView.MobileMeshView.slotViscosityType (python/code_saturne/gui/case/MobileMeshView.py, line 183)]
signature: def slotViscosityType(self, idx):

Input viscosity type of mesh : isotrop or orthotrop.

[docstring: python.code_saturne.gui.case.MobileMeshView.MobileMeshView.slotALESolverType (python/code_saturne/gui/case/MobileMeshView.py, line 199)]
signature: def slotALESolverType(self, idx):

Input ALE solver : legacy or cdo.

[docstring: python.code_saturne.gui.case.MobileMeshView.MobileMeshView.slotFormula (python/code_saturne/gui/case/MobileMeshView.py, line 215)]
signature: def slotFormula(self):

Run formula editor.
