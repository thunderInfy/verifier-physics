# Docstrings from python/code_saturne/gui/case/SpeciesView.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.SpeciesView (python/code_saturne/gui/case/SpeciesView.py, line 1)]
signature: module python.code_saturne.gui.case.SpeciesView

This module defines the 'Transported Variables' page.

This module contains the following classes:
- LabelDelegate
- FieldDelegate
- StandardItemModelUserScalar
- SpeciesView

[docstring: python.code_saturne.gui.case.SpeciesView.LabelDelegate (python/code_saturne/gui/case/SpeciesView.py, line 73)]
signature: class LabelDelegate(QItemDelegate):

Use of a QLineEdit in the table.

[docstring: python.code_saturne.gui.case.SpeciesView.FieldDelegate (python/code_saturne/gui/case/SpeciesView.py, line 130)]
signature: class FieldDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.SpeciesView.StandardItemModelUserScalar.__init__ (python/code_saturne/gui/case/SpeciesView.py, line 174)]
signature: def __init__(self, parent, mdl):

        

[docstring: python.code_saturne.gui.case.SpeciesView.StandardItemModelUserScalar.newItem (python/code_saturne/gui/case/SpeciesView.py, line 256)]
signature: def newItem(self, existing_scalar=None):

Add/load a scalar in the model.

[docstring: python.code_saturne.gui.case.SpeciesView.StandardItemModelUserScalar.deleteItem (python/code_saturne/gui/case/SpeciesView.py, line 279)]
signature: def deleteItem(self, row):

Delete the row in the model.

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView (python/code_saturne/gui/case/SpeciesView.py, line 293)]
signature: class SpeciesView(QWidget, Ui_Species):

Species creation layout.

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.__init__ (python/code_saturne/gui/case/SpeciesView.py, line 297)]
signature: def __init__(self, parent, case):

Constructor

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.slotChangeSelection (python/code_saturne/gui/case/SpeciesView.py, line 360)]
signature: def slotChangeSelection(self, text=None):

detect change selection to update constant properties

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.update (python/code_saturne/gui/case/SpeciesView.py, line 378)]
signature: def update(self, row):

show groupBoxScalarProperties if necessary

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.slotAddScalar (python/code_saturne/gui/case/SpeciesView.py, line 395)]
signature: def slotAddScalar(self):

Add a scalar

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.slotDeleteScalar (python/code_saturne/gui/case/SpeciesView.py, line 404)]
signature: def slotDeleteScalar(self):

Delete the a scalar from the list (one by one).

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.slotDiffusionCoef (python/code_saturne/gui/case/SpeciesView.py, line 416)]
signature: def slotDiffusionCoef(self, text):

Update the diffusion coefficient

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.slotSchmidt (python/code_saturne/gui/case/SpeciesView.py, line 426)]
signature: def slotSchmidt(self, text):

Update the schmidt

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.slotMinValue (python/code_saturne/gui/case/SpeciesView.py, line 436)]
signature: def slotMinValue(self, text):

Update the minimum value

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.slotMaxValue (python/code_saturne/gui/case/SpeciesView.py, line 446)]
signature: def slotMaxValue(self, text):

Update the maximum value

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.slotTimeDepend (python/code_saturne/gui/case/SpeciesView.py, line 456)]
signature: def slotTimeDepend(self, checked):

check box for time depend

[docstring: python.code_saturne.gui.case.SpeciesView.SpeciesView.slotDiffusion (python/code_saturne/gui/case/SpeciesView.py, line 467)]
signature: def slotDiffusion(self, checked):

check box for diffusion
