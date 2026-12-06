# Docstrings from fipy/viewers/__init__.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.viewers (fipy/viewers/__init__.py, line 1)]
signature: module fipy.viewers

Tools for displaying the values of :class:`~fipy.variables.variable.Variable` objects

[docstring: fipy.viewers.DummyViewer (fipy/viewers/__init__.py, line 32)]
signature: class DummyViewer(AbstractViewer):

Substitute viewer that doesn't do anything

[docstring: fipy.viewers.Viewer (fipy/viewers/__init__.py, line 37)]
signature: def Viewer(vars, title=None, limits={}, FIPY_VIEWER=None, **kwlimits):

Generic function for creating a `Viewer`.

The `Viewer` factory will search the module tree and return an instance of
the first `Viewer` it finds that supports the dimensions of `vars`. Setting
the `FIPY_VIEWER` environment variable to either `matplotlib`, `mayavi`,
`tsv`, or `vtk` will specify the viewer.

The `kwlimits` or `limits` parameters can be used to constrain the view. For example::

    Viewer(vars=some1Dvar, xmin=0.5, xmax=None, datamax=3)

or::

    Viewer(vars=some1Dvar,
           limits={'xmin': 0.5, 'xmax': None, 'datamax': 3})

will return a viewer that displays a line plot from an `x` value
of 0.5 up to the largest `x` value in the dataset. The data values
will be truncated at an upper value of 3, but will have no lower
limit.

Parameters
----------
vars : ~fipy.variables.cellVariable.CellVariable or list
    the `Variable` objects to display.
title : str, optional
    displayed at the top of the `Viewer` window
limits : dict
    a (deprecated) alternative to limit keyword arguments
FIPY_VIEWER
    a specific viewer to attempt (possibly multiple times for multiple variables)
xmin, xmax, ymin, ymax, zmin, zmax, datamin, datamax : float, optional
    displayed range of data. A 1D `Viewer` will only use `xmin` and
    `xmax`, a 2D viewer will also use `ymin` and `ymax`, and so on. All
    viewers will use `datamin` and `datamax`. Any limit set to a
    (default) value of `None` will autoscale.
