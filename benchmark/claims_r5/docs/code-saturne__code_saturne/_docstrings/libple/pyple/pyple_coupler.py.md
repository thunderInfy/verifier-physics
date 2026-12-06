# Docstrings from libple/pyple/pyple_coupler.py (Python; signature line and docstring only, code bodies not shown)

[docstring: libple.pyple.pyple_coupler.pyple_coupler (libple/pyple/pyple_coupler.py, line 39)]
signature: class pyple_coupler:

Coupling class based on PLE

[docstring: libple.pyple.pyple_coupler.pyple_coupler.__init__ (libple/pyple/pyple_coupler.py, line 46)]
signature: def __init__(self, run_dir=None, verbosity=1, logfile=None, logdir=None, output_mode='master', use_mpi=True):

Init method.
:param name: string
             name of the app
:param verbosity:   int, optional
                    log verbosity level
                    default value is 1.
                    1:info level
                    2:debug level
                    If negative value, no output
:param logfile:     string, optional
                    User defined name for the logfile.
                    Default is None, leading to the default value of
                    init_log method
:param logdir:      string, optional
                    User defined directory name for the logfile.
                    Default is None, use the current working directory
:param output_mode: string, optional
                    Log output mode. Options are "all" or "master"
                    default is "master"

[docstring: libple.pyple.pyple_coupler.pyple_coupler._parse_cmd_line (libple/pyple/pyple_coupler.py, line 109)]
signature: def _parse_cmd_line(self, argv):

Parse the command line in launch script
:param argv: list
             list of command line input arguments

[docstring: libple.pyple.pyple_coupler.pyple_coupler.init_log (libple/pyple/pyple_coupler.py, line 141)]
signature: def init_log(self):

Init the log file
default logfile name is:
<app_name>_<rank>_pyple_coupler.log'

[docstring: libple.pyple.pyple_coupler.pyple_coupler.log (libple/pyple/pyple_coupler.py, line 185)]
signature: def log(self, msg, verbosity=0):

Write a message to the log file.
:param msg:       string
                  message to be printed
:param verbosity: int, optional
                  verbosity level of the message
                  default is 0
                  debug   is 1

[docstring: libple.pyple.pyple_coupler.pyple_coupler.check_mpi_status (libple/pyple/pyple_coupler.py, line 206)]
signature: def check_mpi_status(self):

Check that MPI and PLE are available and initialized.

[docstring: libple.pyple.pyple_coupler.pyple_coupler.init_coupling (libple/pyple/pyple_coupler.py, line 236)]
signature: def init_coupling(self, app_name=None, app_type=None):

Start the coupling communicator based on the PLE coupling library
of code_saturne

[docstring: libple.pyple.pyple_coupler.pyple_coupler.get_app_ranks (libple/pyple/pyple_coupler.py, line 299)]
signature: def get_app_ranks(self, app_name):

Retrieve the ranks in MPI_COMM_WORLD of a given app
:param app_name: string
                 name of the app

[docstring: libple.pyple.pyple_coupler.pyple_coupler.sync_coupling_status (libple/pyple/pyple_coupler.py, line 321)]
signature: def sync_coupling_status(self, user_flags=ple_coupling.PLE_COUPLING_FLAGS['TS_MIN'], end_coupling=False, app_dt=100000000.0):

Sync with the other codes/apps using PLE.
Returns exit_status which tells us if the coupling needs to stop.
0: continue
1: stop

:param user_flags  : User sync flags (defined in PLE_COUPLING_FLAGS)
                     default is 'TS_MIN'-> compute min time step
:param end_coupling: bool, optional
                     Flag to force the end of the coupled run.
                     default is False
:param app_dt      : float, optional
                     application time step to use for syncing
                     default is 100000000.0

[docstring: libple.pyple.pyple_coupler.pyple_coupler.get_status (libple/pyple/pyple_coupler.py, line 388)]
signature: def get_status(self):

Get status of apps from the coupling ple_mpi_set,
coherent with last sync call.

[docstring: libple.pyple.pyple_coupler.pyple_coupler.finalize (libple/pyple/pyple_coupler.py, line 398)]
signature: def finalize(self, force_exit=True):

Finalize the coupling and exit if necessary
:param force_exit: bool, optional
                   call sys.exit() to provide a proper exit
                   default value is True
