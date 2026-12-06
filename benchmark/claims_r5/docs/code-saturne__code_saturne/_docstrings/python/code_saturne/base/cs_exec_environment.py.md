# Docstrings from python/code_saturne/base/cs_exec_environment.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.base.cs_exec_environment.abs_exec_path (python/code_saturne/base/cs_exec_environment.py, line 46)]
signature: def abs_exec_path(path):

Find an executable in the system path.

[docstring: python.code_saturne.base.cs_exec_environment.separate_args (python/code_saturne/base/cs_exec_environment.py, line 69)]
signature: def separate_args(s):

Separate arguments that may contain whitespace, depending on whether
whitespace is protected or not by ", ', and \ characters.
If quotes are found after the beginning of a string, such as in
--option="string 1", do not remove them.

[docstring: python.code_saturne.base.cs_exec_environment.enquote_arg (python/code_saturne/base/cs_exec_environment.py, line 121)]
signature: def enquote_arg(s):

Add quotes around argument if it contains whitespace, leave it
unchanged otherwise; if the argument already contains unprotected
quotes, do not add any more (so for example --option="string 1"
is unchanged).

[docstring: python.code_saturne.base.cs_exec_environment.assemble_args (python/code_saturne/base/cs_exec_environment.py, line 145)]
signature: def assemble_args(cmd):

Assemble separate arguments.

[docstring: python.code_saturne.base.cs_exec_environment.update_command_no_value (python/code_saturne/base/cs_exec_environment.py, line 161)]
signature: def update_command_no_value(args, options, present):

Adds, updates, or removes parts of a command to pass a given option.
The command is provided as a list, and options defining a value may be
defined as a tuple (to allow for multiple variants).

If no option was previously present and a value is added, the first
syntax of the options tuple will be used.

[docstring: python.code_saturne.base.cs_exec_environment.update_command_single_value (python/code_saturne/base/cs_exec_environment.py, line 213)]
signature: def update_command_single_value(args, options, value):

Adds, updates, or removes parts of a command to pass a given value.
The command is provided as a list, and options defining a value may be
defined as a tuple (to allow for multiple variants).

In all cases, this function assumes the option is followed by a single
value argument.
Options and values may be defined as separate (successive) arguments,
or be separated by a '=' character when the matching option
ends with '='. To allow both syntaxes, a given option may be passed
both with and without that separator; for example:
options = ('--param=', '--param', '-p').

If no option was previously present and a value is added, the first
syntax of the options tuple will be used.

[docstring: python.code_saturne.base.cs_exec_environment.get_command_single_value (python/code_saturne/base/cs_exec_environment.py, line 317)]
signature: def get_command_single_value(args, options, default=None):

Obtain a value from a command line if availble, or using a default otherwise
The command is provided as a list, and options defining a value may be
defined as a tuple (to allow for multiple variants).

In all cases, this function assumes the option is followed by a single
value argument.
Options and values may be defined as separate (successive) arguments,
or be separated by a '=' character when the matching option
ands with '='. To allow both syntaxes, a given option may be pased
both with and without that separator; for example:
options = ('--param=', '--param', '-p').

[docstring: python.code_saturne.base.cs_exec_environment.get_shell_type (python/code_saturne/base/cs_exec_environment.py, line 350)]
signature: def get_shell_type():

Get name of current shell if available.
(Bourne shell variants are handled, C-shell variants are not).

[docstring: python.code_saturne.base.cs_exec_environment.append_shell_shebang (python/code_saturne/base/cs_exec_environment.py, line 369)]
signature: def append_shell_shebang(l):

Append lines for shell shebang or '@echo off' for a Windows COMMAND.

[docstring: python.code_saturne.base.cs_exec_environment.write_shell_shebang (python/code_saturne/base/cs_exec_environment.py, line 383)]
signature: def write_shell_shebang(fd):

Write the shell shebang or '@echo off' for a Windows COMMAND.

[docstring: python.code_saturne.base.cs_exec_environment.append_script_comment (python/code_saturne/base/cs_exec_environment.py, line 396)]
signature: def append_script_comment(l, comment):

Add a comment in a script buffer list in the correct form.
(starting with a '#' for Linux shells and 'rem' for Windows COMMAND).

[docstring: python.code_saturne.base.cs_exec_environment.write_script_comment (python/code_saturne/base/cs_exec_environment.py, line 409)]
signature: def write_script_comment(fd, comment):

Write a comment in a script in the correct form.
(starting with a '#' for Linux shells and 'rem' for Windows COMMAND).

[docstring: python.code_saturne.base.cs_exec_environment.write_export_env (python/code_saturne/base/cs_exec_environment.py, line 423)]
signature: def write_export_env(fd, var, value, prefix=''):

Write the correct command so as to export environment variables.
The optional prefix can be used for indenting or commenting

[docstring: python.code_saturne.base.cs_exec_environment.prepend_path_command (python/code_saturne/base/cs_exec_environment.py, line 446)]
signature: def prepend_path_command(var, user_path):

Determine the correct command so as to export PATH-type variables.

[docstring: python.code_saturne.base.cs_exec_environment.write_prepend_path (python/code_saturne/base/cs_exec_environment.py, line 464)]
signature: def write_prepend_path(fd, var, user_path):

Write the correct command so as to export PATH-type variables.

[docstring: python.code_saturne.base.cs_exec_environment.write_catalyst2_vars (python/code_saturne/base/cs_exec_environment.py, line 474)]
signature: def write_catalyst2_vars(pkg, fd):

Write Catalyst2 environment variables.

[docstring: python.code_saturne.base.cs_exec_environment.write_mps_start (python/code_saturne/base/cs_exec_environment.py, line 507)]
signature: def write_mps_start(fd):

Write MPS start code in run script.
This assumes we use an MPMD type launcher script (whether
we have multiple programs or not) so as to be able to run
rank_specific code around the main executable.

[docstring: python.code_saturne.base.cs_exec_environment.write_mps_stop (python/code_saturne/base/cs_exec_environment.py, line 562)]
signature: def write_mps_stop(fd):

Write MPS stop code in run script.
This assumes we use an MPMD type launcher script (whether
we have multiple programs or not) so as to be able to run
rank_specific code around the main executable.

[docstring: python.code_saturne.base.cs_exec_environment.clean_path (python/code_saturne/base/cs_exec_environment.py, line 589)]
signature: def clean_path(path):

Remove duplicates from path.

[docstring: python.code_saturne.base.cs_exec_environment.get_script_positional_args (python/code_saturne/base/cs_exec_environment.py, line 633)]
signature: def get_script_positional_args():

Write the positional arguments with a newline character.

[docstring: python.code_saturne.base.cs_exec_environment.get_script_return_code (python/code_saturne/base/cs_exec_environment.py, line 646)]
signature: def get_script_return_code():

Write the return code with a newline character.

[docstring: python.code_saturne.base.cs_exec_environment.clean_os_environ_for_shell (python/code_saturne/base/cs_exec_environment.py, line 659)]
signature: def clean_os_environ_for_shell():

Clean environment relative to sub-shells.

[docstring: python.code_saturne.base.cs_exec_environment.filtered_os_environ_for_shell (python/code_saturne/base/cs_exec_environment.py, line 682)]
signature: def filtered_os_environ_for_shell(env=None):

Return filtered environment relative to sub-shells.

[docstring: python.code_saturne.base.cs_exec_environment.full_os_environ_for_shell (python/code_saturne/base/cs_exec_environment.py, line 701)]
signature: def full_os_environ_for_shell(env=None):

Return environment relative to sub-shells.

[docstring: python.code_saturne.base.cs_exec_environment.run_command (python/code_saturne/base/cs_exec_environment.py, line 724)]
signature: def run_command(args, pkg=None, echo=False, stdout=sys.stdout, stderr=sys.stderr, env=None):

Run a command.

[docstring: python.code_saturne.base.cs_exec_environment.get_command_output (python/code_saturne/base/cs_exec_environment.py, line 802)]
signature: def get_command_output(cmd):

Run a command and return it's standard output.

[docstring: python.code_saturne.base.cs_exec_environment.get_command_outputs (python/code_saturne/base/cs_exec_environment.py, line 821)]
signature: def get_command_outputs(cmd):

Run a command and return it's standard and error outputs.

[docstring: python.code_saturne.base.cs_exec_environment.set_modules (python/code_saturne/base/cs_exec_environment.py, line 835)]
signature: def set_modules(pkg):

Set environment modules if present.

[docstring: python.code_saturne.base.cs_exec_environment.source_shell_script (python/code_saturne/base/cs_exec_environment.py, line 865)]
signature: def source_shell_script(path):

Source shell script.

[docstring: python.code_saturne.base.cs_exec_environment.get_rcfile (python/code_saturne/base/cs_exec_environment.py, line 936)]
signature: def get_rcfile(pkg, stage=None):

Get path to file rcfile in preferences file if present.
If a stage is specified, the "rcfile_<stage>" configuration entry
is read instead of "rcfile".

[docstring: python.code_saturne.base.cs_exec_environment.source_rcfile (python/code_saturne/base/cs_exec_environment.py, line 960)]
signature: def source_rcfile(pkg):

Source user environement if defined by rcfile in preferences file.

[docstring: python.code_saturne.base.cs_exec_environment.set_pkg_env (python/code_saturne/base/cs_exec_environment.py, line 971)]
signature: def set_pkg_env(pkg):

Set package environment if needed

[docstring: python.code_saturne.base.cs_exec_environment.get_ld_library_path_additions (python/code_saturne/base/cs_exec_environment.py, line 981)]
signature: def get_ld_library_path_additions(pkg):

return library search path additions.

With ELF shared libraries (Linux/Unix), We may need to add
paths to LD_LIBRARY_PATH, because if the compiler is configured
to use --enable-new-dtags,
DT_RUNPATH will be present instead of DT_RPATH in the library header,
and will have lower priority than LD_LIBRARY_PATH.

This function determines which paths should be added to
ld_library_path for safety.

[docstring: python.code_saturne.base.cs_exec_environment.source_syrthes_env (python/code_saturne/base/cs_exec_environment.py, line 1018)]
signature: def source_syrthes_env(pkg, verbose=True, force=False):

Source SYRTHES environment

[docstring: python.code_saturne.base.cs_exec_environment.get_parent_process_path (python/code_saturne/base/cs_exec_environment.py, line 1108)]
signature: def get_parent_process_path():

Retrieve parent script path, when possible

[docstring: python.code_saturne.base.cs_exec_environment.makedir_threadsafe (python/code_saturne/base/cs_exec_environment.py, line 1127)]
signature: def makedir_threadsafe(path):

Create directory with possible concurrency

[docstring: python.code_saturne.base.cs_exec_environment.batch_info.__init__ (python/code_saturne/base/cs_exec_environment.py, line 1151)]
signature: def __init__(self):

Get batch system information.

[docstring: python.code_saturne.base.cs_exec_environment.batch_info.get_remaining_time (python/code_saturne/base/cs_exec_environment.py, line 1212)]
signature: def get_remaining_time(self):

Get remaining time if available from batch system.

[docstring: python.code_saturne.base.cs_exec_environment.resource_info.__init__ (python/code_saturne/base/cs_exec_environment.py, line 1243)]
signature: def __init__(self, n_procs=None, n_procs_default=None, n_threads=None):

Get execution resources information.

[docstring: python.code_saturne.base.cs_exec_environment.resource_info.n_procs_per_node (python/code_saturne/base/cs_exec_environment.py, line 1422)]
signature: def n_procs_per_node(self):

Determine number of processors per node.

[docstring: python.code_saturne.base.cs_exec_environment.resource_info.n_procs_from_hosts_file (python/code_saturne/base/cs_exec_environment.py, line 1436)]
signature: def n_procs_from_hosts_file(self, hosts_file):

Compute number of hosts from a hostsfile.

[docstring: python.code_saturne.base.cs_exec_environment.resource_info.n_procs_from_hosts_list (python/code_saturne/base/cs_exec_environment.py, line 1456)]
signature: def n_procs_from_hosts_list(self, hosts_list, is_copy=False):

Determine number of processors and nodes from hosts list.

[docstring: python.code_saturne.base.cs_exec_environment.resource_info.get_hosts_list (python/code_saturne/base/cs_exec_environment.py, line 1483)]
signature: def get_hosts_list(self):

Get execution resources information.

[docstring: python.code_saturne.base.cs_exec_environment.resource_info.get_hosts_file (python/code_saturne/base/cs_exec_environment.py, line 1521)]
signature: def get_hosts_file(self, wdir=None):

Returns the name of the hostsfile associated with the
resource manager. A hostsfile is built from a hosts
list if necessary.

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.__init__ (python/code_saturne/base/cs_exec_environment.py, line 1574)]
signature: def __init__(self, pkg, resource_info=None, wdir=None):

Returns MPI environment info.

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.__get_mpiexec_absname__ (python/code_saturne/base/cs_exec_environment.py, line 1685)]
signature: def __get_mpiexec_absname__(self, p):

Build absolute pathname matching mpiexec command.

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.__get_mpich_default_pm__ (python/code_saturne/base/cs_exec_environment.py, line 1708)]
signature: def __get_mpich_default_pm__(self, mpiexec_path):

Try to determine the program manager for MPICH.

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.__init_mpich__ (python/code_saturne/base/cs_exec_environment.py, line 1768)]
signature: def __init_mpich__(self, p, resource_info=None, wdir=None):

Initialize for MPICH environment.

MPICH, and its derivatives allow for different process
managers, all or some of which may be built depending on
installation options:

- HYDRA is the default on Unix-type systems. It natively uses
  existing daemons on the system such as ssh, SLURM, PBS, etc.

- gforker is a simple manager that creates all processes on
  a single machine (the equivalent seem possible with HYDRA
  using "mpiexec -bootstrap fork")

- remshell is a very simple version of mpiexec which makes use of
  the ssh command to start processes on a collection of
  machines. It ignores the command line options which control
  the environment variables given to MPI programs.
  A hostsfile by name of machines should contain the list
  of machines on which to run, one machine name per line
  (machines may be listed multiple times if necessary).

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.__init_openmpi__ (python/code_saturne/base/cs_exec_environment.py, line 1897)]
signature: def __init_openmpi__(self, p, resource_info=None, wdir=None):

Initialize for OpenMPI launcher.

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.__init_platform_mpi__ (python/code_saturne/base/cs_exec_environment.py, line 1997)]
signature: def __init_platform_mpi__(self, p, resource_info=None, wdir=None):

Initialize for Platform MPI environment.

The last version of HP MPI is version 2.3, released early 2009.
HP MPI was then acquired by Platform MPI (formerly Scali MPI),
which merged Scali MPI and HP MPI in Platform MPI 8.0.

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.__init_msmpi__ (python/code_saturne/base/cs_exec_environment.py, line 2039)]
signature: def __init_msmpi__(self, p, resource_info=None, wdir=None):

Initialize for MS-MPI environment.

Microsoft MPI is based on standard MPICH distribution.

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.__init_srun__ (python/code_saturne/base/cs_exec_environment.py, line 2066)]
signature: def __init_srun__(self, p, resource_info=None, wdir=None):

Initialize for SLURM srun launcher.

SLURM and the MPI library used must be configured correctly.
For example, with Open MPI, SLURM should be compiled with PMIX support,
so `srun --mpi=list` should return a list including `pmix`,
and Open MPI should also include PMIX support.
Otherwise, `srun` can be used to generate a hostfile, but should
not be used to run the code directly.

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.__init_other__ (python/code_saturne/base/cs_exec_environment.py, line 2089)]
signature: def __init_other__(self, p, resource_info=None, wdir=None):

Initialize MPI environment info for environments not handled
in one the the previous cases.

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.info (python/code_saturne/base/cs_exec_environment.py, line 2109)]
signature: def info(self):

Outputs MPI environment information in known cases.

[docstring: python.code_saturne.base.cs_exec_environment.mpi_environment.unset_mpmd_mode (python/code_saturne/base/cs_exec_environment.py, line 2123)]
signature: def unset_mpmd_mode(self, mpi_mpmd_mode):

Unset mask allowing a given mpmd mode.

[docstring: python.code_saturne.base.cs_exec_environment.exec_environment.__init__ (python/code_saturne/base/cs_exec_environment.py, line 2139)]
signature: def __init__(self, pkg, wdir=None, n_procs=None, n_procs_default=None, n_threads=None):

Returns Execution environment.
