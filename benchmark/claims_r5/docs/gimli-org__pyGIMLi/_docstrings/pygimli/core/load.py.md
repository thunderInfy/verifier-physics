# Docstrings from pygimli/core/load.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.core.load (pygimli/core/load.py, line 1)]
signature: module pygimli.core.load

Utility functions for downloading, caching, and importing.

[docstring: pygimli.core.load.optImport (pygimli/core/load.py, line 24)]
signature: def optImport(module, requiredFor='use the full functionality'):

Import and return module only if it exists.

If `module` cannot be imported, a warning is printed followed by the
`requiredFor` string. Otherwise, the imported `module` will be returned.
This function should be used to import optional dependencies in order to
avoid repeated try/except statements.

Parameters
----------
module : str
    Name of the module to be imported.
requiredFor : str, optional
    Info string for the purpose of the dependency.

Examples
--------
>>> import pygimli as pg
>>> pg = pg.optImport("pygimli")
>>> pg.__name__
'pygimli'
>>> pg.optImport("doesNotExist", requiredFor="do something special")
No module named 'doesNotExist'.
You need to install this optional dependency to do something special.

[docstring: pygimli.core.load.opt_import (pygimli/core/load.py, line 78)]
signature: def opt_import(*args, **kwargs):

Optionally import module (deprecated).

[docstring: pygimli.core.load.getCachePath (pygimli/core/load.py, line 84)]
signature: def getCachePath():

Return the user space path for cache files.

- Windows: 'C:\Documents and Settings\username\Appdata\pygimli\Cache'
- Linux: '~/.cache/pygimli' (if not overwritten by $XDG_CONFIG_HOME)
- Mac: '~/Library/Caches/pygimli'

See Also
--------
pygimli.getConfigPath

[docstring: pygimli.core.load.load (pygimli/core/load.py, line 106)]
signature: def load(fname, verbose=False, testAll=True, realName=None):

General import function to load data and meshes from file.

Parameters
----------
fname : string
    Filename or folder of files to load.
testAll : bool [True]
    Test all filter when file suffix is unknown or loading fails.
realName : str [None]
    Real file name.
    When fname is generic (i.e. without suffix) we can test the
    realName for type info.
verbose : bool
    Be verbose.

Examples
--------
>>> import os, tempfile
>>> import pygimli as pg
>>> fname = tempfile.mktemp(suffix=".bms")
>>> pg.createGrid(range(3), range(3)).save(fname)
1
>>> mesh = pg.load(fname)
>>> os.remove(fname)
>>> mesh.cellCount()
4

[docstring: pygimli.core.load.getMD5 (pygimli/core/load.py, line 227)]
signature: def getMD5(fileName):

Return md5 checksum for given fileName.

[docstring: pygimli.core.load.getUrlFile (pygimli/core/load.py, line 239)]
signature: def getUrlFile(url, fileName, timeout=10, verbose=False):

Write file from url. Path will be created.

[docstring: pygimli.core.load.getExampleFile (pygimli/core/load.py, line 280)]
signature: def getExampleFile(path, load=False, force=False, verbose=False, **kwargs):

Download and return a filename to the example repository.

Content will not be downloaded if already exists.
TODO:
    * checksum or hash test for the content.
    * provide release or github version for specific repo

Args
----
path: str
    Path to the remote repo
load: bool [False]
    Try to load the file and return the relating object.
force: bool [False]
    Don't use cached file and get it in every case.

Keyword Args
------------
githubRepo: str
    Third party github data repository.
branch: str ['master']
    branchname

Returns
-------
filename: str
    Local file name to the data content.
data: obj
    Content of the file if 'load' is set True.

[docstring: pygimli.core.load.getExampleData (pygimli/core/load.py, line 349)]
signature: def getExampleData(path, verbose=False):

Shortcut to load example data.
