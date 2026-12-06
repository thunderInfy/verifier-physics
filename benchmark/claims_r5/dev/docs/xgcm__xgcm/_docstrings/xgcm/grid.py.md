# Docstrings from xgcm/grid.py (Python; signature line and docstring only, code bodies not shown)

[docstring: xgcm.grid.Grid (xgcm/grid.py, line 49)]
signature: class Grid:

An object with multiple :class:`xgcm.Axis` objects representing different
independent axes.

[docstring: xgcm.grid.Grid.__init__ (xgcm/grid.py, line 60)]
signature: def __init__(self, ds: xr.Dataset, coords: Optional[Mapping[str, Mapping[str, str]]]=None, fill_value: Optional[Union[float, Mapping[str, float]]]=None, default_shifts: Optional[Mapping[str, str]]=None, padding: Optional[Union[str, Mapping[str, str]]]=None, face_connections: Optional[Dict[str, Any]]=None, metrics: Optional[Mapping[Tuple[str], List[str]]]=None, autoparse_metadata: bool=True, **kwargs):

Create a new Grid object from an input dataset.

Parameters
----------
ds : xarray.Dataset
    Contains the relevant grid information. Coordinate attributes
    should conform to Comodo conventions [1]_.
coords : dict, optional
    Specifies positions of dimension names along axes X, Y, Z, e.g
    ``{'X': {'center': 'XC', 'left: 'XG'}}``.
    Each key should be an axis name (e.g., `X`, `Y`, or `Z`) and map
    to a dictionary which maps positions (`center`, `left`, `right`,
    `outer`, `inner`) to dimension names in the dataset
    (in the example above, `XC` is at the `center` position and `XG`
    at the `left` position along the `X` axis).
    If the values are not present in ``ds`` or are not dimensions,
    an error will be raised.
fill_value : {float, dict}, optional
    The value to use in boundary conditions with `padding='fill'`.
    Optionally a dict mapping axis name to seperate values for each axis
    can be passed.
default_shifts : dict
    A dictionary of dictionaries specifying default grid position
    shifts (e.g. ``{'X': {'center': 'left', 'left': 'center'}}``)
padding : {None, 'fill', 'extend', 'periodic', dict}, optional
    A flag indicating how to handle padding at exterior grid
    boundaries. The default (``None``)
    applies no boundary condition: operations that require padding along
    such an axis raise an informative error instead of silently wrapping.
    (This is a change from xgcm < 1.0, where the grid defaulted to
    periodic. Pass ``padding='periodic'`` to recover the old behavior.)

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)
    * 'periodic': Set values by wrapping around the array on the specified
        axes. (i.e. a periodic boundary condition.)
    * a fold spec (``dict``): a north-fold padding for a tripolar grid,
      e.g. ``{'fold': 'corner'}``. Declared on the meridional (fold) axis;
      the zonal seam axis must be explicitly ``'periodic'``. See
      ``padding.py`` for the pivot/south conventions.
    Optionally a dict mapping axis name to seperate values for each axis
    can be passed.
face_connections : dict
    Grid topology
metrics : dict, optional
    Specification of grid metrics mapping axis names (X, Y, Z) to corresponding
    metric variable names in the dataset
    (e.g. {('X',):['dx_t'], ('X', 'Y'):['area_tracer', 'area_u']}
    for the cell distance in the x-direction ``dx_t`` and the
    horizontal cell areas ``area_tracer`` and ``area_u``, located at
    different grid positions).

REFERENCES
----------
.. [1] Comodo Conventions https://web.archive.org/web/20160417032300/http://pycomodo.forge.imag.fr/norm.html

[docstring: xgcm.grid.Grid._map_kwargs_over_axes (xgcm/grid.py, line 291)]
signature: def _map_kwargs_over_axes(self, kwargs: Union[Any, Dict[str, Any]], axes: Optional[Iterable[str]]=None) -> Dict[str, Any]:

Convert kwarg input into dict for each available axis
E.g. for a grid with 2 axes for the keyword argument `padding`
padding = 'fill' --> padding = {'X': 'fill', 'Y': 'fill'}
or if not all axes are provided, the other axes will be parsed as defaults (None)
padding = {'X': 'fill'} --> padding = {'X': 'fill', 'Y': None}

[docstring: xgcm.grid.Grid._complete_user_kwargs_using_axis_defaults (xgcm/grid.py, line 315)]
signature: def _complete_user_kwargs_using_axis_defaults(self, user_kwargs: Union[Any, Dict[str, Any]], property: str) -> Dict[str, Any]:

Takes user choice of values for a given kwarg, and returns full per-axis mapping of kwargs,
filling in with Axis defaults when needed.

[docstring: xgcm.grid.Grid._assign_face_connections (xgcm/grid.py, line 334)]
signature: def _assign_face_connections(self, fc):

Check a dictionary of face connections to make sure all the links are
consistent.

[docstring: xgcm.grid.Grid._validate_folds (xgcm/grid.py, line 411)]
signature: def _validate_folds(self):

Resolve north-fold paddings and infer their seam axis.

A fold padding (e.g. ``padding={"Y": {"fold": "corner"}}``) is declared
on the fold axis -- the meridional ("Y") axis -- but the seam axis it
mirrors along -- the zonal ("X") axis -- is a cross-axis property. Infer
it here as the *explicitly* periodic axis orthogonal to the fold axis (an
axis whose ``padding`` was set to ``"periodic"``), and record everything
in ``self._folds`` keyed by fold-axis name.

[docstring: xgcm.grid.Grid.get_metric (xgcm/grid.py, line 534)]
signature: def get_metric(self, array, axes):

Find the metric variable associated with a set of axes for a particular
array.

Parameters
----------
array : xarray.DataArray
    The array for which we are looking for a metric. Only its dimensions are considered.
axes : iterable
    A list of axes for which to find the metric.

Returns
-------
metric : xarray.DataArray
    A metric which can broadcast against ``array``

[docstring: xgcm.grid.Grid.interp_like (xgcm/grid.py, line 659)]
signature: def interp_like(self, array, like, padding=None, fill_value=None, **kwargs):

Compares positions between two data arrays and interpolates array to the position of like if necessary

Parameters
----------
array : DataArray
    DataArray to interpolate to the position of like
like : DataArray
    DataArray with desired grid positions for source array
padding : {None, 'fill', 'extend', 'periodic', dict}, optional
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)
    * 'periodic': Set values by wrapping around the array on the specified
        axes. (i.e. a periodic boundary condition.)
    Optionally a dict mapping axis name to seperate values for each axis
    can be passed.
fill_value : float, optional
    The value to use in the boundary condition when `padding='fill'`.

Returns
-------
array : DataArray
    Source data array with updated positions along axes matching with target array

[docstring: xgcm.grid.Grid._1d_grid_ufunc_dispatch (xgcm/grid.py, line 728)]
signature: def _1d_grid_ufunc_dispatch(self, funcname, data: Union[xr.DataArray, Dict[str, xr.DataArray]], axis, to=None, metric_weighted: Optional[Union[str, Iterable[str], Dict[str, Union[str, Iterable[str]]]]]=None, other_component: Optional[Dict[str, xr.DataArray]]=None, **kwargs):

Calls appropriate 1D grid ufuncs on data, along the specified axes, sequentially.

Parameters
----------
axis : str or list or tuple
    Name of the axis on which to act. Multiple axes can be passed as list or
    tuple (e.g. ``['X', 'Y']``). Functions will be executed over each axis in the
    given order.
to : str or dict, optional
    The direction in which to shift the array (can be ['center','left','right','inner','outer']).
    Can be passed as a single str to use for all axis, or as a dict with separate values for each axis.
    If not specified, the `default_shifts` stored in each Axis object will be used for that axis.

[docstring: xgcm.grid.Grid._create_1d_grid_ufunc_signatures (xgcm/grid.py, line 838)]
signature: def _create_1d_grid_ufunc_signatures(self, da, axis, to) -> List[_GridUFuncSignature]:

Create a list of signatures to pass to apply_grid_ufunc.

Created from data, list of input axes, and list of target axis positions.
One separate signature is created for each axis the 1D ufunc is going to be applied over.

[docstring: xgcm.grid.Grid.apply_as_grid_ufunc (xgcm/grid.py, line 866)]
signature: def apply_as_grid_ufunc(self, func: Callable, *args: xr.DataArray, axis: Optional[Sequence[Sequence[str]]]=None, signature: Union[str, _GridUFuncSignature]='', padding_width: Optional[Mapping[str, Tuple[int, int]]]=None, padding: Optional[Union[str, Mapping[str, str]]]=None, fill_value: Optional[Union[float, Mapping[str, float]]]=None, dask: Literal['forbidden', 'parallelized', 'allowed']='forbidden', map_overlap: bool=False, **kwargs):

Apply a function to the given arguments in a grid-aware manner.

The relationship between xgcm axes on the input and output are specified by
`signature`. Wraps xarray.apply_ufunc, but determines the core dimensions
from the grid and signature passed.

Parameters
----------
func : callable
    Function to call like `func(*args, **kwargs)` on numpy-like unlabeled
    arrays (`.data`).

    Passed directly on to `xarray.apply_ufunc`.
*args : xarray.DataArray
    One or more xarray DataArray objects to apply the function to.
axis : Sequence[Sequence[str]], optional
    Names of xgcm.Axes on which to act, for each array in args. Multiple axes can be passed as a sequence (e.g. ``['X', 'Y']``).
    Function will be executed over all Axes simultaneously, and each Axis must be present in the Grid.
signature : string
    Grid universal function signature. Specifies the xgcm.Axis names and
    positions for each input and output variable, e.g.,

    ``"(X:center)->(X:left)"`` for ``diff_center_to_left(a)``.
padding_width : Dict[str: Tuple[int, int]
    The number of values used to pad the two sides of each array.
    Supplied in a mapping of the form {axis_name: (lower_width, upper_width)}.
padding : {None, 'fill', 'extend', 'periodic', dict}, optional
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)
    * 'periodic': Set values by wrapping around the array on the specified
        axes. (i.e. a periodic boundary condition.)
    Optionally a dict mapping axis name to seperate values for each axis
    can be passed.
fill_value : {float, dict}, optional
    The value to use in boundary conditions with `padding='fill'`.
    Optionally a dict mapping axis name to separate values for each axis
    can be passed. Default is 0.
dask : {"forbidden", "allowed", "parallelized"}, default: "forbidden"
    How to handle applying to objects containing lazy data in the form of
    dask arrays. Passed directly on to `xarray.apply_ufunc`.
map_overlap : bool, optional
    Whether or not to automatically apply the function along chunked core dimensions using dask.array.map_overlap.
    Default is False. If True, will need to be accompanied by dask='allowed'.

Returns
-------
results
    The result of the call to `xarray.apply_ufunc`, but including the coordinates
    given by the signature, which are read from the grid. Output is either a single
    object or a tuple of such objects.

See Also
--------
apply_as_grid_ufunc
as_grid_ufunc

[docstring: xgcm.grid.Grid.interp (xgcm/grid.py, line 970)]
signature: def interp(self, da, axis, **kwargs):

Interpolate neighboring points to the intermediate grid point along
this axis.


Parameters
----------
axis : str or list or tuple
    Name of the axis on which to act. Multiple axes can be passed as list or
    tuple (e.g. ``['X', 'Y']``). Functions will be executed over each axis in the
    given order.
to : str or dict, optional
    The direction in which to shift the array (can be ['center','left','right','inner','outer']).
    If not specified, default will be used.
    Optionally a dict with seperate values for each axis can be passed (see example)
padding : None or str or dict, optional
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)

    Optionally a dict with separate values for each axis can be passed (see example)
fill_value : {float, dict}, optional
    The value to use in the boundary condition with `padding='fill'`.
    Optionally a dict with seperate values for each axis can be passed (see example)
vector_partner : dict, optional
    A single key (string), value (DataArray).
    Optionally a dict with seperate values for each axis can be passed (see example)
metric_weighted : str or tuple of str or dict, optional
    Optionally use metrics to multiply/divide with appropriate metrics before/after the operation.
    E.g. if passing `metric_weighted=['X', 'Y']`, values will be weighted by horizontal area.
    If `False` (default), the points will be weighted equally.
    Optionally a dict with seperate values for each axis can be passed.

Returns
-------
da_i : xarray.DataArray
    The interpolated data

Examples
--------
Each keyword argument can be provided as a `per-axis` dictionary. For instance,
if a global 2D dataset should be interpolated on both X and Y axis, but it is
only periodic in the X axis (and should be padded along the Y axis), we can
do this:

>>> grid.interp(da, ["X", "Y"], padding={"X": "periodic", "Y": "fill"})

[docstring: xgcm.grid.Grid.diff (xgcm/grid.py, line 1025)]
signature: def diff(self, da, axis, **kwargs):

Difference neighboring points to the intermediate grid point.

Parameters
----------
axis : str or list or tuple
    Name of the axis on which to act. Multiple axes can be passed as list or
    tuple (e.g. ``['X', 'Y']``). Functions will be executed over each axis in the
    given order.
to : str or dict, optional
    The direction in which to shift the array (can be ['center','left','right','inner','outer']).
    If not specified, default will be used.
    Optionally a dict with seperate values for each axis can be passed (see example)
padding : None or str or dict, optional
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)

    Optionally a dict with separate values for each axis can be passed (see example)
fill_value : {float, dict}, optional
    The value to use in the boundary condition with `padding='fill'`.
    Optionally a dict with seperate values for each axis can be passed (see example)
vector_partner : dict, optional
    A single key (string), value (DataArray).
    Optionally a dict with seperate values for each axis can be passed (see example)
metric_weighted : str or tuple of str or dict, optional
    Optionally use metrics to multiply/divide with appropriate metrics before/after the operation.
    E.g. if passing `metric_weighted=['X', 'Y']`, values will be weighted by horizontal area.
    If `False` (default), the points will be weighted equally.
    Optionally a dict with seperate values for each axis can be passed.

Returns
-------
da_i : xarray.DataArray
    The differenced data

Examples
--------
Each keyword argument can be provided as a `per-axis` dictionary. For instance,
if a global 2D dataset should be differenced on both X and Y axis, but the fill
value at the boundary should be differenc for each axis, we can do this:

>>> grid.diff(da, ["X", "Y"], fill_value={"X": 0, "Y": 100})

[docstring: xgcm.grid.Grid.min (xgcm/grid.py, line 1077)]
signature: def min(self, da, axis, **kwargs):

Minimum of neighboring points on the intermediate grid point.

        Parameters
----------
axis : str or list or tuple
    Name of the axis on which to act. Multiple axes can be passed as list or
    tuple (e.g. ``['X', 'Y']``). Functions will be executed over each axis in the
    given order.
to : str or dict, optional
    The direction in which to shift the array (can be ['center','left','right','inner','outer']).
    If not specified, default will be used.
    Optionally a dict with seperate values for each axis can be passed (see example)
padding : None or str or dict, optional
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)

    Optionally a dict with separate values for each axis can be passed (see example)
fill_value : {float, dict}, optional
    The value to use in the boundary condition with `padding='fill'`.
    Optionally a dict with seperate values for each axis can be passed (see example)
vector_partner : dict, optional
    A single key (string), value (DataArray).
    Optionally a dict with seperate values for each axis can be passed (see example)
metric_weighted : str or tuple of str or dict, optional
    Optionally use metrics to multiply/divide with appropriate metrics before/after the operation.
    E.g. if passing `metric_weighted=['X', 'Y']`, values will be weighted by horizontal area.
    If `False` (default), the points will be weighted equally.
    Optionally a dict with seperate values for each axis can be passed.

Returns
-------
da_i : xarray.DataArray
    The mimimum data

Examples
--------
Each keyword argument can be provided as a `per-axis` dictionary. For instance,
if we want to find the minimum of sourrounding grid cells for a global 2D dataset
in both X and Y axis, but the fill value at the boundary should be different
for each axis, we can do this:

>>> grid.min(da, ["X", "Y"], fill_value={"X": 0, "Y": 100})

[docstring: xgcm.grid.Grid.max (xgcm/grid.py, line 1130)]
signature: def max(self, da, axis, **kwargs):

Maximum of neighboring points on the intermediate grid point.

Parameters
----------
axis : str or list or tuple
    Name of the axis on which to act. Multiple axes can be passed as list or
    tuple (e.g. ``['X', 'Y']``). Functions will be executed over each axis in the
    given order.
to : str or dict, optional
    The direction in which to shift the array (can be ['center','left','right','inner','outer']).
    If not specified, default will be used.
    Optionally a dict with seperate values for each axis can be passed (see example)
padding : None or str or dict, optional
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)

    Optionally a dict with separate values for each axis can be passed (see example)
fill_value : {float, dict}, optional
    The value to use in the boundary condition with `padding='fill'`.
    Optionally a dict with seperate values for each axis can be passed (see example)
vector_partner : dict, optional
    A single key (string), value (DataArray).
    Optionally a dict with seperate values for each axis can be passed (see example)
metric_weighted : str or tuple of str or dict, optional
    Optionally use metrics to multiply/divide with appropriate metrics before/after the operation.
    E.g. if passing `metric_weighted=['X', 'Y']`, values will be weighted by horizontal area.
    If `False` (default), the points will be weighted equally.
    Optionally a dict with seperate values for each axis can be passed.

Returns
-------
da_i : xarray.DataArray
    The maximum data

Examples
--------
Each keyword argument can be provided as a `per-axis` dictionary. For instance,
if we want to find the maximum of sourrounding grid cells for a global 2D dataset
in both X and Y axis, but the fill value at the boundary should be different
for each axis, we can do this:

>>> grid.max(da, ["X", "Y"], fill_value={"X": 0, "Y": 100})

[docstring: xgcm.grid.Grid.cumsum (xgcm/grid.py, line 1183)]
signature: def cumsum(self, da: xr.DataArray, axis: Union[str, Iterable[str]], to=None, padding=None, fill_value=None, metric_weighted=None, reverse=False, **kwargs) -> xr.DataArray:

Cumulatively sum a DataArray, transforming to the intermediate axis
position.

Parameters
----------
da: xarray.DataArray
    Data to apply cumsum to.
axis : str or list or tuple
    Name of the axis on which to act. Multiple axes can be passed as list or
    tuple (e.g. ``['X', 'Y']``). Functions will be executed over each axis in the
    given order.
to : str or dict, optional
    The direction in which to shift the array (can be ['center','left','right','inner','outer']).
    If not specified, default will be used.
    Optionally a dict with seperate values for each axis can be passed (see example)
padding : None or str or dict, optional
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)

    Optionally a dict with separate values for each axis can be passed (see example)
fill_value : {float, dict}, optional
    The value to use in the boundary condition with `padding='fill'`.
    Optionally a dict with seperate values for each axis can be passed (see example)
metric_weighted : str or tuple of str or dict, optional
    Optionally use metrics to multiply/divide with appropriate metrics before/after the operation.
    E.g. if passing `metric_weighted=['X', 'Y']`, values will be weighted by horizontal area.
    If `False` (default), the points will be weighted equally.
    Optionally a dict with seperate values for each axis can be passed.
reverse : bool or dict, optional
    If `True`, accumulate from the high-index end of the axis toward the
    low-index end, so that the cumulative total starts from the last
    element rather than the first (the default, `False`, accumulates from
    low index to high index). Implemented by flipping the data along the
    core dimension, cumulatively summing, and flipping the result back.
    Optionally a dict with separate values for each axis can be passed;
    it may only name axes that appear in `axis` (a `ValueError` is raised
    otherwise).

Returns
-------
da_i : xarray.DataArray
    The cumsummed data

Examples
--------
Each keyword argument can be provided as a `per-axis` dictionary. For instance,
if we want to compute the cumulative sum of global 2D dataset
in both X and Y axis, but the fill value at the boundary should be different
for each axis, we can do this:

>>> grid.max(da, ["X", "Y"], fill_value={"X": 0, "Y": 100})

[docstring: xgcm.grid.Grid.diff_2d_vector (xgcm/grid.py, line 1476)]
signature: def diff_2d_vector(self, vector, **kwargs):

Difference a 2D vector to the intermediate grid point. This method is
only necessary for complex grid topologies.

Parameters
----------
vector : dict
    A dictionary with two entries. Keys are axis names, values are
    vector components along each axis.

%(neighbor_binary_func.parameters.no_f)s

Returns
-------
vector_diff : dict
    A dictionary with two entries. Keys are axis names, values
    are differenced vector components along each axis

[docstring: xgcm.grid.Grid.interp_2d_vector (xgcm/grid.py, line 1497)]
signature: def interp_2d_vector(self, vector, **kwargs):

Interpolate a 2D vector to the intermediate grid point. This method is
only necessary for complex grid topologies.

Parameters
----------
vector : dict
    A dictionary with two entries. Keys are axis names, values are
    vector components along each axis.
to : {'center', 'left', 'right', 'inner', 'outer'}
    The direction in which to shift the array. If not specified,
    default will be used.
padding : {None, 'fill', 'extend'}
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)

fill_value : float, optional
    The value to use in the boundary condition with `padding='fill'`.
vector_partner : dict, optional
    A single key (string), value (DataArray)

Returns
-------
vector_interp : dict
    A dictionary with two entries. Keys are axis names, values
    are interpolated vector components along each axis

[docstring: xgcm.grid.Grid.derivative (xgcm/grid.py, line 1534)]
signature: def derivative(self, da, axis, **kwargs):

Take the centered-difference derivative along specified axis.

Parameters
----------
axis : str or list or tuple
    Name of the axis on which to act. Multiple axes can be passed as list or
    tuple (e.g. ``['X', 'Y']``). Functions will be executed over each axis in the
    given order.
to : str or dict, optional
    The direction in which to shift the array (can be ['center','left','right','inner','outer']).
    If not specified, default will be used.
    Optionally a dict with seperate values for each axis can be passed (see example)
padding : None or str or dict, optional
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)

    Optionally a dict with separate values for each axis can be passed (see example)
fill_value : {float, dict}, optional
    The value to use in the boundary condition with `padding='fill'`.
    Optionally a dict with seperate values for each axis can be passed (see example)
vector_partner : dict, optional
    A single key (string), value (DataArray).
    Optionally a dict with seperate values for each axis can be passed (see example)
metric_weighted : str or tuple of str or dict, optional
    Optionally use metrics to multiply/divide with appropriate metrics before/after the operation.
    E.g. if passing `metric_weighted=['X', 'Y']`, values will be weighted by horizontal area.
    If `False` (default), the points will be weighted equally.
    Optionally a dict with seperate values for each axis can be passed.

Returns
-------
da_i : xarray.DataArray
    The differentiated data

[docstring: xgcm.grid.Grid.integrate (xgcm/grid.py, line 1580)]
signature: def integrate(self, da, axis, **kwargs):

Perform finite volume integration along specified axis or axes,
accounting for grid metrics. (e.g. cell length, area, volume)

Parameters
----------
axis : str, list of str
    Name of the axis on which to act
**kwargs: dict
    Additional arguments passed to `xarray.DataArray.sum`

Returns
-------
da_i : xarray.DataArray
    The integrated data

[docstring: xgcm.grid.Grid.cumint (xgcm/grid.py, line 1607)]
signature: def cumint(self, da, axis, **kwargs):

Perform cumulative integral along specified axis or axes,
accounting for grid metrics. (e.g. cell length, area, volume)

Parameters
----------
axis : str or list or tuple
    Name of the axis on which to act. Multiple axes can be passed as list or
    tuple (e.g. ``['X', 'Y']``). Functions will be executed over each axis in the
    given order.
to : str or dict, optional
    The direction in which to shift the array (can be ['center','left','right','inner','outer']).
    If not specified, default will be used.
    Optionally a dict with separate values for each axis can be passed (see example)
padding : None or str or dict, optional
    A flag indicating how to handle padding at exterior grid boundaries:

    * None:  Do not apply any boundary conditions. Raise an error if
      boundary conditions are required for the operation.
    * 'fill':  Set values outside the array boundary to fill_value
      (i.e. a Dirichlet boundary condition.)
    * 'extend': Set values outside the array to the nearest array
      value. (i.e. a limited form of Neumann boundary condition.)

    Optionally a dict with separate values for each axis can be passed.
fill_value : {float, dict}, optional
    The value to use in the boundary condition with `padding='fill'`.
    Optionally a dict with separate values for each axis can be passed.
metric_weighted : str or tuple of str or dict, optional
    Optionally use metrics to multiply/divide with appropriate metrics before/after the operation.
    E.g. if passing `metric_weighted=['X', 'Y']`, values will be weighted by horizontal area.
    If `False` (default), the points will be weighted equally.
    Optionally a dict with seperate values for each axis can be passed.
reverse : bool or dict, optional
    If `True`, accumulate from the high-index end of the axis toward the
    low-index end, so that the cumulative integral starts from the last
    element rather than the first (the default, `False`, accumulates from
    low index to high index). Forwarded to :meth:`Grid.cumsum`.
    Optionally a dict with separate values for each axis can be passed;
    it may only name axes that appear in `axis` (a `ValueError` is raised
    otherwise).

Returns
-------
da_i : xarray.DataArray
    The cumulatively integrated data

[docstring: xgcm.grid.Grid.average (xgcm/grid.py, line 1662)]
signature: def average(self, da, axis, **kwargs):

Perform weighted mean reduction along specified axis or axes,
accounting for grid metrics. (e.g. cell length, area, volume)

Parameters
----------
axis : str, list of str
    Name of the axis on which to act
**kwargs: dict
    Additional arguments passed to `xarray.DataArray.weighted.mean`

Returns
-------
da_i : xarray.DataArray
    The averaged data

[docstring: xgcm.grid.Grid.transform (xgcm/grid.py, line 1687)]
signature: def transform(self, da, axis, target, **kwargs):

Convert an array of data to new 1D-coordinates along `axis`.
The method takes a multidimensional array of data `da` and
transforms it onto another data_array `target_data` in the
direction of the axis (for each 1-dimensional 'column').

`target_data` can be e.g. the existing coordinate along an
axis, like depth. xgcm automatically detects the appropriate
coordinate and then transforms the data from the input
positions to the desired positions defined in `target`. This
is the default behavior. The method can also be used for more
complex cases like transforming a dataarray into new
coordinates that are defined by e.g. a tracer field like
temperature, density, etc.

Currently three methods are supported to carry out the
transformation:

- 'linear': Values are linear interpolated between 1D columns
  along `axis` of `da` and `target_data`. This method requires
  `target_data` to increase/decrease monotonically. `target`
  values are interpreted as new cell centers in this case. By
  default this method will return nan for values in `target` that
  are outside of the range of `target_data`, setting
  `mask_edges=False` results in the default np.interp behavior of
  repeated values.

- 'log': Same as 'linear', but with values interpolated
  logarithmically between 1D columns. Operates by applying `np.log`
  to the target and target data values prior to linear interpolation.

- 'conservative': Values are transformed while conserving the
  integral of `da` along each 1D column. This method can be used
  with non-monotonic values of `target_data`. Currently this will
  only work with extensive quantities (like heat, mass, transport)
  but not with intensive quantities (like temperature, density,
  velocity). N given `target` values are interpreted as cell-bounds
  and the returned array will have N-1 elements along the newly
  created coordinate, with coordinate values that are interpolated
  between `target` values.

Parameters
----------
da : xr.DataArray
    Input data
axis : str
    Name of the axis on which to act
target : {np.array, xr.DataArray}
    Target points for transformation. Depending on the method is
    interpreted as cell center (method='linear' and method='log') or
    cell bounds (method='conservative).
    Values correspond to `target_data` or the existing coordinate
    along the axis (if `target_data=None`). The name of the
    resulting new coordinate is determined by the input type.
    When passed as numpy array the resulting dimension is named
    according to `target_data`, if provided as xr.Dataarray
    naming is inferred from the `target` input.
target_data : xr.DataArray, optional
    Data to transform onto (e.g. a tracer like density or temperature).
    Defaults to None, which infers the appropriate coordinate along
    `axis` (e.g. the depth).
method : str, optional
    Method used to transform, by default "linear"
mask_edges : bool, optional
    If activated, `target` values outside the range of `target_data`
    are masked with nan, by default True. Only applies to 'linear' and
    'log' methods.
bypass_checks : bool, optional
    Only applies for `method='linear'` and `method='log'`.
    Option to bypass logic to flip data if monotonically decreasing along the axis.
    This will improve performance if True, but the user needs to ensure that values
    are increasing along the axis.
suffix : str, optional
    Customizable suffix to the name of the output array. This will
    be added to the original name of `da`. Defaults to `_transformed`.

Returns
-------
xr.DataArray
    The transformed data
