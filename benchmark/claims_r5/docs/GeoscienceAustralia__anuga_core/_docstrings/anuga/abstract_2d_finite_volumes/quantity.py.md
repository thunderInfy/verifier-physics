# Docstrings from anuga/abstract_2d_finite_volumes/quantity.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity (anuga/abstract_2d_finite_volumes/quantity.py, line 31)]
signature: class Quantity:

Class Quantity - Implements values at each triangular element
    

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.__init__ (anuga/abstract_2d_finite_volumes/quantity.py, line 38)]
signature: def __init__(self, domain: Generic_Domain, vertex_values: ArrayLike | None=None, name: str | None=None, register: bool=False, qty_type: str | None=None) -> None:

Create Quantity object

:param domain: Associated domain structure. Required.
:param vertex_values: N x 3 array of values at each vertex for each element. Default None
:param str name: Provides a way to refer to a created quantity
:param register: Register a quantity
:param str qty_type: Memory allocation strategy. One of:

    * ``'evolved'`` *(default)* — centroid, edge, explicit/semi-implicit
      update, centroid backup. x/y-gradient and phi are **lazy** (allocated
      on first access). Use for time-stepped conserved quantities
      (stage, xmomentum, ymomentum). **56 bytes per triangle eager**;
      gradients/phi only allocated if accessed (e.g. by erosion operators).
    * ``'edge_diagnostic'`` — centroid and edge values only.
      Use for static or derived diagnostic fields (elevation, height, velocity).
      **32 bytes per triangle.** Gradients lazy.
    * ``'centroid_only'`` — centroid values only.
      Use for scalar parameters that are never edge-interpolated
      (e.g. friction). **8 bytes per triangle.**
    * ``'coordinate'`` — centroid, edge, and eager vertex values.
      Use for mesh coordinate quantities (x, y).
      **56 bytes per triangle.**

    If ``None`` (default), the type is looked up in
    ``domain._quantity_type_map[name]``, falling back to
    ``'evolved'`` for unknown names.

Usage:

>>> Quantity(domain, name="newQ", register=True)
>>> Quantity(domain, name="tracer", register=True, qty_type='centroid_only')

If vertex_values are None Create array of zeros compatible with domain.
Otherwise check that it is compatible with dimensions of domain.
Otherwise raise an exception

For Quantities that need to be saved during checkpointing, set register=True. Registered
Quantities can be found in the dictionary domain.quantities (note, other Quantities can
exist).

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.__neg__ (anuga/abstract_2d_finite_volumes/quantity.py, line 272)]
signature: def __neg__(self) -> Quantity:

Negate all values in this quantity giving meaning to the
expression -Q where Q is an instance of class Quantity

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.__add__ (anuga/abstract_2d_finite_volumes/quantity.py, line 281)]
signature: def __add__(self, other: Quantity | ArrayLike | float) -> Quantity:

Add to self anything that could populate a quantity

E.g other can be a constant, an array, a function, another quantity
(except for a filename or points, attributes (for now))
- see set_values for details

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.__radd__ (anuga/abstract_2d_finite_volumes/quantity.py, line 296)]
signature: def __radd__(self, other: Quantity | ArrayLike | float) -> Quantity:

Handle cases like 7+Q, where Q is an instance of class Quantity
        

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.__mul__ (anuga/abstract_2d_finite_volumes/quantity.py, line 305)]
signature: def __mul__(self, other: Quantity | ArrayLike | float) -> Quantity:

Multiply self with anything that could populate a quantity

E.g other can be a constant, an array, a function, another quantity
(except for a filename or points, attributes (for now))
- see set_values for details

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.__rmul__ (anuga/abstract_2d_finite_volumes/quantity.py, line 331)]
signature: def __rmul__(self, other: Quantity | ArrayLike | float) -> Quantity:

Handle cases like 3*Q, where Q is an instance of class Quantity
        

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.__truediv__ (anuga/abstract_2d_finite_volumes/quantity.py, line 337)]
signature: def __truediv__(self, other: Quantity | ArrayLike | float) -> Quantity:

Divide self with anything that could populate a quantity

E.g other can be a constant, an array, a function, another quantity
(except for a filename or points, attributes (for now))
- see set_values for details

Zero division is dealt with by adding an epsilon to the divisore
FIXME (Ole): Replace this with native INF once we migrate to NumPy

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.__rdiv__ (anuga/abstract_2d_finite_volumes/quantity.py, line 366)]
signature: def __rdiv__(self, other: Quantity | ArrayLike | float) -> Quantity:

Handle cases like 3/Q, where Q is an instance of class Quantity
        

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.__pow__ (anuga/abstract_2d_finite_volumes/quantity.py, line 372)]
signature: def __pow__(self, other: float) -> Quantity:

Raise quantity to (numerical) power

As with __mul__ vertex values are processed entry by entry
while centroid and edge values are re-interpolated.

Example using __pow__:
  Q = (Q1**2 + Q2**2)**0.5

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.maximum (anuga/abstract_2d_finite_volumes/quantity.py, line 404)]
signature: def maximum(self, other):

Max of self with anything that could populate a quantity

E.g other can be a constant, an array, a function, another quantity
(except for a filename or points, attributes (for now))
- see set_values for details

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.minimum (anuga/abstract_2d_finite_volumes/quantity.py, line 432)]
signature: def minimum(self, other):

Max of self with anything that could populate a quantity

E.g other can be a constant, an array, a function, another quantity
(except for a filename or points, attributes (for now))
- see set_values for details

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.save_to_array (anuga/abstract_2d_finite_volumes/quantity.py, line 571)]
signature: def save_to_array(self, cellsize=None, NODATA_value=-9999.0, smooth=None, easting_min=None, easting_max=None, northing_min=None, northing_max=None, origin=None, verbose=False):

Interpolate quantity to an array
        

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_beta (anuga/abstract_2d_finite_volumes/quantity.py, line 714)]
signature: def set_beta(self, beta: float) -> None:

Set default beta value for limiting 

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_beta (anuga/abstract_2d_finite_volumes/quantity.py, line 727)]
signature: def get_beta(self) -> float:

Get default beta value for limiting

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_boundary_values (anuga/abstract_2d_finite_volumes/quantity.py, line 737)]
signature: def set_boundary_values(self, numeric: ArrayLike | Callable | float=0.0) -> None:

Set boundary values 

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_boundary_values_from_edges (anuga/abstract_2d_finite_volumes/quantity.py, line 753)]
signature: def set_boundary_values_from_edges(self) -> None:

Set boundary values by simply extrapolating
from the cells

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity._set_boundary_values_from_function (anuga/abstract_2d_finite_volumes/quantity.py, line 772)]
signature: def _set_boundary_values_from_function(self, function):

Set boundary values from function of x,y 

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity._set_boundary_values_from_constant (anuga/abstract_2d_finite_volumes/quantity.py, line 784)]
signature: def _set_boundary_values_from_constant(self, scalar):

Set boundary values from scalar 

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity._set_boundary_values_from_array (anuga/abstract_2d_finite_volumes/quantity.py, line 794)]
signature: def _set_boundary_values_from_array(self, array):

Set boundary values from array 

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.interpolate_old (anuga/abstract_2d_finite_volumes/quantity.py, line 806)]
signature: def interpolate_old(self):

Compute interpolated values at edges and centroid
Pre-condition: vertex_values have been set

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.interpolate (anuga/abstract_2d_finite_volumes/quantity.py, line 836)]
signature: def interpolate(self):

Compute interpolated values at edges and centroid
Pre-condition: vertex_values have been set

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_values (anuga/abstract_2d_finite_volumes/quantity.py, line 868)]
signature: def set_values(self, numeric: ArrayLike | Callable | Quantity | float | str | None=None, quantity: Quantity | None=None, function: Callable | None=None, geospatial_data: GeospatialData | None=None, filename: str | None=None, raster: tuple | None=None, attribute_name: str | None=None, alpha: float | str | None=None, location: str='vertices', polygon: ArrayLike | None=None, indices: list[int] | num.ndarray | None=None, region=None, smooth: bool=False, verbose: bool=False, use_cache: bool=False) -> None:

Set values for quantity based on different sources.

numeric:
  Compatible list, numeric array (see below) or constant.
  If callable it will treated as a function (see below)
  If instance of another Quantity it will be treated as such.
  If geo_spatial object it will be treated as such

quantity:
  Another quantity (compatible quantity, e.g. obtained as a
  linear combination of quantities)

function:
  Any callable object that takes two 1d arrays x and y
  each of length N and returns an array also of length N.
  The function will be evaluated at points determined by
  location and indices in the underlying mesh.

geospatial_data:
  Arbitrary geo spatial dataset in the form of the class
  Geospatial_data. Mesh points are populated using
  fit_interpolate.fit fitting


filename:
  Name of a points file (extension .pts, .csv, .txt or .xya) or dem file (ext .dem, .asc, .grd or .tif)
  containing data points and attributes for use with fit_interpolate.fit.

raster:
  A class or a tuple (x,y,Z)

attribute_name:
  If specified, any array matching that name
  will be used. from file or geospatial_data.
  Otherwise a default will be used.

alpha:
  Smoothing parameter to be used with fit_interpolate.fit.
  See module fit_interpolate.fit for further details about alpha.
  Alpha will only be used with points, values or filename.
  Otherwise it will be ignored.


region:
  An anuga.Region (built from a polygon, a circle or explicit
  triangle indices). Like polygon, restricts the assignment to that
  region's triangles and (currently) requires a constant numeric.
  Exactly one of polygon, region and indices may be given.
location: Where values are to be stored.
          Permissible options are: vertices, edges, centroids
          Default is 'vertices'

          In case of location == 'centroids' the dimension values must
          be a list of a numerical array of length N,
          N being the number of elements.
          Otherwise it must be of dimension Nx3


          The values will be stored in elements following their
          internal ordering.

          If location is 'unique vertices' indices refers the set
          of node ids that the operation applies to.
          If location is not 'unique vertices' indices refers the
          set of triangle ids that the operation applies to.


          If selected location is vertices, values for
          centroid and edges will be assigned interpolated
          values.  In any other case, only values for the
          specified locations will be assigned and the others
          will be left undefined.


polygon: Restrict update of quantity to locations that fall
         inside polygon. Polygon works by selecting indices
         and calling set_values recursively.
         Polygon mode has only been implemented for
         constant values so far.

indices: Restrict update of quantity to locations that are
         identified by indices (e.g. node ids if location
         is 'unique vertices' or triangle ids otherwise).

verbose: True means that output to stdout is generated

use_cache: True means that caching of intermediate results is
           attempted for fit_interpolate.fit.




Exactly one of the arguments ``numeric``, ``quantity``, ``function`` or
``filename`` must be present.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_values_from_constant (anuga/abstract_2d_finite_volumes/quantity.py, line 1141)]
signature: def set_values_from_constant(self, X, location, indices, verbose):

Set quantity values from specified constant X

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_values_from_array (anuga/abstract_2d_finite_volumes/quantity.py, line 1183)]
signature: def set_values_from_array(self, values, location='vertices', indices=None, use_cache=False, verbose=False):

Set values for quantity

values: numeric array
location: Where values are to be stored.
Permissible options are: vertices, centroid, unique vertices
Default is 'vertices'

indices - if this action is carried out on a subset of
elements or unique vertices
The element/unique vertex indices are specified here.

In case of location == 'centroid' the dimension values must
be a list of a numerical array of length N, N being the number
of elements.

Otherwise it must be of dimension Nx3

The values will be stored in elements following their
internal ordering.

If selected location is vertices, values for centroid and edges
will be assigned interpolated values.
In any other case, only values for the specified locations
will be assigned and the others will be left undefined.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_values_from_quantity (anuga/abstract_2d_finite_volumes/quantity.py, line 1278)]
signature: def set_values_from_quantity(self, q, location, indices, verbose):

Set quantity values from specified quantity instance q

Location is ignored - vertices will always be used here.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_values_from_function (anuga/abstract_2d_finite_volumes/quantity.py, line 1295)]
signature: def set_values_from_function(self, f, location='vertices', indices=None, use_cache=False, verbose=False):

Set values for quantity using specified function.

Input::

    f: x, y -> z Function where x, y and z are arrays
    location: Where values are to be stored.
              Permissible options are: vertices, centroid,
              unique vertices
              Default is "vertices"
    indices:

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_values_from_geospatial_data (anuga/abstract_2d_finite_volumes/quantity.py, line 1370)]
signature: def set_values_from_geospatial_data(self, geospatial_data, alpha, location, indices, verbose=False, use_cache=False):

Set values based on geo referenced geospatial data object.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_values_from_points (anuga/abstract_2d_finite_volumes/quantity.py, line 1418)]
signature: def set_values_from_points(self, points, values, alpha, location, indices, data_georef=None, verbose=False, use_cache=False):

Set quantity values from arbitray data points using fit_interpolate.fit

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_values_from_file (anuga/abstract_2d_finite_volumes/quantity.py, line 1431)]
signature: def set_values_from_file(self, filename, attribute_name, alpha, location, indices, verbose=False, use_cache=False, max_read_lines=None):

Set quantity based on arbitrary points in a points file using
attribute_name selects name of attribute present in file.
If attribute_name is not specified, use first available attribute
as defined in geospatial_data.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_values_from_utm_grid_file (anuga/abstract_2d_finite_volumes/quantity.py, line 1499)]
signature: def set_values_from_utm_grid_file(self, filename, location='vertices', indices=None, verbose=False):

Read Digital Elevation model from the following ASCII format (.asc, .grd or .dem)

Example:
ncols         3121
nrows         1800
xllcorner     722000
yllcorner     5893000
cellsize      25
NODATA_value  -9999
138.3698 137.4194 136.5062 135.5558 ..........


An accompanying file with same basename but extension .prj must exist
and is used to fix the UTM zone, datum, false northings and eastings.

The prj format is assumed to be as

Projection    UTM
Zone          56
Datum         WGS84
Zunits        NO
Units         METERS
Spheroid      WGS84
Xshift        0.0000000000
Yshift        10000000.0000000000
Parameters

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_values_from_lat_long_grid_file (anuga/abstract_2d_finite_volumes/quantity.py, line 1761)]
signature: def set_values_from_lat_long_grid_file(self, filename, location='centroids', indices=None, verbose=False):

Read Digital model from the following ASCII format (.asc or .grd)

Example:
ncols         41
nrows         41
xllcorner     140
yllcorner     -30
cellsize      0.025
NODATA_value  -9999
28.6 28.6 28.6 28.6 28.7 28.7 28.7 28.7 28.7 28.7 ....

This file would represent raster data from lower left corner
at 140 long and -30 lat over to upper right corner 141 long -29 lat.

Here cellsize = 0.025 represents 1/40 of a degree

:param str filename: name of input file in asc format
:param str location: vertices or centroids, interpolation onto these locations
:param indices: None or a list of indices where interploation occurs
:param bool northern: Flag to specify northern or southern hemisphere
:param bool verbose: level of printed feedback

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_extremum_index (anuga/abstract_2d_finite_volumes/quantity.py, line 1958)]
signature: def get_extremum_index(self, mode: str | None=None, indices: list[int] | num.ndarray | None=None) -> int:

Return index for maximum or minimum value of quantity (on centroids)

Optional arguments:
    mode is either 'max'(default) or 'min'.
    indices is the set of element ids that the operation applies to.

Usage:
    i = Q.get_extreme_index()

Notes:
    We do not seek the extremum at vertices as each vertex can
    have multiple values - one for each triangle sharing it.

    If there are multiple cells with same maximum value, the
    first cell encountered in the triangle array is returned.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_maximum_index (anuga/abstract_2d_finite_volumes/quantity.py, line 1992)]
signature: def get_maximum_index(self, indices: list[int] | num.ndarray | None=None) -> int:

See get extreme index for details

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_maximum_value (anuga/abstract_2d_finite_volumes/quantity.py, line 1997)]
signature: def get_maximum_value(self, indices: list[int] | num.ndarray | None=None) -> float:

Return maximum value of quantity (on centroids)

Optional argument:
    indices is the set of element ids that the operation applies to.

Usage:
    v = get_maximum_value()

Note, we do not seek the maximum at vertices as each vertex can
have multiple values - one for each triangle sharing it

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_maximum_location (anuga/abstract_2d_finite_volumes/quantity.py, line 2015)]
signature: def get_maximum_location(self, indices: list[int] | num.ndarray | None=None) -> tuple[float, float]:

Return location of maximum value of quantity (on centroids)

Optional argument:
    indices is the set of element ids that the operation applies to.

Usage:
    x, y = get_maximum_location()

Notes:
    We do not seek the maximum at vertices as each vertex can
    have multiple values - one for each triangle sharing it.

    If there are multiple cells with same maximum value, the
    first cell encountered in the triangle array is returned.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_minimum_index (anuga/abstract_2d_finite_volumes/quantity.py, line 2037)]
signature: def get_minimum_index(self, indices: list[int] | num.ndarray | None=None) -> int:

See get extreme index for details

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_minimum_value (anuga/abstract_2d_finite_volumes/quantity.py, line 2042)]
signature: def get_minimum_value(self, indices: list[int] | num.ndarray | None=None) -> float:

Return minimum value of quantity (on centroids)

Optional argument:
    indices is the set of element ids that the operation applies to.

Usage:
    v = get_minimum_value()

See get_maximum_value for more details.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_minimum_location (anuga/abstract_2d_finite_volumes/quantity.py, line 2060)]
signature: def get_minimum_location(self, indices: list[int] | num.ndarray | None=None) -> tuple[float, float]:

Return location of minimum value of quantity (on centroids)

Optional argument:
    indices is the set of element ids that the operation applies to.

Usage:
    x, y = get_minimum_location()

Notes:
    We do not seek the maximum at vertices as each vertex can
    have multiple values - one for each triangle sharing it.

    If there are multiple cells with same maximum value, the
    first cell encountered in the triangle array is returned.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_interpolated_values (anuga/abstract_2d_finite_volumes/quantity.py, line 2082)]
signature: def get_interpolated_values(self, interpolation_points: ArrayLike | GeospatialData, use_cache: bool=False, verbose: bool=False) -> num.ndarray:

Get values at interpolation points

The argument interpolation points must be given as either a
list of absolute UTM coordinates or a geospatial data object.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_values (anuga/abstract_2d_finite_volumes/quantity.py, line 2126)]
signature: def get_values(self, interpolation_points: ArrayLike | GeospatialData | None=None, location: str='vertices', indices: list[int] | num.ndarray | None=None, use_cache: bool=False, verbose: bool=False) -> num.ndarray:

Get values for quantity

Extract values for quantity as a numeric array.

Inputs:
   interpolation_points: List of x, y coordinates where value is
                         sought (using interpolation). If points
                         are given, values of location and indices
                         are ignored. Assume either absolute UTM
                         coordinates or geospatial data object.

   location: Where values are to be stored.
             Permissible options are: vertices, edges, centroids
             and unique vertices. Default is 'vertices'


The returned values will have the leading dimension equal to
length of the indices list or N (all values) if indices is None.

In case of location == 'centroids' the dimension of returned
values will be a list or a numerical array of length N, N being
the number of elements.

In case of location == 'vertices' or 'edges' the dimension of
returned values will be of dimension Nx3

In case of location == 'unique vertices' the average value at
each vertex will be returned and the dimension of returned values
will be a 1d array of length "number of vertices"

Indices is the set of element ids that the operation applies to.
If indices is None (or omitted) all elements are returned as
a copy of the relevant array. If performance is critical,
use arrays domain.centroid_values, domain.vertex_values and
domain.edge_values directly.

The values will be stored in elements following their
internal ordering.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.set_vertex_values (anuga/abstract_2d_finite_volumes/quantity.py, line 2243)]
signature: def set_vertex_values(self, A: ArrayLike, indices: list[int] | num.ndarray | None=None, use_cache: bool=False, verbose: bool=False) -> None:

Set vertex values for all unique vertices based on input array A
which has one entry per unique vertex, i.e. one value for each row in
array self.domain.nodes.

indices is the list of vertex_id's that will be set.

This function is used by set_values_from_array

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity._set_vertex_values (anuga/abstract_2d_finite_volumes/quantity.py, line 2289)]
signature: def _set_vertex_values(self, vertex_list, A):

Go through list of unique vertices
This is the common case e.g. when values
are obtained from a pts file through fitting

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.smooth_vertex_values (anuga/abstract_2d_finite_volumes/quantity.py, line 2304)]
signature: def smooth_vertex_values(self, use_cache: bool=False, verbose: bool=False) -> None:

Smooths vertex values.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_vertex_values (anuga/abstract_2d_finite_volumes/quantity.py, line 2316)]
signature: def get_vertex_values(self, xy: bool=True, smooth: bool | None=None, centroid_averaging: bool | None=None, precision: type | None=None) -> tuple[num.ndarray, num.ndarray] | tuple[num.ndarray, num.ndarray, num.ndarray, num.ndarray]:

Return vertex values like an OBJ format i.e. one value per node.

The vertex values are returned as one sequence in the 1D float array A.
If requested the coordinates will be returned in 1D arrays X and Y.

The connectivity is represented as an integer array, V, of dimension
Mx3, where M is the number of triangles. Each row has three indices
defining the triangle and they correspond to elements in the arrays
X, Y and A.

If smooth is True, vertex values corresponding to one common coordinate
set will be smoothed by taking the average of vertex values for each
node.  In this case vertex coordinates will be de-duplicated
corresponding to the original nodes as obtained from the method
general_mesh.get_nodes()

If no smoothings is required, vertex coordinates and values will be
aggregated as a concatenation of values at vertices 0, vertices 1 and
vertices 2.  This corresponds to the node coordinates obtained from the
method general_mesh.get_vertex_coordinates()

Calling convention::

    if xy is True:
        X, Y, A, V = get_vertex_values()
    else:
        A, V = get_vertex_values()

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.extrapolate_first_order (anuga/abstract_2d_finite_volumes/quantity.py, line 2399)]
signature: def extrapolate_first_order(self):

Extrapolate conserved quantities from centroid to vertices and edges
for each volume using first order scheme.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_integral (anuga/abstract_2d_finite_volumes/quantity.py, line 2419)]
signature: def get_integral(self, full_only: bool=True, region=None, indices: list[int] | num.ndarray | None=None) -> float:

Compute the integral of quantity across entire domain,
or over a region. Eg
my_region = anuga.Region(polygon = user_polygon)

Q.get_integral(region = my_region)

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity.get_gradients (anuga/abstract_2d_finite_volumes/quantity.py, line 2451)]
signature: def get_gradients(self) -> tuple[num.ndarray, num.ndarray]:

Provide gradients. Use compute_gradients first.

[docstring: anuga.abstract_2d_finite_volumes.quantity.Conserved_quantity (anuga/abstract_2d_finite_volumes/quantity.py, line 2555)]
signature: class Conserved_quantity(Quantity):

Class conserved quantity being removed, use Quantity.
