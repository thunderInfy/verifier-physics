# Docstrings from python/code_saturne/gui/case/TimeTablePlotDialog.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.TimeTablePlotDialog (python/code_saturne/gui/case/TimeTablePlotDialog.py, line 1)]
signature: module python.code_saturne.gui.case.TimeTablePlotDialog

This module contains the following classes:
- TimeTablePlotDialog

[docstring: python.code_saturne.gui.case.TimeTablePlotDialog.TimeTablePlotDialog (python/code_saturne/gui/case/TimeTablePlotDialog.py, line 72)]
signature: class TimeTablePlotDialog(QDialog):

Dialog displaying 2D plots of time table variables as a function of time
using Matplotlib with variable selection.

[docstring: python.code_saturne.gui.case.TimeTablePlotDialog.TimeTablePlotDialog.__init__ (python/code_saturne/gui/case/TimeTablePlotDialog.py, line 78)]
signature: def __init__(self, parent=None, table_name='', times=None, variables_dict=None, time_label='Time (s)'):

Constructor.

:param parent: Parent QWidget
:param table_name: Name of the time table
:param times: List of time coordinates (float)
:param variables_dict: Dictionary mapping variable name -> list of float values
:param time_label: Label for the time axis

[docstring: python.code_saturne.gui.case.TimeTablePlotDialog.TimeTablePlotDialog._setup_ui (python/code_saturne/gui/case/TimeTablePlotDialog.py, line 109)]
signature: def _setup_ui(self):

Set up the dialog layout and widgets.

[docstring: python.code_saturne.gui.case.TimeTablePlotDialog.TimeTablePlotDialog._populate_variables (python/code_saturne/gui/case/TimeTablePlotDialog.py, line 171)]
signature: def _populate_variables(self):

Populate the variable selection combobox.

[docstring: python.code_saturne.gui.case.TimeTablePlotDialog.TimeTablePlotDialog.slotVariableChanged (python/code_saturne/gui/case/TimeTablePlotDialog.py, line 189)]
signature: def slotVariableChanged(self, index):

Slot called when the selected variable in the combobox changes.

[docstring: python.code_saturne.gui.case.TimeTablePlotDialog.TimeTablePlotDialog.update_plot (python/code_saturne/gui/case/TimeTablePlotDialog.py, line 197)]
signature: def update_plot(self):

Update the Matplotlib plot with the currently selected variable.
