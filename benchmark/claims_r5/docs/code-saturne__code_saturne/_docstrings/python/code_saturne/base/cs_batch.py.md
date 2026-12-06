# Docstrings from python/code_saturne/base/cs_batch.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.base.cs_batch.parse_wall_time_slurm (python/code_saturne/base/cs_batch.py, line 35)]
signature: def parse_wall_time_slurm(s):

Parse SLURM wall time

[docstring: python.code_saturne.base.cs_batch.generate_header (python/code_saturne/base/cs_batch.py, line 68)]
signature: def generate_header(batch_template=None, job_name=None, package=None):

Generate batch header lines based on batch template configuration

[docstring: python.code_saturne.base.cs_batch.batch (python/code_saturne/base/cs_batch.py, line 121)]
signature: class batch:

Parse and modify special batch options in text file lines

[docstring: python.code_saturne.base.cs_batch.batch.__init__ (python/code_saturne/base/cs_batch.py, line 128)]
signature: def __init__(self, package, install_config=None):

Constructor.

[docstring: python.code_saturne.base.cs_batch.batch.__get_command_output__ (python/code_saturne/base/cs_batch.py, line 211)]
signature: def __get_command_output__(self, cmd):

Run a command and return it's standard output.

[docstring: python.code_saturne.base.cs_batch.batch.__pre_parse__ (python/code_saturne/base/cs_batch.py, line 236)]
signature: def __pre_parse__(self, s):

Pre-parse batch line

[docstring: python.code_saturne.base.cs_batch.batch.__parse_lines_env_vars__ (python/code_saturne/base/cs_batch.py, line 250)]
signature: def __parse_lines_env_vars__(self, lines):

Parse environment variables in batch file lines

[docstring: python.code_saturne.base.cs_batch.batch.__update_lines_env_vars__ (python/code_saturne/base/cs_batch.py, line 282)]
signature: def __update_lines_env_vars__(self, lines):

Update environment variables in batch file lines

[docstring: python.code_saturne.base.cs_batch.batch.__parse_lines_slurm__ (python/code_saturne/base/cs_batch.py, line 319)]
signature: def __parse_lines_slurm__(self, lines):

Parse SLURM batch file lines

[docstring: python.code_saturne.base.cs_batch.batch.__update_lines_slurm__ (python/code_saturne/base/cs_batch.py, line 360)]
signature: def __update_lines_slurm__(self, lines, add_var=None, rm_var=[]):

Update the SLURM batch file from dictionary self.params.

[docstring: python.code_saturne.base.cs_batch.batch.__parse_lines_ccc__ (python/code_saturne/base/cs_batch.py, line 484)]
signature: def __parse_lines_ccc__(self, lines):

Parse CCC (CCRT) batch file lines

[docstring: python.code_saturne.base.cs_batch.batch.__update_lines_ccc__ (python/code_saturne/base/cs_batch.py, line 511)]
signature: def __update_lines_ccc__(self, lines):

Update the Platform LSF batch file lines

[docstring: python.code_saturne.base.cs_batch.batch.__parse_lines_lsf__ (python/code_saturne/base/cs_batch.py, line 540)]
signature: def __parse_lines_lsf__(self, lines):

Parse Platform LSF batch file lines

[docstring: python.code_saturne.base.cs_batch.batch.__update_lines_lsf__ (python/code_saturne/base/cs_batch.py, line 568)]
signature: def __update_lines_lsf__(self, lines):

Update the Platform LSF batch file lines

[docstring: python.code_saturne.base.cs_batch.batch.__parse_lines_pbs__ (python/code_saturne/base/cs_batch.py, line 594)]
signature: def __parse_lines_pbs__(self, lines):

Parse PBS batch file lines

[docstring: python.code_saturne.base.cs_batch.batch.__update_lines_pbs__ (python/code_saturne/base/cs_batch.py, line 653)]
signature: def __update_lines_pbs__(self, lines):

Update the PBS batch file from dictionary self.params.

[docstring: python.code_saturne.base.cs_batch.batch.__parse_lines_sge__ (python/code_saturne/base/cs_batch.py, line 707)]
signature: def __parse_lines_sge__(self, lines):

Parse Sun Grid Engine batch file lines

[docstring: python.code_saturne.base.cs_batch.batch.__update_lines_sge__ (python/code_saturne/base/cs_batch.py, line 744)]
signature: def __update_lines_sge__(self, lines):

Update the Sun Grid Engine batch file lines

[docstring: python.code_saturne.base.cs_batch.batch.parse_lines (python/code_saturne/base/cs_batch.py, line 783)]
signature: def parse_lines(self, lines):

Fill self.params reading the job file.

[docstring: python.code_saturne.base.cs_batch.batch.update_lines (python/code_saturne/base/cs_batch.py, line 804)]
signature: def update_lines(self, lines, keyword=None, add_var=None, rm_var=[]):

Update the batch file from reading dictionary self.params.
If a keyword is given, its presence is checked.

[docstring: python.code_saturne.base.cs_batch.batch.submit_command_prefix (python/code_saturne/base/cs_batch.py, line 832)]
signature: def submit_command_prefix(self):

Return the command prefix used to submit a job.

[docstring: python.code_saturne.base.cs_batch.batch.get_class_list (python/code_saturne/base/cs_batch.py, line 841)]
signature: def get_class_list(self):

Return the list of available classes

[docstring: python.code_saturne.base.cs_batch.batch.get_n_procs (python/code_saturne/base/cs_batch.py, line 906)]
signature: def get_n_procs(self, lines):

Query number of processes defined by a job header.

[docstring: python.code_saturne.base.cs_batch.batch.get_help_text (python/code_saturne/base/cs_batch.py, line 927)]
signature: def get_help_text(self, package=None):

Read batch help text based on configuration
