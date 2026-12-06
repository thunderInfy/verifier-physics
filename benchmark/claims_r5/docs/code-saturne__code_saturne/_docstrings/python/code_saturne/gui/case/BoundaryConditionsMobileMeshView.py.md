# Docstrings from python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 1)]
signature: module python.code_saturne.gui.case.BoundaryConditionsMobileMeshView

This module contains the following classes:
- LineEditCoupling
- FormulaCoupling
- CouplingManager
- BoundaryConditionsMobileMeshView

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.Coupling (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 78)]
signature: class Coupling:

Coupling is the base class to manage all widgets whose value depend on the
boundary.

It provides getBoundaryDefinedValue/setBoundaryDefinedValue methods which
gets/sets the value of a boundary attribute. Getter and setter are specified
in the constructor

It also automatically enables/disables the widget when boundary is present
or not

Derived classes can override onBoundarySet method to specify the initial
value of the widget base on the boundary

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.Coupling.__init__ (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 94)]
signature: def __init__(self, widget, getterStr, setterStr):

Constructor. getterStr and setterStr are string

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.Coupling.getWidget (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 104)]
signature: def getWidget(self):

Return the widget

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.Coupling.setBoundary (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 111)]
signature: def setBoundary(self, boundary):

Set the current boundary

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.Coupling.onBoundarySet (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 124)]
signature: def onBoundarySet(self):

Called when boundary is set. Nothing by default

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.Coupling.getBoundaryDefinedValue (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 131)]
signature: def getBoundaryDefinedValue(self):

Return the value of the boundary using the getter function

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.Coupling.setBoundaryDefinedValue (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 138)]
signature: def setBoundaryDefinedValue(self, value):

Set the value of the boundary using the setter function

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.Coupling.getBoundaryName (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 145)]
signature: def getBoundaryName(self):

Return the name of the boundary using the getter function

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.LineEditCoupling (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 156)]
signature: class LineEditCoupling(Coupling):

LineEdit that depends on a boundary

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.LineEditCoupling.__init__ (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 161)]
signature: def __init__(self, lineEdit, getter, setter):

Constructor

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.LineEditCoupling.onBoundarySet (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 173)]
signature: def onBoundarySet(self):

Called when boundary is set. Update lineEdit text

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.LineEditCoupling._slotTextChanged (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 182)]
signature: def _slotTextChanged(self, text):

Update the model

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.FormulaCoupling (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 192)]
signature: class FormulaCoupling(Coupling):

Formula button that depend on a boundary

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.FormulaCoupling.__init__ (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 197)]
signature: def __init__(self, button, parent, getter, setter, default, required, symbols, examples):

Constructor

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.FormulaCoupling.onBoundarySet (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 222)]
signature: def onBoundarySet(self):

Called when boundary is set.

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.FormulaCoupling._slotFormula (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 232)]
signature: def _slotFormula(self, checked):

Run formula editor.

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.CouplingManager (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 262)]
signature: class CouplingManager:

Manage and initialize coupling derived objects

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.CouplingManager.__init__ (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 267)]
signature: def __init__(self, mainView, case):

Constructor

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.CouplingManager.__initLineEditCouplings (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 280)]
signature: def __initLineEditCouplings(self, mainView):

Initialize the creation of LineEditCoupling

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.CouplingManager.__initFormulaCouplings (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 317)]
signature: def __initFormulaCouplings(self, mainView):

Initialize the creation of the formula button

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.CouplingManager.setBoundary (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 413)]
signature: def setBoundary(self, boundary):

Assign a boundary.

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.BoundaryConditionsMobileMeshView (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 426)]
signature: class BoundaryConditionsMobileMeshView(QWidget, Ui_BoundaryConditionsMobileMeshForm):

Boundary condifition for mobil mesh (ALE and/or Fluid-interaction)

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.BoundaryConditionsMobileMeshView.__init__ (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 431)]
signature: def __init__(self, parent):

Constructor

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.BoundaryConditionsMobileMeshView.setup (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 440)]
signature: def setup(self, case):

Setup the widget

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.BoundaryConditionsMobileMeshView._slotFormula (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 474)]
signature: def _slotFormula(self):

Run formula editor.

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.BoundaryConditionsMobileMeshView._slotExtSolverType (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 527)]
signature: def _slotExtSolverType(self, idx):

Input External solver : code_aster or user.

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.BoundaryConditionsMobileMeshView._slotCombo (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 540)]
signature: def _slotCombo(self, idx):

Called when the combobox changed.

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.BoundaryConditionsMobileMeshView.update_view (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 562)]
signature: def update_view(self, modelData):

Show the widgets matching the model

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.BoundaryConditionsMobileMeshView.showWidget (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 593)]
signature: def showWidget(self, b):

Show the widget

[docstring: python.code_saturne.gui.case.BoundaryConditionsMobileMeshView.BoundaryConditionsMobileMeshView.hideWidget (python/code_saturne/gui/case/BoundaryConditionsMobileMeshView.py, line 620)]
signature: def hideWidget(self):

Hide all
