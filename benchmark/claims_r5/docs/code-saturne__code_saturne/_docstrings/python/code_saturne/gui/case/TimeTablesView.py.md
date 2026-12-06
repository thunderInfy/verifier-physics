# Docstrings from python/code_saturne/gui/case/TimeTablesView.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.TimeTablesView (python/code_saturne/gui/case/TimeTablesView.py, line 1)]
signature: module python.code_saturne.gui.case.TimeTablesView

This module contains the following classes and function:
- StandardItemModelMeshes
- SolutionDomainView

[docstring: python.code_saturne.gui.case.TimeTablesView.StandardItemModelTables.__init__ (python/code_saturne/gui/case/TimeTablesView.py, line 77)]
signature: def __init__(self, mdl):

Constructor

[docstring: python.code_saturne.gui.case.TimeTablesView.StandardItemModelTables.data (python/code_saturne/gui/case/TimeTablesView.py, line 112)]
signature: def data(self, index, role):

data method

[docstring: python.code_saturne.gui.case.TimeTablesView.StandardItemModelTables.flags (python/code_saturne/gui/case/TimeTablesView.py, line 134)]
signature: def flags(self, index):

Return Qt flags

[docstring: python.code_saturne.gui.case.TimeTablesView.StandardItemModelTables.addRow (python/code_saturne/gui/case/TimeTablesView.py, line 170)]
signature: def addRow(self, table_file_name):

        

[docstring: python.code_saturne.gui.case.TimeTablesView.StandardItemModelTables.deleteRow (python/code_saturne/gui/case/TimeTablesView.py, line 187)]
signature: def deleteRow(self, row):

Delete a row in the model

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView (python/code_saturne/gui/case/TimeTablesView.py, line 199)]
signature: class TimeTablesView(QWidget, Ui_TimeTablesForm):

    

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.__init__ (python/code_saturne/gui/case/TimeTablesView.py, line 202)]
signature: def __init__(self, parent, case, stbar, tree):

Constructor

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView._update_page_view (python/code_saturne/gui/case/TimeTablesView.py, line 285)]
signature: def _update_page_view(self):

Update state of widgets

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotSelectTable (python/code_saturne/gui/case/TimeTablesView.py, line 319)]
signature: def slotSelectTable(self, index):

Action when user clicks on the table

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotSearchTable (python/code_saturne/gui/case/TimeTablesView.py, line 339)]
signature: def slotSearchTable(self):

Slot for file selection

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotDeleteTable (python/code_saturne/gui/case/TimeTablesView.py, line 357)]
signature: def slotDeleteTable(self):

Delete an entry in the table

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotRowsToSkip (python/code_saturne/gui/case/TimeTablesView.py, line 372)]
signature: def slotRowsToSkip(self, val):

Set number of rows to skip when importing table

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotColImportMode (python/code_saturne/gui/case/TimeTablesView.py, line 379)]
signature: def slotColImportMode(self, idx):

Set import mode of data columns

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotColToImport (python/code_saturne/gui/case/TimeTablesView.py, line 388)]
signature: def slotColToImport(self, text):

Set selection criteria for columns (if user defined import mode)

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotHeadImportMode (python/code_saturne/gui/case/TimeTablesView.py, line 395)]
signature: def slotHeadImportMode(self, idx):

Set import mode for headers (data labels)

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotHeadToImport (python/code_saturne/gui/case/TimeTablesView.py, line 407)]
signature: def slotHeadToImport(self, text):

Set headers value

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotImportHeadersFromFile (python/code_saturne/gui/case/TimeTablesView.py, line 415)]
signature: def slotImportHeadersFromFile(self):

Import headers fro a data file

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotHeadLine (python/code_saturne/gui/case/TimeTablesView.py, line 432)]
signature: def slotHeadLine(self, val):

Define line from which to import headers

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotTimeOffsetMode (python/code_saturne/gui/case/TimeTablesView.py, line 440)]
signature: def slotTimeOffsetMode(self, idx):

Set Offset mode if needed.

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotTimeOffsetVal (python/code_saturne/gui/case/TimeTablesView.py, line 452)]
signature: def slotTimeOffsetVal(self, val):

Set Offset mode if needed.

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.selectTableFile (python/code_saturne/gui/case/TimeTablesView.py, line 459)]
signature: def selectTableFile(self):

Open a File dialog in order to select a time table.

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView._get_headers_from_file (python/code_saturne/gui/case/TimeTablesView.py, line 497)]
signature: def _get_headers_from_file(self, file_name, delim):

Get headers from a file

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView._get_mdl_property (python/code_saturne/gui/case/TimeTablesView.py, line 521)]
signature: def _get_mdl_property(self, ppty):

        

[docstring: python.code_saturne.gui.case.TimeTablesView.TimeTablesView.slotPlotTable (python/code_saturne/gui/case/TimeTablesView.py, line 528)]
signature: def slotPlotTable(self):

Plot selected time table variables as a function of time.
