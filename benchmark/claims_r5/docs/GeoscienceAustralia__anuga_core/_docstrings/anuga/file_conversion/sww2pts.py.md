# Docstrings from anuga/file_conversion/sww2pts.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.file_conversion.sww2pts.sww2pts (anuga/file_conversion/sww2pts.py, line 7)]
signature: def sww2pts(name_in, name_out=None, data_points=None, quantity=None, timestep=None, reduction=None, NODATA_value=-9999, verbose=False, origin=None):

Read SWW file and convert to interpolated values at selected points

The parameter 'quantity' must be the name of an existing quantity or
an expression involving existing quantities. The default is 'elevation'.

if timestep (an index) is given, output quantity at that timestep.

if reduction is given use that to reduce quantity over all timesteps.

data_points (Nx2 array) give locations of points where quantity is to
be computed.
