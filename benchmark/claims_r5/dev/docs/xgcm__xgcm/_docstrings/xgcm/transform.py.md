# Docstrings from xgcm/transform.py (Python; signature line and docstring only, code bodies not shown)

[docstring: xgcm.transform (xgcm/transform.py, line 1)]
signature: module xgcm.transform

Classes and functions for 1D coordinate transformation.

[docstring: xgcm.transform.interp_1d_linear (xgcm/transform.py, line 44)]
signature: def interp_1d_linear(phi, theta, target_theta_levels, mask_edges=False, bypass_checks=False, logarithmic=False):

Vectorized interpolation of scalar phi to isosurfaces of scalar theta
along the final axis.

Parameters
----------
phi : array_like
    Array of shape (..., n), scalar field to be interpolated
theta : array_like
    Array of shape (..., n), scalar field which defines the isosurfaces
target_theta_levels : array_like
    Array of shape (m) specificying target isosurface levels
mask_edges : bool, optional
    Determines how to handle theta values that exceed the bounds of
    target_theta_levels. If False, fill with nearest valid values. If
    True, fill with NaNs.
bypass_checks : bool, optional
    Option to bypass logic to flip data if monotonically decreasing along the axis.
    This will improve performance if True, but the user needs to ensure that values
    are increasing alon the axis.
logarithmic : bool, optional
    Apply a logarithmic transform to theta and target_theta_levels so that the
    interpolation is done in logarithmic, rather than linear, space. In turn, theta
    must be positive. Defaults to False.

Returns
-------
phi_interp : array
    Array of shape (..., m) of phi interpolated to theta isosurfaces.

[docstring: xgcm.transform.interp_1d_conservative (xgcm/transform.py, line 145)]
signature: def interp_1d_conservative(phi, theta, target_theta_bins):

Accumulate extensive cell-centered quantity phi into new vertical coordinate
defined by scalar theta.

Parameters
----------
phi : array_like
    Array of shape (..., n) defining an extensive quanitity in a cell
    bounded by two vertices.
theta : array_like
    Array of shape (..., n+1) giving values of scalar theta  on the
    cell vertices. Phi is assumed to vary linearly between vertices.
target_theta_bins : array_like
    Array of shape (m) defining the bounds of bins in which to accumulate
    phi.

Returns
-------
phi_accum : array_like
    Array of shape (..., m-1) giving the values of phi partitioned into
    specified theta bins.

[docstring: xgcm.transform.input_handling (xgcm/transform.py, line 197)]
signature: def input_handling(func):

Decorator that handles input naming for interpolations.

[docstring: xgcm.transform.transform (xgcm/transform.py, line 279)]
signature: def transform(grid, axis_name, da, target, target_data=None, target_dim=None, method='linear', mask_edges=True, bypass_checks=False, suffix='_transformed'):

Convert an array of data to new 1D-coordinates.
The method takes a multidimensional array of data `da` and
transforms it onto another data_array `target_data` in the
direction of the axis (for each 1-dimensional 'column').
`target_data` can be e.g. the existing coordinate along an
axis, like depth. xgcm automatically detects the appropriate
coordinate and then transforms the data from the input
positions to the desired positions defined in `target`. This
is the default behavior. If the `target` has more than one
dimension, the `target_dim` has to be explicitly set. Otherwise,
it is inferred from `target`. The method can also be used for more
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
  between `target` values. This method does currently not work
  for multi-dimensional targets.
Parameters
----------
grid : xgcm.Grid
    xgcm Grid object
axis_name : str
    Name of the axis along which to operate
da : xr.DataArray
    Input data
target : {np.array, xr.DataArray}
    Target points for transformation. Depending on the method is
    interpreted as cell center (method='linear' and method='log') or
    cell bounds (method='conservative).
    Values correspond to `target_data` or the existing coordinate
    along the axis (if `target_data=None`).
target_data : xr.DataArray, optional
    Data to transform onto (e.g. a tracer like density or temperature).
    Defaults to None, which infers the appropriate coordinate along
    `axis` (e.g. the depth).
target_dim : str, optional
    Dimension name associated with the `target` points. If `target` has more than one dimension, this
    parameter must be explicitly set to specify which dimension corresponds to the transformation. If `target`
    is one-dimensional, `target_dim` is inferred automatically.
method : str, optional
    Method used to transform, by default "linear"
mask_edges : bool, optional
    If activated, `target` values outside the range of `target_data`
    are masked with nan, by default True. Only applies to 'linear' and 'log'
    methods.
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

Notes
-----
- If `target` is multi-dimensional, you must specify `target_dim` explicitly.
- If `target_dim` is not specified and `target_data` has no name, a default name "TRANSFORMED_DIMENSION" will be used for the transformed dimension.
- For `conservative` transformations, `target_data` must be located on cell bounds.
