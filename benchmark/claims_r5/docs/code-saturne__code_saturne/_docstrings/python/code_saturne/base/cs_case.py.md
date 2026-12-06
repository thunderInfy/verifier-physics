# Docstrings from python/code_saturne/base/cs_case.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.base.cs_case.case_state (python/code_saturne/base/cs_case.py, line 52)]
signature: class case_state(Enum):

Enumeration for case state handling

[docstring: python.code_saturne.base.cs_case.check_exec_dir_stamp (python/code_saturne/base/cs_case.py, line 68)]
signature: def check_exec_dir_stamp(d):

Return path to execution directory if present in a given directory.
Otherwise, return given directory path

[docstring: python.code_saturne.base.cs_case.is_exec_dir_in_case (python/code_saturne/base/cs_case.py, line 96)]
signature: def is_exec_dir_in_case(case_dir, exec_dir):

Check if an execution directory is inside a standard case structure.

[docstring: python.code_saturne.base.cs_case.get_case_dir (python/code_saturne/base/cs_case.py, line 120)]
signature: def get_case_dir(case=None, param=None, coupling=None, id=None):

Check and return case path based on partial or sub-path.

[docstring: python.code_saturne.base.cs_case.get_case_state (python/code_saturne/base/cs_case.py, line 207)]
signature: def get_case_state(run_dir, coupling=False, run_timeout=3600):

Check if a run has completed successfully.
Returns a code (of case_state enumeration type)
and a dictionary with additional information.

As the required data is not stored in a single datebase or file, this is
based upon checking the existence and partial parsing of various
log files (error*, run_status*, preprocesso*.log, performance.log).
If the formatting of these files is modified, less precise information
might be returned.

Also, to account for computation which migh be indicated as running but
may have been killed by the system or resource manager, a timout
value (default 3600 seconds) may be used to compare the run_status.running
file's last timestamp and the current timestap.

Caveats: In case of coupled computations, the number of OpenMP threads
is not reported, and the number of reported MPI ranks only includes the
sum of those assigned to code_saturne-based solvers, not other solvers.

[docstring: python.code_saturne.base.cs_case.case (python/code_saturne/base/cs_case.py, line 436)]
signature: class case:

Base class from which classes handling running case should inherit.

[docstring: python.code_saturne.base.cs_case.case.print_procs_distribution (python/code_saturne/base/cs_case.py, line 617)]
signature: def print_procs_distribution(self):

Print info on the processor distribution.

[docstring: python.code_saturne.base.cs_case.case.distribute_procs (python/code_saturne/base/cs_case.py, line 644)]
signature: def distribute_procs(self, n_procs=None):

Distribute number of processors to domains,
and returns the total number of associated processes.

[docstring: python.code_saturne.base.cs_case.case.define_exec_dir (python/code_saturne/base/cs_case.py, line 774)]
signature: def define_exec_dir(self):

Define execution directory.

[docstring: python.code_saturne.base.cs_case.case.set_exec_dir (python/code_saturne/base/cs_case.py, line 794)]
signature: def set_exec_dir(self, force=False):

Create execution directory.

[docstring: python.code_saturne.base.cs_case.case.summary_init (python/code_saturne/base/cs_case.py, line 871)]
signature: def summary_init(self, exec_env):

Build summary start.

[docstring: python.code_saturne.base.cs_case.case.summary_finalize (python/code_saturne/base/cs_case.py, line 941)]
signature: def summary_finalize(self):

Output summary body.

[docstring: python.code_saturne.base.cs_case.case.copy_log (python/code_saturne/base/cs_case.py, line 966)]
signature: def copy_log(self, name):

Retrieve single log file from the execution directory

[docstring: python.code_saturne.base.cs_case.case.copy_script (python/code_saturne/base/cs_case.py, line 984)]
signature: def copy_script(self):

Retrieve script (if present) from the execution directory

[docstring: python.code_saturne.base.cs_case.case.copy_top_run_conf (python/code_saturne/base/cs_case.py, line 1017)]
signature: def copy_top_run_conf(self):

Retrieve top-level run.cfg (if present) from the top directory

[docstring: python.code_saturne.base.cs_case.case.solver_script_path (python/code_saturne/base/cs_case.py, line 1032)]
signature: def solver_script_path(self):

Determine name of solver script file.

[docstring: python.code_saturne.base.cs_case.case.generate_solver_mpmd_mpiexec (python/code_saturne/base/cs_case.py, line 1040)]
signature: def generate_solver_mpmd_mpiexec(self, n_procs, mpi_env, tool_args=''):

Generate MPMD mpiexec command.

[docstring: python.code_saturne.base.cs_case.case.generate_solver_mpmd_configfile (python/code_saturne/base/cs_case.py, line 1062)]
signature: def generate_solver_mpmd_configfile(self, n_procs, mpi_env, tool_args=''):

Generate MPMD mpiexec config file.

[docstring: python.code_saturne.base.cs_case.case.generate_solver_mpmd_configfile_srun (python/code_saturne/base/cs_case.py, line 1089)]
signature: def generate_solver_mpmd_configfile_srun(self, n_procs, mpi_env, tool_args=''):

Generate MPMD mpiexec config file for SLURM's srun.

[docstring: python.code_saturne.base.cs_case.case.generate_solver_mpmd_configfile_ccc_mprun (python/code_saturne/base/cs_case.py, line 1139)]
signature: def generate_solver_mpmd_configfile_ccc_mprun(self, n_procs, mpi_env, tool_args=''):

Generate MPMD mpiexec config file for CCRT's ccc_mprun.

[docstring: python.code_saturne.base.cs_case.case.generate_solver_mpmd_script (python/code_saturne/base/cs_case.py, line 1169)]
signature: def generate_solver_mpmd_script(self, n_procs, mpi_env, tool_args='', use_mps=False):

Generate MPMD dispatch file.

[docstring: python.code_saturne.base.cs_case.case.solver_script_body (python/code_saturne/base/cs_case.py, line 1230)]
signature: def solver_script_body(self, n_procs, mpi_env, s):

Write commands to solver script.

[docstring: python.code_saturne.base.cs_case.case.generate_solver_script (python/code_saturne/base/cs_case.py, line 1404)]
signature: def generate_solver_script(self, exec_env):

Generate localexec file.

[docstring: python.code_saturne.base.cs_case.case.update_scripts_tmp (python/code_saturne/base/cs_case.py, line 1655)]
signature: def update_scripts_tmp(self, src, dest, caption=None):

Create a stamp file in the execution directory, rename it, or destroy it.

[docstring: python.code_saturne.base.cs_case.case.add_exec_dir_stamp (python/code_saturne/base/cs_case.py, line 1702)]
signature: def add_exec_dir_stamp(self):

Create a file with the execution directory path in the results directory.

[docstring: python.code_saturne.base.cs_case.case.clear_exec_dir_stamp (python/code_saturne/base/cs_case.py, line 1715)]
signature: def clear_exec_dir_stamp(self):

Remove file with the execution directory path from the results directory.

[docstring: python.code_saturne.base.cs_case.case.exceeded_time_limit (python/code_saturne/base/cs_case.py, line 1729)]
signature: def exceeded_time_limit(self):

Check if the allocated time limit was exceeded.

[docstring: python.code_saturne.base.cs_case.case.set_run_id (python/code_saturne/base/cs_case.py, line 1743)]
signature: def set_run_id(self, run_id=None):

Set run id for calculation.

[docstring: python.code_saturne.base.cs_case.case.prepare_data (python/code_saturne/base/cs_case.py, line 1767)]
signature: def prepare_data(self, force_id=False):

Prepare data for calculation.

[docstring: python.code_saturne.base.cs_case.case.init_prepared_data (python/code_saturne/base/cs_case.py, line 1863)]
signature: def init_prepared_data(self):

Initialize prepared data for calculation.

[docstring: python.code_saturne.base.cs_case.case.preprocess (python/code_saturne/base/cs_case.py, line 1878)]
signature: def preprocess(self, n_procs=None, n_threads=None, mpiexec_options=None):

Preprocess data for and generate run script

[docstring: python.code_saturne.base.cs_case.case.run_solver (python/code_saturne/base/cs_case.py, line 1990)]
signature: def run_solver(self):

Run solver proper.

[docstring: python.code_saturne.base.cs_case.case.save_results (python/code_saturne/base/cs_case.py, line 2093)]
signature: def save_results(self):

Save calcultation results from execution directory to result
directory.

[docstring: python.code_saturne.base.cs_case.case.run (python/code_saturne/base/cs_case.py, line 2155)]
signature: def run(self, n_procs=None, n_threads=None, time_limit=None, mpiexec_options=None, scratchdir=None, run_id=None, force_id=False, stages=None, notebook_args=None, parametric_args=None, kw_args=None):

Main script.

[docstring: python.code_saturne.base.cs_case.case.suggest_id (python/code_saturne/base/cs_case.py, line 2391)]
signature: def suggest_id(self, run_id_prefix=None, run_id_suffix=None):

Suggest run id.
