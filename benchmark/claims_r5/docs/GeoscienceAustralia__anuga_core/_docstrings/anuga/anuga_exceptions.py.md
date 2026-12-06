# Docstrings from anuga/anuga_exceptions.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.anuga_exceptions (anuga/anuga_exceptions.py, line 1)]
signature: module anuga.anuga_exceptions

Exceptions used by ANUGA

[docstring: anuga.anuga_exceptions.TitleError (anuga/anuga_exceptions.py, line 11)]
signature: class TitleError(IOError):

Incorrect header in a file. 

[docstring: anuga.anuga_exceptions.ParsingError (anuga/anuga_exceptions.py, line 15)]
signature: class ParsingError(IOError):

Could not parse a file. 

[docstring: anuga.anuga_exceptions.ShapeError (anuga/anuga_exceptions.py, line 19)]
signature: class ShapeError(IOError):

Pathological shape in data. 

[docstring: anuga.anuga_exceptions.ANUGAError (anuga/anuga_exceptions.py, line 23)]
signature: class ANUGAError(Exception):

Generic ANUGA error. 

[docstring: anuga.anuga_exceptions.DataMissingValuesError (anuga/anuga_exceptions.py, line 29)]
signature: class DataMissingValuesError(Exception):

Missing values in file. 

[docstring: anuga.anuga_exceptions.DataFileNotOpenError (anuga/anuga_exceptions.py, line 33)]
signature: class DataFileNotOpenError(Exception):

File is not open. 

[docstring: anuga.anuga_exceptions.DataTimeError (anuga/anuga_exceptions.py, line 37)]
signature: class DataTimeError(Exception):

Pathological time data. 

[docstring: anuga.anuga_exceptions.DataDomainError (anuga/anuga_exceptions.py, line 41)]
signature: class DataDomainError(Exception):

Pathological domain. 

[docstring: anuga.anuga_exceptions.NewQuantity (anuga/anuga_exceptions.py, line 45)]
signature: class NewQuantity(Exception):

Quantity used but not defined. 

[docstring: anuga.anuga_exceptions.TitleValueError (anuga/anuga_exceptions.py, line 49)]
signature: class TitleValueError(Exception):

Title of data column in file has wrong value. 

[docstring: anuga.anuga_exceptions.BoundsError (anuga/anuga_exceptions.py, line 53)]
signature: class BoundsError(Exception):

Interpolation point is outside the domain. 
