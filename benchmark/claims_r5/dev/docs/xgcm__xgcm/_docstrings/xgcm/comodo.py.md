# Docstrings from xgcm/comodo.py (Python; signature line and docstring only, code bodies not shown)

[docstring: xgcm.comodo.assert_valid_comodo (xgcm/comodo.py, line 11)]
signature: def assert_valid_comodo(ds):

Verify that the dataset meets comodo conventions

Parameters
----------
ds : xarray.dataset

[docstring: xgcm.comodo.get_axis_coords (xgcm/comodo.py, line 31)]
signature: def get_axis_coords(ds, axis_name):

Find the name of the coordinates associated with a comodo axis.

Parameters
----------
ds : xarray.dataset or xarray.dataarray
axis_name : str
    The name of the axis to find (e.g. 'X')

Returns
-------
coord_name : list
    The names of the coordinate matching that axis
