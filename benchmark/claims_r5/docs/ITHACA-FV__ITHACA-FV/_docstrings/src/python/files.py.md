# Docstrings from src/python/files.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.python.files.sed (src/python/files.py, line 6)]
signature: def sed(what, pattern, replace, source, dest=None):

Reads a source file and writes the destination file.

In each line, replaces pattern with replace.

Args:
    what (str): pattern of the line to be replaced
    pattern (str): pattern to match (can be re.pattern)
    replace (str): replacement str
    source  (str): input filename
    dest (str):   destination filename, if not given, source will be over written.        

[docstring: src.python.files.sed_variable (src/python/files.py, line 46)]
signature: def sed_variable(what, source, new_value, dest=None):

Reads a source file and writes the destination file.

In each line, replaces pattern with replace.

Args:
    what (str): pattern of the line to be replaced
    source  (str): input filename
    new_value (str): replacement str
    dest (str):   destination filename, if not given, source will be over written.        

[docstring: src.python.files.read_variable (src/python/files.py, line 87)]
signature: def read_variable(what, source):

Reads a source file and returns the value of a variable.

Args:
    what (str): pattern of the line to be returned
    source  (str): input filename.       
