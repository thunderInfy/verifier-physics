# Docstrings from xgcm/padding.py (Python; signature line and docstring only, code bodies not shown)

[docstring: xgcm.padding (xgcm/padding.py, line 1)]
signature: module xgcm.padding

Handle all padding.

[docstring: xgcm.padding._is_fold_padding (xgcm/padding.py, line 71)]
signature: def _is_fold_padding(padding) -> bool:

True if a (per-axis) padding value requests a north fold.

[docstring: xgcm.padding._position_kind (xgcm/padding.py, line 76)]
signature: def _position_kind(position: str) -> str:

Collapse an xgcm position to the center/edge sublattice it lives on.

[docstring: xgcm.padding._seam_partner_indices (xgcm/padding.py, line 99)]
signature: def _seam_partner_indices(position: str, pivot_seam: str, length: int) -> np.ndarray:

Source indices mirroring a seam-axis dim about the pole (see note above).

[docstring: xgcm.padding._parse_fold_padding (xgcm/padding.py, line 108)]
signature: def _parse_fold_padding(padding: Mapping) -> Dict:

Validate a fold padding value and return a normalized dict.

Returns ``{"fold": <alias str or {axis: position} mapping>, "south": <mode>}``.
The pivot is resolved to X/Y (seam/fold) center-vs-edge roles later (in
``_pad_fold``), once the seam (zonal X) axis is known.

[docstring: xgcm.padding._resolve_pivot (xgcm/padding.py, line 156)]
signature: def _resolve_pivot(pivot, fold_axis: str, seam_axis: str) -> Dict[str, str]:

Resolve a pivot spec to ``{'seam': center|edge, 'fold': center|edge}``.

Here ``'seam'`` is the zonal (X) axis and ``'fold'`` is the meridional (Y)
axis. An explicit ``{axis: position}`` pivot is keyed by the grid's actual
axis names (``seam_axis``/``fold_axis``); a named alias (center/corner/U/V)
maps straight to the X/Y center-edge pair.

[docstring: xgcm.padding._infer_vector_component_axis (xgcm/padding.py, line 230)]
signature: def _infer_vector_component_axis(grid: Grid, da: xr.DataArray) -> str:

Infer the grid axis a vector component is aligned with from its staggering.

A velocity component is edge-staggered (``left``/``right``/``inner``/
``outer``) on exactly its own axis and cell-``center`` on every orthogonal
axis, so the single edge axis unambiguously names the component. Used to
orient the vector sign-flips when a bare ``DataArray`` is padded with an
``other_component`` but the caller did not wrap it in a
``{axis_name: DataArray}`` dict.

[docstring: xgcm.padding._pad_basic (xgcm/padding.py, line 575)]
signature: def _pad_basic(da: xr.DataArray, grid: Grid, padding_width: Dict[str, Tuple[int, int]], padding: Dict[str, str], fill_value: Dict[str, float]):

Implement basic xarray/numpy padding methods

[docstring: xgcm.padding._fold_north_halo (xgcm/padding.py, line 619)]
signature: def _fold_north_halo(da: xr.DataArray, grid: Grid, fold_axis: str, seam_axis: str, pivot: Dict[str, str], width: int, isvector: bool) -> xr.DataArray:

Build the northern (upper) halo for a single field across a north fold.

``fold_axis`` is the meridional (Y) axis whose north edge folds; ``seam_axis``
is the zonal (X) axis it mirrors along. The halo rows are the interior rows
just below the fold, mirrored along X about the pole; vector components
additionally flip sign (the fold is a 180-degree pivot about the pole). See
the module-level note on fold boundaries for the pivot/offset conventions.

[docstring: xgcm.padding._pad_fold (xgcm/padding.py, line 687)]
signature: def _pad_fold(da: Union[xr.DataArray, Dict[str, xr.DataArray]], grid: Grid, padding_width: Dict[str, Tuple[int, int]], padding: Dict[str, str], fill_value: Dict[str, float]):

Pad a single-tile grid that has a north-fold boundary.

The *north* (upper) edge of the fold (Y) axis is filled from the mirrored
interior (`_fold_north_halo`); the south edge and every non-fold axis use the
ordinary `_pad_basic` machinery.

[docstring: xgcm.padding.pad (xgcm/padding.py, line 765)]
signature: def pad(data: Union[xr.DataArray, Dict[str, xr.DataArray]], grid: Grid, padding_width: Optional[Dict[str, Tuple[int, int]]], padding: Optional[Union[str, Mapping[str, str]]]=None, fill_value: Optional[Union[float, Mapping[str, float]]]=None, other_component: Optional[Dict[str, xr.DataArray]]=None, **kwargs):

Pads the boundary of given arrays along given Axes, according to information in Axes.padding.
Parameters
----------
data :
    Array to pad according to padding and padding_width.
    If a dictionary is passed the input is assumed to be a vector component
    (with the directionof that component identified by the dict key, matching one of the grid axes)
grid : xgcm.Grid
    Grid object specifiying the topology and default boundary conditions to use for padding.
padding_width :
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
fill_value :
    The value to use in boundary conditions with `padding='fill'`.
    Optionally a dict mapping axis name to separate values for each axis
    can be passed. Default is 0.
other_component :
    If passing a vector some padding operations require the orthogonal vector component for padding.
    This needs to be passed as a dictionary (with the direction of that component identified by the
    dict key, matching one of the grid axes)
