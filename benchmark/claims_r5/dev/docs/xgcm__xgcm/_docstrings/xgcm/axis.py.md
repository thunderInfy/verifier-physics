# Docstrings from xgcm/axis.py (Python; signature line and docstring only, code bodies not shown)

[docstring: xgcm.axis.Axis.__init__ (xgcm/axis.py, line 31)]
signature: def __init__(self, ds: xr.Dataset, name: str, coords: Mapping[str, str], default_shifts: Optional[Mapping[str, str]]=None, padding: Optional[Union[str, Mapping]]=None, fill_value: Optional[float]=None, **kwargs):

Create a new Axis object from an input dataset.

Parameters
----------
ds : xarray.Dataset
    Contains the relevant grid information.
name : str
    Name of this Axis.
coords : dict
    Mapping of axis positions to coordinate names
    (e.g. `{'center': 'XC', 'left: 'XG'}`)
default_shifts : dict, optional
    Default mapping from and to grid positions
    (e.g. `{'center': 'left'}`). Will be inferred if not specified.
padding : str, dict, or None, optional
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)
    * 'periodic': Set values by wrapping around the array on the specified
        axes. (i.e. a periodic boundary condition.)
    * a fold spec (``dict``): a north-fold boundary for a tripolar grid,
      e.g. ``{'fold': 'corner'}``. The value names the pivot the pole
      sits on (``'center'``/``'T'``, ``'corner'``/``'F'``, ``'U'``,
      ``'V'``, or an explicit ``{axis: position}`` mapping); an optional
      ``'south'`` key sets the south-edge mode (default ``'fill'``).
      Only the north edge folds. See ``padding.py`` for the conventions.
fill_value : float, optional
    The value to use in the boundary condition when padding='fill'.

[docstring: xgcm.axis.Axis._get_position_name (xgcm/axis.py, line 232)]
signature: def _get_position_name(self, da: xr.DataArray) -> Tuple[str, str]:

Return the position and name of the axis coordinate in a DataArray.

[docstring: xgcm.axis.Axis._get_axis_dim_num (xgcm/axis.py, line 253)]
signature: def _get_axis_dim_num(self, da: xr.DataArray):

Return the dimension number of the axis coordinate in a DataArray.
