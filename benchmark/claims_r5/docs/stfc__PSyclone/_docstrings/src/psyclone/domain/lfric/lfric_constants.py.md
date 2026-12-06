# Docstrings from src/psyclone/domain/lfric/lfric_constants.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.psyclone.domain.lfric.lfric_constants (src/psyclone/domain/lfric/lfric_constants.py, line 1)]
signature: module src.psyclone.domain.lfric.lfric_constants

This module provides a class with all LFRic related constants.

[docstring: src.psyclone.domain.lfric.lfric_constants.LFRicConstants (src/psyclone/domain/lfric/lfric_constants.py, line 20)]
signature: class LFRicConstants:

This class stores all LFRic constants. Note that some constants
depend on values in the config file, so this class can only be
used after the config file has been read.
It stores all values in class variables (to avoid re-evaluating them).

[docstring: src.psyclone.domain.lfric.lfric_constants.LFRicConstants.specific_function_space (src/psyclone/domain/lfric/lfric_constants.py, line 531)]
signature: def specific_function_space(name):

Maps from a valid kernel metadata function-space name to one
that exists within the LFRic infrastructure. This is necessary
because meta-data can contain 'generic' names such as 'any_w2' but,
when generating code, we need the name of a specific function space
that is recognised by the LFRic infrastructure.

:param str name: the name of the function space in metadata.

:returns: the name of a specific function space.
:rtype: str

:raises ValueError: if the supplied name is not a valid LFRic                             function-space name.
:raises InternalError: if an unrecognised wildcard function-space                                name is supplied.

[docstring: src.psyclone.domain.lfric.lfric_constants.LFRicConstants.precision_for_type (src/psyclone/domain/lfric/lfric_constants.py, line 569)]
signature: def precision_for_type(self, data_type):

This function returns the precision required for the various
LFRic types.

:param str data_type: the name of the data type.

:returns: the precision as defined in domain.lfric.lfric_types
    (one of R_SOLVER, R_TRAN, R_DEF).
:rtype: :py:class:`psyclone.psyir.symbols.DataSymbol`

:raises InternalError: if an unknown data_type is specified.
