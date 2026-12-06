# Docstrings from xgcm/regridding.py (Python; signature line and docstring only, code bodies not shown)

[docstring: xgcm.regridding.regrid_vertical (xgcm/regridding.py, line 10)]
signature: def regrid_vertical(qdarr, trdarr, trlevs, dim):

Regrid a DataArray ``q``, co-located with tracer ``trarr``
to a new vertical grid with levels defined by ``trlevs`` along
the specified dimension.

[docstring: xgcm.regridding._regrid_vertical (xgcm/regridding.py, line 33)]
signature: def _regrid_vertical(q, tr, trlevs, axis=0, extra_mask=None):

Regrid a variable q into tracer coordinates defined by trlevs
along a specified axis.
