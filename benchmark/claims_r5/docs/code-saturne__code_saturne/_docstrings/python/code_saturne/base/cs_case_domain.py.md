# Docstrings from python/code_saturne/base/cs_case_domain.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.base.cs_case_domain.any_to_str (python/code_saturne/base/cs_case_domain.py, line 48)]
signature: def any_to_str(arg):

Transform single values or lists to a whitespace-separated string

[docstring: python.code_saturne.base.cs_case_domain.make_clean_dir (python/code_saturne/base/cs_case_domain.py, line 63)]
signature: def make_clean_dir(path):

Create a directory, or remove files (not directories) in existing directory

[docstring: python.code_saturne.base.cs_case_domain.RunCaseError (python/code_saturne/base/cs_case_domain.py, line 77)]
signature: class RunCaseError(Exception):

Base class for exception handling.

[docstring: python.code_saturne.base.cs_case_domain.base_domain (python/code_saturne/base/cs_case_domain.py, line 96)]
signature: class base_domain:

Base class from which classes handling running case should inherit.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.__str__ (python/code_saturne/base/cs_case_domain.py, line 168)]
signature: def __str__(self):

User-readable string representation of domain object.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.__input_path_abs_dir__ (python/code_saturne/base/cs_case_domain.py, line 201)]
signature: def __input_path_abs_dir__(self, path):

Determine root directory based on given path.
Paths including RESU should be based on dest_root_dir,
those including MESH based on case_root_dir,
others in case_dir.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.set_result_dir (python/code_saturne/base/cs_case_domain.py, line 279)]
signature: def set_result_dir(self, name, given_dir=None, dest_root_dir=None):

If suffix = true, add suffix to all names in result dir.
Otherwise, create subdirectory

[docstring: python.code_saturne.base.cs_case_domain.base_domain.copy_data (python/code_saturne/base/cs_case_domain.py, line 300)]
signature: def copy_data(self):

Copy base data to the execution directory.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.init_staged_data (python/code_saturne/base/cs_case_domain.py, line 309)]
signature: def init_staged_data(self):

Initialize staged data in the execution directory.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.prepare_data (python/code_saturne/base/cs_case_domain.py, line 320)]
signature: def prepare_data(self):

Prepare data in the execution directory prior to run

[docstring: python.code_saturne.base.cs_case_domain.base_domain.copy_result (python/code_saturne/base/cs_case_domain.py, line 327)]
signature: def copy_result(self, name, purge=False):

Copy a file or directory to the results directory,
optionally removing it from the source.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.check_memory_log (python/code_saturne/base/cs_case_domain.py, line 378)]
signature: def check_memory_log(self):

Check for leaks in memory log

[docstring: python.code_saturne.base.cs_case_domain.base_domain.purge_result (python/code_saturne/base/cs_case_domain.py, line 386)]
signature: def purge_result(self, name):

Remove a file or directory from execution directory.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.get_n_procs (python/code_saturne/base/cs_case_domain.py, line 408)]
signature: def get_n_procs(self):

Returns an array (list) containing the current number of processes
associated with a solver stage followed by the minimum and maximum
number of processes.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.set_n_procs (python/code_saturne/base/cs_case_domain.py, line 419)]
signature: def set_n_procs(self, n_procs):

Assign a number of processes to a solver stage.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.solver_command (python/code_saturne/base/cs_case_domain.py, line 428)]
signature: def solver_command(self, n_tot_procs=None, need_abs_path=False):

Returns a tuple indicating the solver's working directory,
executable path, and associated command-line arguments.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.solver_set_env_command (python/code_saturne/base/cs_case_domain.py, line 443)]
signature: def solver_set_env_command(self):

Returns a shell command that may be used to load the environment
required for a given executable, or None if not needed.

[docstring: python.code_saturne.base.cs_case_domain.base_domain.summary_info (python/code_saturne/base/cs_case_domain.py, line 453)]
signature: def summary_info(self, s):

Output summary data into file s

[docstring: python.code_saturne.base.cs_case_domain.domain (python/code_saturne/base/cs_case_domain.py, line 475)]
signature: class domain(base_domain):

Handle running case.

[docstring: python.code_saturne.base.cs_case_domain.domain.__set_auto_restart__ (python/code_saturne/base/cs_case_domain.py, line 626)]
signature: def __set_auto_restart__(self):

Select latest valid checkpoint directory for restart, based on name

[docstring: python.code_saturne.base.cs_case_domain.domain.__xml_case_initialize__ (python/code_saturne/base/cs_case_domain.py, line 663)]
signature: def __xml_case_initialize__(self, path, apply_filters=False):

Build XML case object

[docstring: python.code_saturne.base.cs_case_domain.domain.__select_restart_mesh__ (python/code_saturne/base/cs_case_domain.py, line 726)]
signature: def __select_restart_mesh__(self, upstream_pending=None):

Return restart mesh input based on restart behavior.
Return None if not a restart or restart mesh input is not used

[docstring: python.code_saturne.base.cs_case_domain.domain.read_parameter_file (python/code_saturne/base/cs_case_domain.py, line 773)]
signature: def read_parameter_file(self, param):

Parse the optional XML parameter file.

[docstring: python.code_saturne.base.cs_case_domain.domain.copy_data (python/code_saturne/base/cs_case_domain.py, line 794)]
signature: def copy_data(self):

Copy base data to the execution directory

[docstring: python.code_saturne.base.cs_case_domain.domain.init_staged_data (python/code_saturne/base/cs_case_domain.py, line 871)]
signature: def init_staged_data(self):

Initialize staged data in the execution directory.

[docstring: python.code_saturne.base.cs_case_domain.domain.symlink (python/code_saturne/base/cs_case_domain.py, line 904)]
signature: def symlink(self, target, link=None, check_type=None):

Create a symbolic link to a file, or copy it if links are
not possible

[docstring: python.code_saturne.base.cs_case_domain.domain.needs_compile (python/code_saturne/base/cs_case_domain.py, line 950)]
signature: def needs_compile(self):

Compile and link user subroutines if necessary

[docstring: python.code_saturne.base.cs_case_domain.domain.compile_and_link (python/code_saturne/base/cs_case_domain.py, line 987)]
signature: def compile_and_link(self):

Compile and link user subroutines if necessary

[docstring: python.code_saturne.base.cs_case_domain.domain.prepare_data (python/code_saturne/base/cs_case_domain.py, line 1059)]
signature: def prepare_data(self):

Prepare data in the execution directory prior to run

[docstring: python.code_saturne.base.cs_case_domain.domain.preprocess (python/code_saturne/base/cs_case_domain.py, line 1204)]
signature: def preprocess(self):

Runs the preprocessor in the execution directory

[docstring: python.code_saturne.base.cs_case_domain.domain.solver_command (python/code_saturne/base/cs_case_domain.py, line 1385)]
signature: def solver_command(self, n_tot_procs=None, need_abs_path=False):

Returns a tuple indicating the solver's working directory,
executable path, and associated command-line arguments.

[docstring: python.code_saturne.base.cs_case_domain.domain.copy_results (python/code_saturne/base/cs_case_domain.py, line 1417)]
signature: def copy_results(self):

Retrieve solver results from the execution directory

[docstring: python.code_saturne.base.cs_case_domain.domain.check_memory_log (python/code_saturne/base/cs_case_domain.py, line 1510)]
signature: def check_memory_log(self):

Check for leaks in memory log

[docstring: python.code_saturne.base.cs_case_domain.domain.summary_info (python/code_saturne/base/cs_case_domain.py, line 1555)]
signature: def summary_info(self, s):

Output summary data into file s

[docstring: python.code_saturne.base.cs_case_domain.syrthes_domain.solver_command (python/code_saturne/base/cs_case_domain.py, line 1697)]
signature: def solver_command(self, n_tot_procs=None, need_abs_path=False):

Returns a tuple indicating SYRTHES's working directory,
executable path, and associated command-line arguments.

[docstring: python.code_saturne.base.cs_case_domain.syrthes_domain.solver_set_env_command (python/code_saturne/base/cs_case_domain.py, line 1728)]
signature: def solver_set_env_command(self):

Returns a shell command that may be used to load the environment
required for a given executable, or None if not needed.

[docstring: python.code_saturne.base.cs_case_domain.syrthes_domain.__init_syrthes_case__ (python/code_saturne/base/cs_case_domain.py, line 1738)]
signature: def __init_syrthes_case__(self):

Build or rebuild syrthes object

[docstring: python.code_saturne.base.cs_case_domain.syrthes_domain.prepare_data (python/code_saturne/base/cs_case_domain.py, line 1828)]
signature: def prepare_data(self):

Fill SYRTHES domain structure
Copy data to the execution directory
Compile and link syrthes executable

[docstring: python.code_saturne.base.cs_case_domain.syrthes_domain.preprocess (python/code_saturne/base/cs_case_domain.py, line 1884)]
signature: def preprocess(self):

Partition mesh for parallel run if required by user

[docstring: python.code_saturne.base.cs_case_domain.syrthes_domain.copy_results (python/code_saturne/base/cs_case_domain.py, line 1913)]
signature: def copy_results(self):

Retrieve results from the execution directory

[docstring: python.code_saturne.base.cs_case_domain.syrthes_domain.summary_info (python/code_saturne/base/cs_case_domain.py, line 1953)]
signature: def summary_info(self, s):

Output summary data into file s

[docstring: python.code_saturne.base.cs_case_domain.cathare_domain (python/code_saturne/base/cs_case_domain.py, line 1966)]
signature: class cathare_domain(domain):

Class specific to coupling with CATHARE.

[docstring: python.code_saturne.base.cs_case_domain.cathare_domain.compile_cathare2_lib (python/code_saturne/base/cs_case_domain.py, line 2057)]
signature: def compile_cathare2_lib(self):

Copy the Cathare .dat file and the different .f files to the execution
folder. Then generate the .so lib based on the ICoCo API of
CATHARE2.

[docstring: python.code_saturne.base.cs_case_domain.cathare_domain.compile_cathare3_lib (python/code_saturne/base/cs_case_domain.py, line 2132)]
signature: def compile_cathare3_lib(self):

Compile if needed the C3 lib.

[docstring: python.code_saturne.base.cs_case_domain.cathare_domain.compile_and_link (python/code_saturne/base/cs_case_domain.py, line 2218)]
signature: def compile_and_link(self):

Compile and link user subroutines if needed.

[docstring: python.code_saturne.base.cs_case_domain.cathare_domain.solver_command (python/code_saturne/base/cs_case_domain.py, line 2234)]
signature: def solver_command(self, n_tot_procs=None, need_abs_path=False):

Returns a tuple indicating the script's working directory,
executable path, and associated command-line arguments.

[docstring: python.code_saturne.base.cs_case_domain.python_domain.copy_data (python/code_saturne/base/cs_case_domain.py, line 2320)]
signature: def copy_data(self):

Copy data to run directory

[docstring: python.code_saturne.base.cs_case_domain.python_domain.preprocess (python/code_saturne/base/cs_case_domain.py, line 2334)]
signature: def preprocess(self):

Preprocess dummy function: Does nothing for a standard python script

[docstring: python.code_saturne.base.cs_case_domain.python_domain.copy_results (python/code_saturne/base/cs_case_domain.py, line 2343)]
signature: def copy_results(self):

Copy results dummy function: Does nothing for a standard python script

[docstring: python.code_saturne.base.cs_case_domain.python_domain.summary_info (python/code_saturne/base/cs_case_domain.py, line 2352)]
signature: def summary_info(self, s):

output summary data into file s

[docstring: python.code_saturne.base.cs_case_domain.python_domain.solver_command (python/code_saturne/base/cs_case_domain.py, line 2361)]
signature: def solver_command(self, n_tot_procs=None, need_abs_path=False):

Returns a tuple indicating the script's working directory,
executable path, and associated command-line arguments.

[docstring: python.code_saturne.base.cs_case_domain.aster_domain.copy_data (python/code_saturne/base/cs_case_domain.py, line 2450)]
signature: def copy_data(self):

Copy data to run directory

[docstring: python.code_saturne.base.cs_case_domain.aster_domain.preprocess (python/code_saturne/base/cs_case_domain.py, line 2464)]
signature: def preprocess(self):

Preprocess dummy function: Does nothing for a standard python script

[docstring: python.code_saturne.base.cs_case_domain.aster_domain.copy_results (python/code_saturne/base/cs_case_domain.py, line 2473)]
signature: def copy_results(self):

Copy results dummy function: Does nothing for a standard python script

[docstring: python.code_saturne.base.cs_case_domain.aster_domain.summary_info (python/code_saturne/base/cs_case_domain.py, line 2482)]
signature: def summary_info(self, s):

output summary data into file s

[docstring: python.code_saturne.base.cs_case_domain.aster_domain.solver_command (python/code_saturne/base/cs_case_domain.py, line 2491)]
signature: def solver_command(self, n_tot_procs=int, need_abs_path=False, use_srun=False, tool_args=''):

Returns a tuple indicating the script's working directory,
executable path, associated command-line arguments, and
optionally the path of the srun wrapper.
