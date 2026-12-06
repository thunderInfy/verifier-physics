# Docstrings from xgcm/sgrid.py (Python; signature line and docstring only, code bodies not shown)

[docstring: xgcm.sgrid.assert_valid_sgrid (xgcm/sgrid.py, line 6)]
signature: def assert_valid_sgrid(ds):

Verify that the dataset meets SGRID conventions
We know this if the dataset has 'SGRID' listed in its conventions

Parameters
----------
ds : xarray.dataset

Returns
----------
True/False : boolean

[docstring: xgcm.sgrid.get_sgrid_grid (xgcm/sgrid.py, line 29)]
signature: def get_sgrid_grid(ds):

Extract the name of the variable containing the SGRID grid data.
This can be done by checking cf_role attribute for 'grid_topology'

Parameters
----------
ds : xarray.dataset

Returns
----------
var_name : str
    The name of the grid variable

[docstring: xgcm.sgrid.get_all_axes (xgcm/sgrid.py, line 53)]
signature: def get_all_axes(ds):

Works out how many axes there are and what the names of them are.
Names are added to a set.

Parameters
----------
ds : xarray.dataset

Returns
----------
axes : set
    set of strings containing the names of the spatial axes in the dataset

[docstring: xgcm.sgrid.get_axis_positions_and_coords (xgcm/sgrid.py, line 88)]
signature: def get_axis_positions_and_coords(ds, axis_name):

SGRID version of related function in `comodo.py`.
Returns an ordered dictionary of position->coordinate dimension entries
associated with a given axis, which is then stored in the `Axis.coords`
instance variable.
Populate with keywords 'center', 'inner', 'outer', 'left', 'right'
corresponding to the name of the dimensions on this axis.
For SGRID this can be done based on whether it is node or face and looking
at the padding attribute.

1) Node dimensions are guaranteed by basic SGRID so extract these first
2) Face or Volume dimensions are guaranteed and are associated with the cell
   coordinates (center)
    a) Check grid dimension and extract face/vol appropriately
    b) Syntax match face/vol dimensions to node dimension
    c) Record Shift and assign to nodes as appropriate
3) Facei and edgei are optional and depend on 2D vs 3D.
   They add no additional information about dimensions so ignored for now.

SGRID cell padding types can be converted to xgcm node positions as follows:
  - padding low  refers to 'right'
  - padding high refers to 'left'
  - padding both refers to 'inner'
  - padding none refers to 'outer'

Parameters
----------
ds : xarray.dataset

Returns
----------
axis_name : str
    The name of the axis to find (e.g. 'X')

References
----------
https://sgrid.github.io/sgrid/
