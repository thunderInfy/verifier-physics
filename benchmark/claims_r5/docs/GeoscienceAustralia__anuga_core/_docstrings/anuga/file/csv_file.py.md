# Docstrings from anuga/file/csv_file.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.file.csv_file (anuga/file/csv_file.py, line 1)]
signature: module anuga.file.csv_file

A set of functions which extend the capabilities of the Python csv
module.

CSV files have the extension .csv, which stands for Comma Separated Value
file. There is no standardised form for this format, so the user is provided
with a variety of options for parsing different styles of csv files.

These have been left as functions to aviod confusion with the standard
csv module.

[docstring: anuga.file.csv_file.load_csv_as_dict (anuga/file/csv_file.py, line 20)]
signature: def load_csv_as_dict(file_name, title_check_list=None, delimiter=',', d_type=str):

Load in the csv as a dictionary, title as key and column info as value.
Also, create a dictionary, title as key and column index as value,
to keep track of the column order.

file_name The path to the file to read.

title_check_list List of titles that *must* be columns in the file.

delimiter is the delimiter used to separate the fields

format is one of float, str, int

return 2 dictionaries: ({key:column}, {title:index}).

WARNING: Values are returned as strings.
         Do this to change a list of strings to a list of floats
             time = [float(x) for x in time]

[docstring: anuga.file.csv_file.load_csv_as_array (anuga/file/csv_file.py, line 80)]
signature: def load_csv_as_array(file_name, delimiter=','):

Convert CSV files of the form:

time, discharge, velocity
0.0,  1.2,       0.0
0.1,  3.2,       1.1
...

to a dictionary of numeric arrays.

file_name The path to the file to read.
delimiter is the delimiter used to separate the fields

See underlying function load_csv_as_dict for more details.

[docstring: anuga.file.csv_file.load_csv_as_matrix (anuga/file/csv_file.py, line 108)]
signature: def load_csv_as_matrix(file_name, delimiter=','):

Convert CSV files of the form:

time, discharge, velocity
0.0,  1.2,       0.0
0.1,  3.2,       1.1
...

to a numeric matrix.

file_name The path to the file to read.
delimiter is the delimiter used to separate the fields

See underlying function load_csv_as_dict for more details.

[docstring: anuga.file.csv_file.store_parameters (anuga/file/csv_file.py, line 142)]
signature: def store_parameters(verbose=False, **kwargs):

Store "kwargs" into a temp csv file, if "completed" is in kwargs,
csv file is kwargs[file_name] else it is kwargs[output_dir]+details_temp.csv

Must have a file_name keyword arg, this is what is writing to.
might be a better way to do this using CSV module Writer and writeDict.

writes file to "output_dir" unless "completed" is in kwargs, then
it writes to "file_name" kwargs

[docstring: anuga.file.csv_file.load_csv_as_building_polygons (anuga/file/csv_file.py, line 236)]
signature: def load_csv_as_building_polygons(file_name, floor_height=3):

Convert CSV files of the form:

easting,northing,id,floors
422664.22,870785.46,2,0
422672.48,870780.14,2,0
422668.17,870772.62,2,0
422660.35,870777.17,2,0
422664.22,870785.46,2,0
422661.30,871215.06,3,1
422667.50,871215.70,3,1
422668.30,871204.86,3,1
422662.21,871204.33,3,1
422661.30,871215.06,3,1

to a dictionary of polygons with id as key.
The associated number of floors are converted to m above MSL and
returned as a separate dictionary also keyed by id.

Optional parameter floor_height is the height of each building story.
Optional parameter clipping_olygons is a list of polygons selecting
buildings. Any building not in these polygons will be omitted.

See csv2polygons for more details

[docstring: anuga.file.csv_file.load_csv_as_polygons (anuga/file/csv_file.py, line 277)]
signature: def load_csv_as_polygons(file_name, value_name='value', clipping_polygons=None):

Convert CSV files of the form:

easting,northing,id,value
422664.22,870785.46,2,0
422672.48,870780.14,2,0
422668.17,870772.62,2,0
422660.35,870777.17,2,0
422664.22,870785.46,2,0
422661.30,871215.06,3,1
422667.50,871215.70,3,1
422668.30,871204.86,3,1
422662.21,871204.33,3,1
422661.30,871215.06,3,1

to a dictionary of polygons with id as key.
The associated values are returned as a separate dictionary also keyed by id.


easting: x coordinate relative to zone implied by the model
northing: y coordinate relative to zone implied by the model
id: tag for polygon comprising points with this tag
value: numeral associated with each polygon. These must be the same for all points in each polygon.

The last header, value, can take on other names such as roughness, floors, etc - or it can be omitted
in which case the returned values will be None

Eastings and Northings will be returned as floating point values while
id and values will be returned as strings.

Optional argument: clipping_polygons will select only those polygons that are
fully within one or more of the clipping_polygons. In other words any polygon from
the csv file which has at least one point not inside one of the clipping polygons
will be excluded

See underlying function load_csv_as_dict for more details.
