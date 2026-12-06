# Docstrings from src/psyclone/parse/file_info.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.psyclone.parse.file_info (src/psyclone/parse/file_info.py, line 1)]
signature: module src.psyclone.parse.file_info

This module contains the FileInfo class.

[docstring: src.psyclone.parse.file_info.FileInfoFParserError (src/psyclone/parse/file_info.py, line 29)]
signature: class FileInfoFParserError(PSycloneError):

Triggered when generation of FParser tree failed

[docstring: src.psyclone.parse.file_info._CacheFileInfo (src/psyclone/parse/file_info.py, line 37)]
signature: class _CacheFileInfo:

Class which is used to store all information
which can be cached to a file and read back from a file.

[docstring: src.psyclone.parse.file_info.FileInfo (src/psyclone/parse/file_info.py, line 52)]
signature: class FileInfo:

This class stores mostly cached information about source code:
- it stores the original filename
- it will read the source of the file and cache it
- it will parse it with fparser and cache it
- it will construct the PSyIR (depends on TODO #2786 "and cache it")

:param filepath: Path to the file that this
    object holds information on. Can also be set to 'None' in case of
    providing fparser / PSyIR node in a different way.
:param use_caching: Use caching of intermediate representations
:param cache_path: Path to directory where to put cache files.
    If it is provided, the file name for caching will include
    the hash sum to avoid conflicting file names.
    This allows using, e.g., `~/.cache/psyclone` as a cache
    directory for all cached files.
    See _get_filepath_cache() for more information.
:param resolve_imports: whether to resolve imports. It can be a list
    of module names to provide finer control.

[docstring: src.psyclone.parse.file_info.FileInfo._get_cache_filepath (src/psyclone/parse/file_info.py, line 126)]
signature: def _get_cache_filepath(self):

Return the filepath of the cache.

This also supports having a shared caching directory,
e.g., in `$HOME/.cache/psyclone/`.

This sets up unique cache file names based on the
hashcode. Consequently, this can't be done in the
constructor since the hashcode of the source code
is required first.

[docstring: src.psyclone.parse.file_info.FileInfo.basename (src/psyclone/parse/file_info.py, line 168)]
signature: def basename(self):

:returns: the base name (i.e. without path or suffix) of the filename
          that this FileInfo object represents.
:rtype: str

[docstring: src.psyclone.parse.file_info.FileInfo.filename (src/psyclone/parse/file_info.py, line 182)]
signature: def filename(self):

:returns: the full filename that this FileInfo object represents.
:rtype: str

[docstring: src.psyclone.parse.file_info.FileInfo.get_source_code (src/psyclone/parse/file_info.py, line 189)]
signature: def get_source_code(self) -> str:

Returns the source code of the file. The first time, it
will be read from the file, but the data is then cached.

If any decoding errors are encountered then the associated character(s)
are simply skipped. This is because this class is intended for reading
Fortran source and the only way such characters can appear is if they
are in comments.

:returns: the contents of the file (utf-8 encoding).

[docstring: src.psyclone.parse.file_info.FileInfo._cache_load (src/psyclone/parse/file_info.py, line 229)]
signature: def _cache_load(self) -> _CacheFileInfo:

Load fparser parse tree from the cache file if possible.

This also checks for matching checksums after loading the data
from the cache.
The checksum is based solely on a hashsum of the source code itself,
see code below.

[docstring: src.psyclone.parse.file_info.FileInfo._cache_save (src/psyclone/parse/file_info.py, line 284)]
signature: def _cache_save(self) -> None:

Save the following elements to a cache file:
- hash sum of code
- fparser tree
- in future work, potentially also psyir nodes too
  (requires TODO #2786).

[docstring: src.psyclone.parse.file_info.FileInfo.get_fparser_tree (src/psyclone/parse/file_info.py, line 380)]
signature: def get_fparser_tree(self, save_to_cache_if_cache_active: bool=True) -> Fortran2003.Program:

Returns the fparser Fortran2003.Program representation of the
source code (including Fortran2008).

:param save_to_cache_if_cache_active: Cache is updated if fparser was
    not loaded from cache.

:returns: fparser representation.

:raises FileInfoFParserError: if fparser had issues

[docstring: src.psyclone.parse.file_info.FileInfo.get_psyir (src/psyclone/parse/file_info.py, line 448)]
signature: def get_psyir(self) -> FileContainer:

:returns: the psyclone FileContainer of the file.
