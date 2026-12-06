# Docstrings from anuga/caching/caching.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.caching.caching (anuga/caching/caching.py, line 1)]
signature: module anuga.caching.caching

Module caching.py - Supervised caching of function results.

Public functions:

cache(my_F,args) -- Cache values returned from callable object my_F given args.
cachestat() --      Reports statistics about cache hits and time saved.
test() --       Conducts a basic test of the caching functionality.

See doc strings of individual functions for detailed documentation.

[docstring: anuga.caching.caching.set_option (anuga/caching/caching.py, line 122)]
signature: def set_option(key, value):

Function to set values in the options directory.

USAGE:
  set_option(key, value)

ARGUMENTS:
  key --   Key in options dictionary. (Required)
  value -- New value for key. (Required)

DESCRIPTION:
  Function to set values in the options directory.
  Raises an exception if key is not in options.

[docstring: anuga.caching.caching.cache (anuga/caching/caching.py, line 145)]
signature: def cache(my_F, args=(), kwargs=None, dependencies=None, cachedir=None, verbose=None, compression=None, evaluate=False, test=False, clear=False, return_filename=False):

Supervised caching of function results. Also known as memoization.

USAGE:
  result = cache(my_F, args, kwargs, dependencies, cachedir, verbose,
                 compression, evaluate, test, return_filename)

ARGUMENTS:
  my_F --            Callable object (Required)
  args --            Arguments to my_F (Default: ())
  kwargs --          Keyword arguments to my_F (Default: {})
  dependencies --    Filenames that my_F depends on (Default: None)
  cachedir --        Directory for cache files (Default: options['cachedir'])
  verbose --         Flag verbose output to stdout
                     (Default: options['verbose'])
  compression --     Flag zlib compression (Default: options['compression'])
  evaluate --        Flag forced evaluation of my_F (Default: False)
  test --            Flag test for cached results (Default: False)
  clear --           Flag delete cached results (Default: False)
  return_filename -- Flag return of cache filename (Default: False)

DESCRIPTION:
  A Python function call of the form

    result = my_F(arg1,...,argn)

  can be replaced by

    from caching import cache
    result = cache(my_F,(arg1,...,argn))

The latter form returns the same output as the former but reuses cached
results if the function has been computed previously in the same context.
'result' and the arguments can be simple types, tuples, list, dictionaries or
objects, but not unhashable types such as functions or open file objects.
The function 'my_F' may be a member function of an object or a module.

This type of caching is particularly useful for computationally intensive
functions with few frequently used combinations of input arguments. Note that
if the inputs or output are very large caching might not save time because
disc access may dominate the execution time.

If the function definition changes after a result has been cached it will be
detected by examining the functions bytecode (co_code, co_consts,
func_defaults, co_argcount) and it will be recomputed.

LIMITATIONS:
  1 Caching uses function(*args, **kwargs) to evaluate and will work
    with anything that can be pickled, so any limitation in function(,)
    or pickle extends to caching.
  2 A function to be cached should not depend on global variables
    as wrong results may occur if globals are changed after a result has
    been cached.

-----------------------------------------------------------------------------
Additional functionality:

Keyword args
  Keyword arguments (kwargs) can be added as a dictionary of keyword: value
  pairs, following Python's 'extended call syntax'.

  A Python function call of the form

    result = my_F(arg1,...,argn, kwarg1=val1,...,kwargm=valm)

  is then cached as follows

    from caching import cache
    result = cache(my_F,(arg1,...,argn), {kwarg1:val1,...,kwargm:valm})

  The default value of kwargs is {}

Explicit dependencies:
  The call
    cache(my_F,(arg1,...,argn), dependencies = <list of filenames>)
  Checks the size, creation time and modification time of each listed file.
  If any file has changed the function is recomputed and the results stored
  again.

Specify caching directory:
  The call
    cache(my_F,(arg1,...,argn), cachedir = <cachedir>)
  designates <cachedir> where cached data are stored. Use ~ to indicate users
  home directory - not $HOME. The default is ~/.python_cache on a UNIX
  platform and c:/.python_cache on a Win platform.

Silent operation:
  The call
    cache(my_F,(arg1,...,argn), verbose=False)
  suppresses messages to standard output.

Compression:
  The call
    cache(my_F,(arg1,...,argn), compression=False)
  disables compression. (Default: compression=True). If the requested compressed
  or uncompressed file is not there, it'll try the other version.

Forced evaluation:
  The call
    cache(my_F,(arg1,...,argn), evaluate=True)
  forces the function to evaluate even though cached data may exist.

Testing for presence of cached result:
  The call
    cache(my_F,(arg1,...,argn), test=True)
  retrieves cached result if it exists, otherwise None. The function will not
  be evaluated. If both evaluate and test are switched on, evaluate takes
  precedence.
  ??NOTE: In case of hash collisions, this may return the wrong result as
  ??it only checks if *a* cached result is present.
  # I think this was due to the bytecode option being False for some reason. (23/1/2009).

Obtain cache filenames:
  The call
    cache(my_F,(arg1,...,argn), return_filename=True)
  returns the hashed base filename under which this function and its
  arguments would be cached

Clearing cached results:
  The call
    cache(my_F,'clear')
  clears all cached data for 'my_F' and
    cache('clear')
  clears all cached data.

  NOTE: The string 'clear' can be passed an *argument* to my_F using
    cache(my_F,('clear',)) or cache(my_F,tuple(['clear'])).

  New form of clear:
    cache(my_F,(arg1,...,argn), clear=True)
  clears cached data for particular combination my_F and args

[docstring: anuga.caching.caching.cachestat (anuga/caching/caching.py, line 426)]
signature: def cachestat(sortidx=4, period=-1, showuser=None, cachedir=None):

Generate statistics of caching efficiency.

USAGE:
  cachestat(sortidx, period, showuser, cachedir)

ARGUMENTS:
  sortidx --  Index of field by which lists are (default: 4)
              Legal values are
               0: 'Name'
               1: 'Hits'
               2: 'CPU'
               3: 'Time Saved'
               4: 'Gain(%)'
               5: 'Size'
  period --   If set to -1 all available caching history is used.
              If set 0 only the current month is used (default -1).
  showuser -- Flag for additional table showing user statistics
              (default: None).
  cachedir -- Directory for cache files (default: options['cachedir']).

DESCRIPTION:
  Logged caching statistics is converted into summaries of the form
  --------------------------------------------------------------------------
  Function Name   Hits   Exec(s)  Cache(s)  Saved(s)   Gain(%)      Size
  --------------------------------------------------------------------------

[docstring: anuga.caching.caching.test (anuga/caching/caching.py, line 462)]
signature: def test(cachedir=None, verbose=False, compression=None):

Test the functionality of caching.

USAGE:
  test(verbose)

ARGUMENTS:
  verbose --     Flag whether caching will output its statistics (default=False)
  cachedir --    Directory for cache files (Default: options['cachedir'])
  compression -- Flag zlib compression (Default: options['compression'])

[docstring: anuga.caching.caching.CacheLookup (anuga/caching/caching.py, line 819)]
signature: def CacheLookup(CD, FN, my_F, args, kwargs, deps, verbose, compression, dependencies):

Determine whether cached result exists and return info.

USAGE:
  (T, FN, Retrieved, reason, comptime, loadtime, compressed) = \
  CacheLookup(CD, FN, my_F, args, kwargs, deps, verbose, compression, \
              dependencies)

INPUT ARGUMENTS:
  CD --            Cache Directory
  FN --            Suggested cache file name
  my_F --          Callable object
  args --          Tuple of arguments
  kwargs --        Dictionary of keyword arguments
  deps --          Dependencies time stamps
  verbose --       Flag text output
  compression --   Flag zlib compression
  dependencies --  Given list of dependencies

OUTPUT ARGUMENTS:
  T --             Cached result if present otherwise None
  FN --            File name under which new results must be saved
  Retrieved --     True if a valid cached result was found
  reason --        0: OK (if Retrieved),
                   1: No cached result,
                   2: Dependencies have changed,
                   3: Arguments have changed
                   4: Bytecode has changed
                   5: Recomputation was forced
                   6: Unreadable file
  comptime --      Number of seconds it took to computed cachged result
  loadtime --      Number of seconds it took to load cached result
  compressed --    Flag (0,1) if cached results were compressed or not

DESCRIPTION:
  Determine if cached result exists as follows:
  Load in saved arguments and bytecode stored under hashed filename.
  If they are identical to current arguments and bytecode and if dependencies
  have not changed their time stamp, then return cached result.

  Otherwise return filename under which new results should be cached.
  Hash collisions are handled recursively by calling CacheLookup again with a
  modified filename.

[docstring: anuga.caching.caching.clear_cache (anuga/caching/caching.py, line 1006)]
signature: def clear_cache(CD, my_F=None, verbose=None):

Clear cache for my_F.

USAGE:
   clear(CD, my_F, verbose)

ARGUMENTS:
   CD --       Caching directory (required)
   my_F --     Function object (default: None)
   verbose --  Flag verbose output (default: None)

DESCRIPTION:

  If my_F is None, clear everything,
  otherwise clear only files pertaining to my_F.

[docstring: anuga.caching.caching.DeleteOldFiles (anuga/caching/caching.py, line 1071)]
signature: def DeleteOldFiles(CD, verbose=None):

Remove expired files

USAGE:
  DeleteOldFiles(CD,verbose=None)

[docstring: anuga.caching.caching.save_args_to_cache (anuga/caching/caching.py, line 1101)]
signature: def save_args_to_cache(CD, FN, args, kwargs, compression):

Save arguments to cache

USAGE:
  save_args_to_cache(CD,FN,args,kwargs,compression)

[docstring: anuga.caching.caching.save_results_to_cache (anuga/caching/caching.py, line 1133)]
signature: def save_results_to_cache(T, CD, FN, my_F, deps, comptime, funcname, dependencies, compression):

Save computed results T and admin info to cache

USAGE:
  save_results_to_cache(T, CD, FN, my_F, deps, comptime, funcname,
                        dependencies, compression)

[docstring: anuga.caching.caching.load_from_cache (anuga/caching/caching.py, line 1207)]
signature: def load_from_cache(CD, FN, compression):

Load previously cached data from file FN

USAGE:
  load_from_cache(CD,FN,compression)

[docstring: anuga.caching.caching.myopen (anuga/caching/caching.py, line 1227)]
signature: def myopen(FN, mode, compression=True):

Open file FN using given mode

USAGE:
  myopen(FN, mode, compression=True)

ARGUMENTS:
  FN --           File name to be opened
  mode --         Open mode (as in open)
  compression --  Flag zlib compression

DESCRIPTION:
   if compression
     Attempt first to open FN + '.z'
     If this fails try to open FN
   else do the opposite
   Return file handle plus info about whether it was compressed or not.

[docstring: anuga.caching.caching.myload (anuga/caching/caching.py, line 1299)]
signature: def myload(file, compressed):

Load data from file

USAGE:
  myload(file, compressed)

[docstring: anuga.caching.caching.mysave (anuga/caching/caching.py, line 1349)]
signature: def mysave(T, file, compression):

Save data T to file

USAGE:
  mysave(T, file, compression)

[docstring: anuga.caching.caching.myhash (anuga/caching/caching.py, line 1421)]
signature: def myhash(T, ids=None):

Compute hashed integer from a range of inputs.
If T is not hashable being e.g. a tuple T, myhash will recursively
hash the values individually

USAGE:
  myhash(T)

ARGUMENTS:
  T -- Anything

[docstring: anuga.caching.caching.compare (anuga/caching/caching.py, line 1506)]
signature: def compare(A, B, ids=None):

Safe comparison of general objects

USAGE:
  compare(A,B)

DESCRIPTION:
  Return 1 if A and B they are identical, 0 otherwise

[docstring: anuga.caching.caching.nospace (anuga/caching/caching.py, line 1592)]
signature: def nospace(s):

Replace spaces in string s with underscores

USAGE:
  nospace(s)

ARGUMENTS:
  s -- string

[docstring: anuga.caching.caching.get_funcname (anuga/caching/caching.py, line 1615)]
signature: def get_funcname(my_F):

Retrieve name of function object func (depending on its type)

USAGE:
  get_funcname(my_F)

[docstring: anuga.caching.caching.get_bytecode (anuga/caching/caching.py, line 1653)]
signature: def get_bytecode(my_F):

Get bytecode and associated values from function object.

It is assumed that my_F is callable and there either
a function
a class
a method
a callable object
or a builtin function

USAGE:
  get_bytecode(my_F)

[docstring: anuga.caching.caching.get_func_code_details (anuga/caching/caching.py, line 1689)]
signature: def get_func_code_details(my_F):

Extract co_code, co_consts, co_argcount, func_defaults
  

[docstring: anuga.caching.caching.get_depstats (anuga/caching/caching.py, line 1702)]
signature: def get_depstats(dependencies):

Build dictionary of dependency files and their size, mod. time and ctime.

USAGE:
  get_depstats(dependencies):

[docstring: anuga.caching.caching.filestat (anuga/caching/caching.py, line 1743)]
signature: def filestat(FN):

A safe wrapper using os.stat to get basic file statistics
   The built-in os.stat breaks down if file sizes are too large (> 2GB ?)

USAGE:
  filestat(FN)

DESCRIPTION:
   Must compile Python with
   CFLAGS="`getconf LFS_CFLAGS`" OPT="-g -O2 $CFLAGS"               configure
   as given in section 8.1.1 Large File Support in the Libray Reference

[docstring: anuga.caching.caching.get_lsline (anuga/caching/caching.py, line 1803)]
signature: def get_lsline(FN):

get size and time for filename

USAGE:
  get_lsline(file_name)

DESCRIPTION:
  Read in one line 'ls -la' item from file (generated by filestat) and
  convert time to seconds since epoch. Return file size and time.

[docstring: anuga.caching.caching.checkdir (anuga/caching/caching.py, line 1835)]
signature: def checkdir(CD, verbose=None, warn=False):

Check or create caching directory

USAGE:
  checkdir(CD,verbose):

ARGUMENTS:
  CD -- Directory
  verbose -- Flag verbose output (default: None)

DESCRIPTION:
  If CD does not exist it will be created if possible

[docstring: anuga.caching.caching.addstatsline (anuga/caching/caching.py, line 1884)]
signature: def addstatsline(CD, funcname, FN, Retrieved, reason, comptime, loadtime, compression):

Add stats entry

USAGE:
  addstatsline(CD,funcname,FN,Retrieved,reason,comptime,loadtime,compression)

DESCRIPTION:
  Make one entry in the stats file about one cache hit recording time saved
  and other statistics. The data are used by the function cachestat.

[docstring: anuga.caching.caching.__cachestat (anuga/caching/caching.py, line 1962)]
signature: def __cachestat(sortidx=4, period=-1, showuser=None, cachedir=None):

List caching statistics.

USAGE:
  __cachestat(sortidx=4,period=-1,showuser=None,cachedir=None):

    Generate statistics of caching efficiency.
    The parameter sortidx determines by what field lists are sorted.
    If the optional keyword period is set to -1,
    all available caching history is used.
    If it is 0 only the current month is used.
    Future versions will include more than one month....
    OMN 20/8/2000

[docstring: anuga.caching.caching.UpdateDict (anuga/caching/caching.py, line 2172)]
signature: def UpdateDict(Dict, key, info):

Update dictionary by adding new values to existing.

USAGE:
  UpdateDict(Dict,key,info)

[docstring: anuga.caching.caching.SortDict (anuga/caching/caching.py, line 2191)]
signature: def SortDict(Dict, sortidx=0):

Sort dictionary

USAGE:
  SortDict(Dict,sortidx):

DESCRIPTION:
  Sort dictionary of lists according field number 'sortidx'

[docstring: anuga.caching.caching.printline (anuga/caching/caching.py, line 2223)]
signature: def printline(Widths, char):

Print textline in fixed field.

USAGE:
  printline(Widths,char)

[docstring: anuga.caching.caching.msg1 (anuga/caching/caching.py, line 2242)]
signature: def msg1(funcname, args, kwargs, reason):

Message 1

USAGE:
  msg1(funcname, args, kwargs, reason):

[docstring: anuga.caching.caching.msg2 (anuga/caching/caching.py, line 2260)]
signature: def msg2(funcname, args, kwargs, comptime, reason):

Message 2

USAGE:
  msg2(funcname, args, kwargs, comptime, reason)

[docstring: anuga.caching.caching.msg3 (anuga/caching/caching.py, line 2285)]
signature: def msg3(savetime, CD, FN, deps, compression):

Message 3

USAGE:
  msg3(savetime, CD, FN, deps, compression)

[docstring: anuga.caching.caching.msg4 (anuga/caching/caching.py, line 2299)]
signature: def msg4(funcname, args, kwargs, deps, comptime, loadtime, CD, FN, compression):

Message 4

USAGE:
  msg4(funcname, args, kwargs, deps, comptime, loadtime, CD, FN, compression)

[docstring: anuga.caching.caching.msg5 (anuga/caching/caching.py, line 2321)]
signature: def msg5(CD, FN, deps, compression):

Message 5

USAGE:
  msg5(CD, FN, deps, compression)

DESCRIPTION:
 Print dependency stats. Used by msg3 and msg4

[docstring: anuga.caching.caching.msg6 (anuga/caching/caching.py, line 2384)]
signature: def msg6(funcname, args, kwargs):

Message 6

USAGE:
  msg6(funcname, args, kwargs)

[docstring: anuga.caching.caching.msg7 (anuga/caching/caching.py, line 2398)]
signature: def msg7(args, kwargs):

Message 7

USAGE:
  msg7(args, kwargs):

[docstring: anuga.caching.caching.msg8 (anuga/caching/caching.py, line 2431)]
signature: def msg8(reason):

Message 8

USAGE:
  msg8(reason):

[docstring: anuga.caching.caching.print_header_box (anuga/caching/caching.py, line 2449)]
signature: def print_header_box(line):

Print line in a nice box.

USAGE:
  print_header_box(line)

[docstring: anuga.caching.caching.print_footer (anuga/caching/caching.py, line 2472)]
signature: def print_footer():

Print line same width as that of print_header_box.
  

[docstring: anuga.caching.caching.mkargstr (anuga/caching/caching.py, line 2483)]
signature: def mkargstr(args, textwidth, argstr='', level=0):

Generate a string containing first textwidth characters of arguments.

USAGE:
  mkargstr(args, textwidth, argstr = '', level=0)

DESCRIPTION:
  Exactly the same as str(args) possibly followed by truncation,
  but faster if args is huge.

[docstring: anuga.caching.caching.logtestOK (anuga/caching/caching.py, line 2557)]
signature: def logtestOK(msg):

Print OK msg if test is OK.

USAGE
  logtestOK(message)

[docstring: anuga.caching.caching.logtesterror (anuga/caching/caching.py, line 2572)]
signature: def logtesterror(msg):

Print error if test fails.

USAGE
  logtesterror(message)
