# Docstrings from anuga/file/sts.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.file.sts.Write_sts (anuga/file/sts.py, line 15)]
signature: class Write_sts:

A class to write STS files.
    

[docstring: anuga.file.sts.Write_sts.store_header (anuga/file/sts.py, line 25)]
signature: def store_header(self, outfile, times, number_of_points, description='Converted from URS mux2 format', sts_precision=netcdf_float, verbose=False):

Write a header to the underlying data file.

outfile          handle to open file to write
times            list of the time slice times *or* a start time
number_of_points the number of URS gauge sites
description      description string to write into the STS file
sts_precision    format of data to write (netcdf constant ONLY)
verbose          True if this function is to be verbose

If 'times' is a list, the info will be made relative.

[docstring: anuga.file.sts.Write_sts.store_points (anuga/file/sts.py, line 95)]
signature: def store_points(self, outfile, points_utm, elevation, zone=None, new_origin=None, points_georeference=None, verbose=False):

points_utm - currently a list or array of the points in UTM.
points_georeference - the georeference of the points_utm

How about passing new_origin and current_origin.
If you get both, do a convertion from the old to the new.

If you only get new_origin, the points are absolute,
convert to relative

if you only get the current_origin the points are relative, store
as relative.

if you get no georefs create a new georef based on the minimums of
points_utm.  (Another option would be to default to absolute)

Yes, and this is done in another part of the code.
Probably geospatial.

If you don't supply either geo_refs, then supply a zone. If not
the default zone will be used.

precondition:
     header has been called.

[docstring: anuga.file.sts.Write_sts.store_quantities (anuga/file/sts.py, line 178)]
signature: def store_quantities(self, outfile, sts_precision=float, slice_index=None, time=None, verbose=False, **quant):

Write the quantity info.

**quant is extra keyword arguments passed in. These must be
  the sts quantities, currently; stage.

if the time array is already been built, use the slice_index
to specify the index.

Otherwise, use time to increase the time dimension

Maybe make this general, but the viewer assumes these quantities,
so maybe we don't want it general - unless the viewer is general

precondition:
    triangulation and header have been called.

[docstring: anuga.file.sts.Write_sts.write_dynamic_quantities (anuga/file/sts.py, line 227)]
signature: def write_dynamic_quantities(self, outfile, quantities, times, precis=netcdf_float, verbose=False):

Write out given quantities to file.

[docstring: anuga.file.sts.create_sts_boundary (anuga/file/sts.py, line 257)]
signature: def create_sts_boundary(sts_filename):

Create a list of points defining a boundary from an STS file.

Create boundary segments from .sts file. Points can be stored in
arbitrary order within the .sts file. The order in which the .sts points
make up the boundary are given in order.txt file

FIXME:
Point coordinates are stored in relative eastings and northings.
But boundary is produced in absolute coordinates
