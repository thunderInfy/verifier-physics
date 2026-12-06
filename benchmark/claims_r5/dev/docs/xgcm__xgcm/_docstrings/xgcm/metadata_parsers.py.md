# Docstrings from xgcm/metadata_parsers.py (Python; signature line and docstring only, code bodies not shown)

[docstring: xgcm.metadata_parsers.parse_metadata (xgcm/metadata_parsers.py, line 4)]
signature: def parse_metadata(ds):

Attempt to extract metadata from the dataset to provide coordinates
and grid kwargs

Parameters
----------
ds : xarray.dataset

Returns
----------
(ds, grid_kwargs) : Tupule of xr.dataset and dict
    ds is the xarray dataset with any neccessary modifications
    grid_kwargs is a dictionary of kwargs for forming a Grid object
      extracted from metadata

[docstring: xgcm.metadata_parsers.parse_sgrid (xgcm/metadata_parsers.py, line 48)]
signature: def parse_sgrid(ds):

Attempt to extract sgrid metadata from the dataset

Parameters
----------
ds : xarray.dataset

Returns
----------
(ds, sgrid_grid_kwargs) : Tupule of xr.dataset and dict
    ds is the xarray dataset with any neccessary modifications
    sgrid_grid_kwargs is a dictionary of kwargs for forming a Grid object
      extracted from metadata

[docstring: xgcm.metadata_parsers.parse_comodo (xgcm/metadata_parsers.py, line 74)]
signature: def parse_comodo(ds):

Attempt to extract comodo metadata from the dataset

Parameters
----------
ds : xarray.dataset

Returns
----------
(ds, comodo_grid_kwargs) : Tupule of xr.dataset and dict
    ds is the xarray dataset with any neccessary modifications
    comodo_grid_kwargs is a dictionary of kwargs for forming a Grid object
      extracted from metadata

[docstring: xgcm.metadata_parsers.cf_parser (xgcm/metadata_parsers.py, line 100)]
signature: def cf_parser(ds):

Attempt to extract cf metadata from the dataset

Parameters
----------
ds : xarray.dataset

Returns
----------
(ds, cf_grid_kwargs) : Tupule of xr.dataset and dict
    ds is the xarray dataset with any neccessary modifications
    cf_grid_kwargs is a dictionary of kwargs for forming a Grid object
      extracted from metadata
