# Docstrings from src/psyclone/domain/lfric/lfric_run_time_checks.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.psyclone.domain.lfric.lfric_run_time_checks (src/psyclone/domain/lfric/lfric_run_time_checks.py, line 1)]
signature: module src.psyclone.domain.lfric.lfric_run_time_checks

This module contains the LFRicRunTimeChecks class which handles
declarations and code generation for run-time checks. The methods
check fields' function spaces and read-only fields against kernel
function-space metadata on initialisation. The class inherits from
the LFRicCollection class.

[docstring: src.psyclone.domain.lfric.lfric_run_time_checks.LFRicRunTimeChecks (src/psyclone/domain/lfric/lfric_run_time_checks.py, line 26)]
signature: class LFRicRunTimeChecks(LFRicCollection):

Handle declarations and code generation for run-time checks. This
is not used in the stub generator.

[docstring: src.psyclone.domain.lfric.lfric_run_time_checks.LFRicRunTimeChecks.invoke_declarations (src/psyclone/domain/lfric/lfric_run_time_checks.py, line 32)]
signature: def invoke_declarations(self):

Insert declarations of all data and functions required by the
run-time checks code into the PSy layer.

[docstring: src.psyclone.domain.lfric.lfric_run_time_checks.LFRicRunTimeChecks._check_field_fs (src/psyclone/domain/lfric/lfric_run_time_checks.py, line 63)]
signature: def _check_field_fs(self, cursor: int) -> int:

Internal method that adds run-time checks to make sure that the
field's function space is consistent with the appropriate
kernel metadata function spaces.

:param int cursor: position where to add the next initialisation
    statements.
:returns: Updated cursor value.
:rtype: int

[docstring: src.psyclone.domain.lfric.lfric_run_time_checks.LFRicRunTimeChecks._check_field_ro (src/psyclone/domain/lfric/lfric_run_time_checks.py, line 170)]
signature: def _check_field_ro(self, cursor: int) -> int:

Internal method that adds runtime checks to make sure that if the
field is on a read-only function space then the associated
kernel metadata does not specify that the field is modified.

As we make use of the LFRic infrastructure halo exchange
function, there is no need to check whether the halo of a
read-only field is clean (which it should always be) as the
LFric halo-exchange will raise an exception if it is called
with a read-only field.

Whilst the LFRic infrastructure halo exchange would also
indirectly pick up a readonly field being modified, it would
not be picked up where the error occurred. Therefore adding
checks here is still useful.

:param cursor: position where to add the next initialisation
    statements.
:returns: Updated cursor value.

[docstring: src.psyclone.domain.lfric.lfric_run_time_checks.LFRicRunTimeChecks.initialise (src/psyclone/domain/lfric/lfric_run_time_checks.py, line 233)]
signature: def initialise(self, cursor: int) -> int:

Add runtime checks to make sure that the arguments being passed
from the algorithm layer are consistent with the metadata
specified in the associated kernels. Currently checks are
limited to ensuring that field function spaces are consistent
with the associated kernel function-space metadata.

:param cursor: position where to add the next initialisation
    statements.
:returns: Updated cursor value.
