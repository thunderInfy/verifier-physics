# Docstrings from xgcm/grid_ufunc.py (Python; signature line and docstring only, code bodies not shown)

[docstring: xgcm.grid_ufunc._restore_input_dim_order (xgcm/grid_ufunc.py, line 56)]
signature: def _restore_input_dim_order(results, args, sig, in_core_dims, out_core_dims):

Transpose each output so it follows the input DataArrays' dimension order.

``xr.apply_ufunc`` moves core dimensions to the end of the output and does
not move them back, so an input with dims ``('tile', 'j', 'i')`` operated on
along ``j`` comes back as ``('tile', 'i', 'j')``. Here we restore the
original ordering, accounting for core dims that get renamed when they change
grid position (e.g. ``j`` -> ``jg``) and for genuinely-new output dims.

[docstring: xgcm.grid_ufunc._check_data_input (xgcm/grid_ufunc.py, line 106)]
signature: def _check_data_input(data: Union[xr.DataArray, Dict[str, xr.DataArray]], grid: 'Grid') -> Union[xr.DataArray, Dict[str, xr.DataArray]]:

Checks for valid data input (either a scalar or a single vector component). Checks types and that vector component axes actually exist

[docstring: xgcm.grid_ufunc._GridUFuncSignature (xgcm/grid_ufunc.py, line 147)]
signature: class _GridUFuncSignature:

Core xGCM Axes and grid positions signature for a given function.

Based on the signature provided by generalized ufuncs in NumPy, and in xarray.

[docstring: xgcm.grid_ufunc._GridUFuncSignature.__init__ (xgcm/grid_ufunc.py, line 161)]
signature: def __init__(self, in_ax_names: T_AX_POS_LIST, in_ax_positions: T_AX_POS_LIST, out_ax_names: T_AX_POS_LIST, out_ax_positions: T_AX_POS_LIST):

Construct the grid signature directly from its internal attributes.

[docstring: xgcm.grid_ufunc._GridUFuncSignature.__str__ (xgcm/grid_ufunc.py, line 183)]
signature: def __str__(self):

The string representation of this signature object

[docstring: xgcm.grid_ufunc._GridUFuncSignature.from_string (xgcm/grid_ufunc.py, line 203)]
signature: def from_string(cls, signature: str) -> '_GridUFuncSignature':

Constructs the grid signature from its string representation.

[docstring: xgcm.grid_ufunc._GridUFuncSignature.from_type_hints (xgcm/grid_ufunc.py, line 215)]
signature: def from_type_hints(cls, hints: Dict[str, Any]) -> '_GridUFuncSignature':

Constructs the grid signature from the type hints of a function, and returns it ready for parsing.

Type hints must first be obtained using `typing.get_type_hints(ufunc, include_extras=True)`.

[docstring: xgcm.grid_ufunc._GridUFuncSignature.equivalent (xgcm/grid_ufunc.py, line 230)]
signature: def equivalent(self, other: '_GridUFuncSignature') -> bool:

Whether or not two signatures are equivalent.

Axes names in signatures are dummy variables, so an exact string match is not required.
Our comparison strategy is to instead work through both signatures left to right, replacing all occurrences
of each dummy index with names drawn from a common list. If after this process the replaced names are not
identical, the signatures must not be equivalent. Axes positions do have to match exactly.

[docstring: xgcm.grid_ufunc._parse_signature_from_string (xgcm/grid_ufunc.py, line 266)]
signature: def _parse_signature_from_string(signature: str) -> Tuple[T_AX_POS_LIST, T_AX_POS_LIST, T_AX_POS_LIST, T_AX_POS_LIST]:

Parse string signatures for a grid-aware universal function.

The way this parser works excludes using Axis names that match possible xgcm
axis positions, i.e. ['center', 'left', 'right', 'inner', 'outer'].

[docstring: xgcm.grid_ufunc._parse_signature_from_type_hints (xgcm/grid_ufunc.py, line 304)]
signature: def _parse_signature_from_type_hints(hints: Dict[str, Any]) -> Tuple[T_AX_POS_LIST, T_AX_POS_LIST, T_AX_POS_LIST, T_AX_POS_LIST]:

Parse signatures from type annotations for a grid-aware universal function.

The way this parser works excludes using Axis names that match possible xgcm
axis positions, i.e. ['center', 'left', 'right', 'inner', 'outer'].

[docstring: xgcm.grid_ufunc._maybe_multiple_return_vals (xgcm/grid_ufunc.py, line 365)]
signature: def _maybe_multiple_return_vals(return_hint):

if ufunc returns multiple values (each of which might be annotated) we must extract from Tuple first

[docstring: xgcm.grid_ufunc.GridUFunc (xgcm/grid_ufunc.py, line 373)]
signature: class GridUFunc:

Binds a numpy ufunc into a "grid-aware ufunc", meaning that when called ufunc is wrapped by `apply_as_grid_ufunc`.

Parameters
----------
ufunc : function
    Function to call like `func(*args, **kwargs)` on numpy-like unlabeled
    arrays (`.data`). Passed directly on to `xarray.apply_ufunc`.
signature : string
    Grid universal function signature. Specifies the xgcm.Axis names and
    positions for each input and output variable, e.g.,

    ``"(X:center)->(X:left)"`` for ``diff_center_to_left(a)`.
padding_width : Dict[str: Tuple[int, int], optional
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
**kwargs
    Keyword arguments are passed directly onto xarray.apply_ufunc.
    (As such then kwargs should not be xarray data objects, as they will not be subject to
    alignment, nor downcast to numpy-like arrays.)

Returns
-------
grid_ufunc : callable
    Class which when called consumes and produces xarray objects, whose xgcm Axis
    names and positions must conform to the pattern specified by `signature`.
    Calling function has an additional positional argument `grid`, of type `xgcm.Grid`,
    and another additional positional argument `axis`, of type Sequence[Tuple[str]],
    so that `func`'s new signature is `func(grid, *args, axis, **kwargs)`.
    The grid and axis arguments are passed on to `apply_grid_ufunc`.

See Also
--------
as_grid_ufunc
apply_as_grid_ufunc
Grid.apply_as_grid_ufunc

[docstring: xgcm.grid_ufunc.GridUFunc._get_signature_from_str_or_type_hints (xgcm/grid_ufunc.py, line 473)]
signature: def _get_signature_from_str_or_type_hints(ufunc, str_sig: Optional[str]) -> _GridUFuncSignature:

Get grid ufunc signature, either from type hints or from string signature kwarg

[docstring: xgcm.grid_ufunc.as_grid_ufunc (xgcm/grid_ufunc.py, line 565)]
signature: def as_grid_ufunc(signature: str='', padding_width: Optional[Mapping[str, Tuple[int, int]]]=None, **kwargs) -> Callable:

Decorator which turns a numpy ufunc into a "grid-aware ufunc".

Parameters
----------
ufunc : callable
    Function to call like `func(*args, **kwargs)` on numpy-like unlabeled
    arrays (`.data`). Passed directly on to `xarray.apply_ufunc`.
signature : string
    Grid universal function signature. Specifies the xgcm.Axis names and
    positions for each input and output variable, e.g.,

    ``"(X:center)->(X:left)"`` for ``diff_center_to_left(a)``.
padding_width : Dict[str: Tuple[int, int], optional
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
**kwargs
    Keyword arguments are passed directly onto xarray.apply_ufunc.
    (As such then kwargs should not be xarray data objects, as they will not be subject to
    alignment, nor downcast to numpy-like arrays.)

Returns
-------
grid_ufunc : callable
    Function which consumes and produces xarray objects, whose xgcm Axis
    names and positions must conform to the pattern specified by `signature`.
    Function has an additional positional argument `grid`, of type `xgcm.Grid`,
    and another additional positional argument `axis`, of type Sequence[Tuple[str]],
    so that `func`'s new signature is `func(grid, *args, axis, **kwargs)`.
    The grid and axis arguments are passed on to `apply_grid_ufunc`.

See Also
--------
apply_as_grid_ufunc
Grid.apply_as_grid_ufunc

[docstring: xgcm.grid_ufunc.apply_as_grid_ufunc (xgcm/grid_ufunc.py, line 661)]
signature: def apply_as_grid_ufunc(func: Callable, *args: Union[xr.DataArray, Dict[str, xr.DataArray]], axis: Optional[Sequence[Sequence[str]]]=None, grid: Optional['Grid']=None, signature: Union[str, _GridUFuncSignature]='', padding_width: Optional[Mapping[str, Tuple[int, int]]]=None, padding: Optional[Union[str, Mapping[str, str]]]=None, fill_value: Optional[Union[float, Mapping[str, float]]]=None, dask: Literal['forbidden', 'parallelized', 'allowed']='forbidden', map_overlap: bool=False, pad_before_func: bool=True, other_component: Optional[Union[Dict[str, xr.DataArray], Sequence[Dict[str, xr.DataArray]]]]=None, **kwargs) -> List[Any]:

Apply a function to the given arguments in a grid-aware manner.

The relationship between xgcm axes on the input and output are specified by
`signature`. Wraps xarray.apply_ufunc, but determines the core dimensions
from the grid and signature passed.

Parameters
----------
func : function
    Function to call like `func(*args, **kwargs)` on numpy-like unlabeled
    arrays (`.data`).
    Passed directly on to `xarray.apply_ufunc`.
*args : xarray.DataArray
    One or more input argument to apply the function to. Inputs can be either scalar fields (xr.Dataarray)
    Or vector components (Dictionaries mapping the axis parallel to the vector direction to an xr.Dataarray).
    If vector components are provided, complex grids may require input to `other_component` (see below).
axis : Sequence[Sequence[str]], optional
    Names of xgcm.Axes on which to act, for each array in args. Multiple axes can be passed as a sequence (e.g. ``['X', 'Y']``).
    Function will be executed over all Axes simultaneously, and each Axis must be present in the Grid.
grid : xgcm.Grid
    The xgcm Grid object which contains the various xgcm.Axis named in the axis kwarg, with positions matching the
     first half of the `signature`.
signature : string
    Grid universal function signature. Specifies the relationship between xgcm.Axis positions before and after the
    operation for each input and output variable, e.g.,

    ``signature="(X:center)->(X:left)"`` for ``func=diff_center_to_left(a)``.

    The axis names in the signature are dummy variables, so do not have to present in the Grid. Instead, these dummy
    variables will be identified with the actual named Axes in the `axis` kwarg in order of appearance. For
    instance, ``"(Z:center)->(Z:left)"`` is equivalent to ``"(X:center)->(X:left)"`` - both choices of `signature`
    require only that there is exactly one xgcm.Axis name in `axis` which exists in Grid and starts on position
    `center`.
padding_width : Dict[str: Tuple[int, int]
    The number of values used to pad the two sides of each array.
    Supplied in a mapping of the form {dummy_axis_name: (lower_width, upper_width)}.
    The axis names here are again dummy variables, each of which must be present in the signature.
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
pad_before_func : bool, optional
    Whether padding should occur before applying func or after it. Default is True.
    (For no padding at all pass `padding_width=None`).
other_component : Union[None, Dict[str,xr.DataArray], Sequence[Dict[str,xr.DataArray]]], default: None
    Matching vector component for input provided as dictionary. Needed for complex vector padding.
    For multiple arguments, `other_components` needs to provide one element per input.
**kwargs
    Keyword arguments are passed directly onto xarray.apply_ufunc.
    (As such then kwargs should not be xarray data objects, as they will not be subject to
    alignment, nor downcast to numpy-like arrays.)

Returns
-------
results
    The result of the call to `xarray.apply_ufunc`, but including the coordinates
    given by the signature, which are read from the grid. Output is either a single
    object or a tuple of such objects.

See Also
--------
as_grid_ufunc
Grid.apply_as_grid_ufunc
xarray.apply_ufunc

[docstring: xgcm.grid_ufunc._map_func_over_core_dims (xgcm/grid_ufunc.py, line 1057)]
signature: def _map_func_over_core_dims(func, original_args, grid, in_core_dims, padding_width_real_axes, out_dtypes):

Map operation over dask chunks along core dimensions.

Must accept original (unpadded) args in order to get depth of overlap correct.

[docstring: xgcm.grid_ufunc._check_if_length_would_change (xgcm/grid_ufunc.py, line 1139)]
signature: def _check_if_length_would_change(signature: _GridUFuncSignature):

Check if map_overlap can actually handle the complexity of this signature.

[docstring: xgcm.grid_ufunc._rechunk_to_merge_in_boundary_chunks (xgcm/grid_ufunc.py, line 1162)]
signature: def _rechunk_to_merge_in_boundary_chunks(padded_args: Sequence[xr.DataArray], original_args: Sequence[xr.DataArray], padding_width_real_axes: Mapping[str, Tuple[int, int]], grid: 'Grid') -> List[xr.DataArray]:

Merges in any small floating chunks at the edges that were created by the padding operation

[docstring: xgcm.grid_ufunc._get_chunk_pattern_for_merging_boundary (xgcm/grid_ufunc.py, line 1186)]
signature: def _get_chunk_pattern_for_merging_boundary(grid: 'Grid', da: xr.DataArray, original_chunks: Mapping[str, Tuple[int, ...]], padding_width_real_axes: Mapping[str, Tuple[int, int]]) -> Mapping[str, Tuple[int, ...]]:

Calculates the pattern of chunking needed to merge back in small chunks left on boundaries after padding

[docstring: xgcm.grid_ufunc._identify_dummy_axes_with_real_axes (xgcm/grid_ufunc.py, line 1232)]
signature: def _identify_dummy_axes_with_real_axes(sig_in_dummy_ax_names: List[Tuple[str, ...]], axis: Sequence[Sequence[str]]) -> Mapping[str, str]:

Create a mapping between the dummy axis names in the signature and the real axis names of the data passed.
