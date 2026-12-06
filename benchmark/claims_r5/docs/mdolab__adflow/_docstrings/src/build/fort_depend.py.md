# Docstrings from src/build/fort_depend.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.build.fort_depend.write_depend (src/build/fort_depend.py, line 28)]
signature: def write_depend(outfile='makefile.dep', dep=[], overwrite=False, build=''):

Write the dependencies to outfile

[docstring: src.build.fort_depend.get_source (src/build/fort_depend.py, line 57)]
signature: def get_source(ext=['.f90', '.F90']):

Return all files ending with any of ext

[docstring: src.build.fort_depend.get_uses (src/build/fort_depend.py, line 84)]
signature: def get_uses(infile=None, macros={}):

Return which modules are used in infile after expanding macros

[docstring: src.build.fort_depend.get_contains (src/build/fort_depend.py, line 109)]
signature: def get_contains(infile=None):

Return all the modules that are in infile

[docstring: src.build.fort_depend.file_objs_to_mod_dict (src/build/fort_depend.py, line 127)]
signature: def file_objs_to_mod_dict(file_objs=[]):

Turn a list of file_objs in a dictionary, containing which modules depend on which files
