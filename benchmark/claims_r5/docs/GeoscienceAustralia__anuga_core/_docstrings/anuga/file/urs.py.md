# Docstrings from anuga/file/urs.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.file.urs.Read_urs (anuga/file/urs.py, line 15)]
signature: class Read_urs:

Read the info in URS mux files.

for the quantities here's a correlation between the file names and
what they mean;
z-mux is height above sea level, m
e-mux is velocity is Eastern direction, m/s
n-mux is velocity is Northern direction, m/s

[docstring: anuga.file.urs.Read_urs.__iter__ (anuga/file/urs.py, line 76)]
signature: def __iter__(self):

iterate over quantity data which is with respect to time.

Note: You can only iterate once over an object

returns quantity infomation for each time slice

[docstring: anuga.file.urs.save_boundary_as_urs (anuga/file/urs.py, line 138)]
signature: def save_boundary_as_urs(file_name, boundary_polygon, zone, ll_lat, ll_long, grid_spacing, lat_amount, long_amount, isSouthernHemisphere=True, export_csv=False, use_cache=False, verbose=False):

Given the info to replicate the URS grid and a polygon output
a file that specifies the cloud of boundary points for URS.

This creates a .urs file.  This is in the format used by URS;
1st line is the number of points,
each line after represents a point,in lats and longs.

Note: The polygon cannot cross zones or hemispheres.

A work-a-round for different zones or hemispheres is to run this twice,
once for each zone, and then combine the output.

file_name - name of the urs file produced for David.
boundary_polygon - a list of points that describes a polygon.
                  The last point is assumed ot join the first point.
                  This is in UTM (lat long would be better though)

 This is info about the URS model that needs to be inputted.

ll_lat - lower left latitude, in decimal degrees
ll-long - lower left longitude, in decimal degrees
grid_spacing - in deciamal degrees
lat_amount - number of latitudes
long_amount- number of longs

Don't add the file extension.  It will be added.

[docstring: anuga.file.urs._calculate_boundary_points (anuga/file/urs.py, line 220)]
signature: def _calculate_boundary_points(boundary_polygon, zone, ll_lat, ll_long, grid_spacing, lat_amount, long_amount, isSouthHemisphere):

boundary_polygon - a list of points that describes a polygon.
                  The last point is assumed ot join the first point.
                  This is in UTM (lat long would b better though)

ll_lat - lower left latitude, in decimal degrees
ll-long - lower left longitude, in decimal degrees
grid_spacing - in decimal degrees

[docstring: anuga.file.urs.points_needed (anuga/file/urs.py, line 270)]
signature: def points_needed(seg, ll_lat, ll_long, grid_spacing, lat_amount, long_amount, zone, isSouthHemisphere):

seg is two points, in UTM
return a list of the points, in lats and longs that are needed to
interpolate any point on the segment.

[docstring: anuga.file.urs.keep_point (anuga/file/urs.py, line 332)]
signature: def keep_point(lat, long, seg, max_distance):

seg is two points, UTM
