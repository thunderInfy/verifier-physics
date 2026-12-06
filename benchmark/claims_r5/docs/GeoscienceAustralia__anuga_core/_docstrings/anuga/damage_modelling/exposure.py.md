# Docstrings from anuga/damage_modelling/exposure.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.damage_modelling.exposure.Exposure (anuga/damage_modelling/exposure.py, line 20)]
signature: class Exposure:

Class for National Exposure Database storage (NEXIS).
Returns a csv file handle

[docstring: anuga.damage_modelling.exposure.Exposure.__init__ (anuga/damage_modelling/exposure.py, line 25)]
signature: def __init__(self, file_name, latitude_title=LAT_TITLE, longitude_title=LONG_TITLE, is_x_y_locations=None, x_title=X_TITLE, y_title=Y_TITLE, refine_polygon=None, title_check_list=None):

This class is for handling the exposure csv file.
It reads the file in and converts the lats and longs to a geospatial
data object.
Use the methods to read and write columns.

The format of the csv files it reads is;
   The first row is a title row.
   comma's are the delimiters
   each column is a 'set' of data

Feel free to use/expand it to read other csv files.

It is not for adding and deleting rows

Can geospatial handle string attributes? It's not made for them.
Currently it can't load and save string att's.

So just use geospatial to hold the x, y and georef? Bad, since
different att's are in diferent structures.  Not so bad, the info
to write if the .csv file is saved is in attribute_dic

The location info is in the geospatial attribute.

[docstring: anuga.damage_modelling.exposure.Exposure.__cmp__ (anuga/damage_modelling/exposure.py, line 98)]
signature: def __cmp__(self, other):

Compare this and another object.

self   this object
other  the other object

Returns True if objects are the 'same'.

[docstring: anuga.damage_modelling.exposure.Exposure.__eq__ (anuga/damage_modelling/exposure.py, line 129)]
signature: def __eq__(self, other):

Compare this and another object.

self   this object
other  the other object

Returns True if objects are the 'same'.

[docstring: anuga.damage_modelling.exposure.Exposure.get_column (anuga/damage_modelling/exposure.py, line 177)]
signature: def get_column(self, column_name, use_refind_polygon=False):

Get a list of column values given a column name.

column_name         The name of the column to get values from
use_refind_polygon  if True, only return values in the refined polygon
                    (not yet implemented)

Note, the type of the values will be String!
do this to change a list of strings to a list of floats
time = [float(x) for x in time]

[docstring: anuga.damage_modelling.exposure.Exposure.get_value (anuga/damage_modelling/exposure.py, line 195)]
signature: def get_value(self, value_column_name, known_column_name, known_values, use_refind_polygon=False):

Do linear interpolation on the known_colum, using the known_value,
to return a value of the column_value_name.

[docstring: anuga.damage_modelling.exposure.Exposure.get_location (anuga/damage_modelling/exposure.py, line 204)]
signature: def get_location(self, use_refind_polygon=False):

Return a geospatial object which describes the
locations of the location file.

Note, if there is not location info, this returns None.

Not implemented:
if use_refind_polygon is True, only return values in the
refined polygon

[docstring: anuga.damage_modelling.exposure.Exposure.set_column (anuga/damage_modelling/exposure.py, line 218)]
signature: def set_column(self, column_name, column_values, overwrite=False):

Add a column to the 'end' (with the right most column being the end)
of the csv file.

Set overwrite to True if you want to overwrite a column.

Note, in column_name white space is removed and case is not checked.
Precondition
The column_name and column_values cannot have comma's in it.

[docstring: anuga.damage_modelling.exposure.Exposure.save (anuga/damage_modelling/exposure.py, line 248)]
signature: def save(self, file_name=None):

Save the exposure csv file.

file_name  if supplied write this to filename, not original
