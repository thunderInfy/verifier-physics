# Docstrings from anuga/abstract_2d_finite_volumes/file_function.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.abstract_2d_finite_volumes.file_function (anuga/abstract_2d_finite_volumes/file_function.py, line 1)]
signature: module anuga.abstract_2d_finite_volumes.file_function

File function
Takes a file as input, and returns it as a mathematical function.
For example, you can load an arbitrary 2D heightfield mesh, and treat it as a
function like so:

F = file_function('my_mesh.sww', ...)
evaluated_point = F(x, y)

Values will be interpolated across the surface of the mesh. Holes in the mesh
have an undefined value.

[docstring: anuga.abstract_2d_finite_volumes.file_function.file_function (anuga/abstract_2d_finite_volumes/file_function.py, line 24)]
signature: def file_function(filename, domain=None, quantities=None, interpolation_points=None, use_relative_time=True, time_thinning=1, time_limit=None, verbose=False, use_cache=False, boundary_polygon=None, output_centroids=False):

Read time history of spatial and/or temporal data from NetCDF file and return
a callable object.

Input variables:

filename - Name of sww, tms or sts file

   If the file has extension 'sww' then it is assumed to be spatio-temporal
   or temporal and the callable object will have the form f(t,x,y) or f(t)
   depending on whether the file contains spatial data

   If the file has extension 'tms' then it is assumed to be temporal only
   and the callable object will have the form f(t)

   Either form will return interpolated values based on the input file
   using the underlying interpolation_function.

domain - Associated domain object
   If domain is specified, model time (domain.starttime)
   will be checked and possibly modified.

   All times are assumed to be in UTC

   All spatial information is assumed to be in absolute UTM coordinates.

quantities - the name of the quantity to be interpolated or a
             list of quantity names. The resulting function will return
             a tuple of values - one for each quantity
             If quantities are None, the default quantities are
             ['stage', 'xmomentum', 'ymomentum']


interpolation_points - list of absolute UTM coordinates for points (N x 2)
or geospatial object or points file name at which values are sought

use_relative_time -

time_thinning -

verbose -

use_cache: True means that caching of intermediate result of
           Interpolation_function is attempted

boundary_polygon -


See Interpolation function in anuga.fit_interpolate.interpolation for
further documentation

[docstring: anuga.abstract_2d_finite_volumes.file_function._file_function (anuga/abstract_2d_finite_volumes/file_function.py, line 153)]
signature: def _file_function(filename, quantities=None, interpolation_points=None, domain_starttime=None, use_relative_time=True, time_thinning=1, time_limit=None, verbose=False, boundary_polygon=None, output_centroids=False):

Internal function

See file_function for documentatiton

[docstring: anuga.abstract_2d_finite_volumes.file_function.get_netcdf_file_function (anuga/abstract_2d_finite_volumes/file_function.py, line 192)]
signature: def get_netcdf_file_function(filename, quantity_names=None, interpolation_points=None, domain_starttime=None, use_relative_time=False, time_thinning=1, time_limit=None, verbose=False, boundary_polygon=None, output_centroids=False):

Read time history of spatial data from NetCDF sww file and
return a callable object f(t,x,y)
which will return interpolated values based on the input file.

Model time (domain_starttime)
will be checked, possibly modified and returned

All times are assumed to be in UTC

See Interpolation function for further documentation
