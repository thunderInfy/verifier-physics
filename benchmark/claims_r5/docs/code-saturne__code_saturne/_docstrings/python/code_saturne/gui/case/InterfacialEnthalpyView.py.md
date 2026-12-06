# Docstrings from python/code_saturne/gui/case/InterfacialEnthalpyView.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 1)]
signature: module python.code_saturne.gui.case.InterfacialEnthalpyView

This module defines the 'Interfacial enthalpy transfer' page.

This module contains the following classes:
- FieldDelegate
- StandardItemModelInterfacialEnthalpy
- InterfacialEnthalpyView

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 74)]
signature: class InterfacialEnthalpyView(QWidget, Ui_InterfacialEnthalpy):

InterfacialEnthalpyView layout.

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.__init__ (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 79)]
signature: def __init__(self, parent, case):

Constructor

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.slotSelectInteraction (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 225)]
signature: def slotSelectInteraction(self, value):

Select a Field in the QTable

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.updateLiquidVaporModel (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 251)]
signature: def updateLiquidVaporModel(self):

update if necessary

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.slotSolidEnergyTransfer (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 327)]
signature: def slotSolidEnergyTransfer(self, text):

set model for solid enthalpy transfer

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.slotFieldaModel (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 335)]
signature: def slotFieldaModel(self, text):

set model for field a

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.slotPonderationCoefFielda (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 346)]
signature: def slotPonderationCoefFielda(self, idx):

set ponderation coefficient for field a

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.slotFieldbModel (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 357)]
signature: def slotFieldbModel(self, text):

set model for field b

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.slotPonderationCoefFieldb (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 368)]
signature: def slotPonderationCoefFieldb(self, idx):

set ponderation coefficient for field b

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.slotRelaxationTimeFielda (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 380)]
signature: def slotRelaxationTimeFielda(self, text):

Update the relaxation time for field a

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.slotRelaxationTimeFieldb (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 391)]
signature: def slotRelaxationTimeFieldb(self, text):

Update the relaxation time for field b

[docstring: python.code_saturne.gui.case.InterfacialEnthalpyView.InterfacialEnthalpyView.slotPoolBoilingModel (python/code_saturne/gui/case/InterfacialEnthalpyView.py, line 401)]
signature: def slotPoolBoilingModel(self):

Activate or deactivate the pool boiling model
