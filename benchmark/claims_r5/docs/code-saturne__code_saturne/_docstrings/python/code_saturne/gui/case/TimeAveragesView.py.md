# Docstrings from python/code_saturne/gui/case/TimeAveragesView.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.TimeAveragesView (python/code_saturne/gui/case/TimeAveragesView.py, line 1)]
signature: module python.code_saturne.gui.case.TimeAveragesView

This module contains the following classes:
- StandardItemModelAverage
- TimeAveragesView

[docstring: python.code_saturne.gui.case.TimeAveragesView.LabelDelegate (python/code_saturne/gui/case/TimeAveragesView.py, line 71)]
signature: class LabelDelegate(QItemDelegate):

Use of a QLineEdit in the table.

[docstring: python.code_saturne.gui.case.TimeAveragesView.StartTypeDelegate (python/code_saturne/gui/case/TimeAveragesView.py, line 119)]
signature: class StartTypeDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.TimeAveragesView.RestartTypeDelegate (python/code_saturne/gui/case/TimeAveragesView.py, line 195)]
signature: class RestartTypeDelegate(QItemDelegate):

Use of a combo box in the table.

[docstring: python.code_saturne.gui.case.TimeAveragesView.StandardItemModelAverage.__init__ (python/code_saturne/gui/case/TimeAveragesView.py, line 241)]
signature: def __init__(self, mdl):

        

[docstring: python.code_saturne.gui.case.TimeAveragesView.StandardItemModelAverage.addItem (python/code_saturne/gui/case/TimeAveragesView.py, line 335)]
signature: def addItem(self, label, ntdmom, ttdmom, imoold, lst):

Add a row in the table.

[docstring: python.code_saturne.gui.case.TimeAveragesView.StandardItemModelAverage.replaceItem (python/code_saturne/gui/case/TimeAveragesView.py, line 348)]
signature: def replaceItem(self, row, label, ntdmom, ttdmom, imoold, lst):

Replace a row in the table.

[docstring: python.code_saturne.gui.case.TimeAveragesView.StandardItemModelAverage.deleteRow (python/code_saturne/gui/case/TimeAveragesView.py, line 372)]
signature: def deleteRow(self, row):

Delete the row in the model.

[docstring: python.code_saturne.gui.case.TimeAveragesView.StandardItemModelAverage.getItem (python/code_saturne/gui/case/TimeAveragesView.py, line 381)]
signature: def getItem(self, row):

Returns the name of the mesh file.

[docstring: python.code_saturne.gui.case.TimeAveragesView.StandardItemModelAverage.deleteAllData (python/code_saturne/gui/case/TimeAveragesView.py, line 388)]
signature: def deleteAllData(self):

Destroy the contents of the list.

[docstring: python.code_saturne.gui.case.TimeAveragesView.TimeAveragesView (python/code_saturne/gui/case/TimeAveragesView.py, line 400)]
signature: class TimeAveragesView(QWidget, Ui_TimeAveragesForm):

    

[docstring: python.code_saturne.gui.case.TimeAveragesView.TimeAveragesView.__init__ (python/code_saturne/gui/case/TimeAveragesView.py, line 403)]
signature: def __init__(self, parent, case, stbar):

Constructor

[docstring: python.code_saturne.gui.case.TimeAveragesView.TimeAveragesView.averageInfo (python/code_saturne/gui/case/TimeAveragesView.py, line 476)]
signature: def averageInfo(self):

Return info from the argument entry.

[docstring: python.code_saturne.gui.case.TimeAveragesView.TimeAveragesView.insertAverage (python/code_saturne/gui/case/TimeAveragesView.py, line 484)]
signature: def insertAverage(self, label, ntdmom, ttdmom, imoold, lst):

Insert values in Hlist.

[docstring: python.code_saturne.gui.case.TimeAveragesView.TimeAveragesView.slotAddAverage (python/code_saturne/gui/case/TimeAveragesView.py, line 498)]
signature: def slotAddAverage(self):

Set in view

[docstring: python.code_saturne.gui.case.TimeAveragesView.TimeAveragesView.slotdeleteTimeAverage (python/code_saturne/gui/case/TimeAveragesView.py, line 509)]
signature: def slotdeleteTimeAverage(self):

Delete the selected average from the list (one by one).

[docstring: python.code_saturne.gui.case.TimeAveragesView.TimeAveragesView.slotSelectAverage (python/code_saturne/gui/case/TimeAveragesView.py, line 531)]
signature: def slotSelectAverage(self, index):

Return the selected item from the Hlist.

[docstring: python.code_saturne.gui.case.TimeAveragesView.TimeAveragesView.slotAddVarAverage (python/code_saturne/gui/case/TimeAveragesView.py, line 549)]
signature: def slotAddVarAverage(self):

Add a new var from list to profile

[docstring: python.code_saturne.gui.case.TimeAveragesView.TimeAveragesView.slotDeleteVarAverage (python/code_saturne/gui/case/TimeAveragesView.py, line 568)]
signature: def slotDeleteVarAverage(self):

Supress a var from profile

[docstring: python.code_saturne.gui.case.TimeAveragesView.TimeAveragesView.__eraseEntries (python/code_saturne/gui/case/TimeAveragesView.py, line 593)]
signature: def __eraseEntries(self):

Delete all caracters in the entries.
