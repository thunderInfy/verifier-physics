# Docstrings from src/psyclone/domain/lfric/transformations/lfric_extract_trans.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.psyclone.domain.lfric.transformations.lfric_extract_trans (src/psyclone/domain/lfric/transformations/lfric_extract_trans.py, line 1)]
signature: module src.psyclone.domain.lfric.transformations.lfric_extract_trans

This module contains the LFRic-specific implementation of the ExtractTrans
transformation.

[docstring: src.psyclone.domain.lfric.transformations.lfric_extract_trans.LFRicExtractTrans (src/psyclone/domain/lfric/transformations/lfric_extract_trans.py, line 21)]
signature: class LFRicExtractTrans(ExtractTrans):

LFRic API application of ExtractTrans transformation
to extract code into a stand-alone program.

[docstring: src.psyclone.domain.lfric.transformations.lfric_extract_trans.LFRicExtractTrans.validate (src/psyclone/domain/lfric/transformations/lfric_extract_trans.py, line 30)]
signature: def validate(self, node_list: list[Node], options: dict[str, Any] | None=None, **kwargs: Any) -> None:

Perform LFRic API specific validation checks before applying
the transformation.

:param node_list: the list of Node(s) we are checking.
:param options: a dictionary with options for transformations.

:raises TransformationError: if transformation is applied to a Loop
    over cells in a colour without its parent Loop over colours.

[docstring: src.psyclone.domain.lfric.transformations.lfric_extract_trans.LFRicExtractTrans.apply (src/psyclone/domain/lfric/transformations/lfric_extract_trans.py, line 61)]
signature: def apply(self, nodes: Node | list[Node], options: dict[str, Any] | None=None, create_driver: bool=False, **kwargs: Any) -> None:

Apply this transformation to a subset of the nodes within a
schedule - i.e. enclose the specified Nodes in the schedule within
a single PSyData region. It first uses the CallTreeUtils to determine
input- and output-parameters. If requested, it will then call
the LFRicDriverCreator to write the stand-alone driver program.
Then it will call apply of the base class.

:param nodes: can be a single node or a list of nodes.
:param options: a dictionary with options for transformations.
:param create_driver: whether or not to create a
    driver program at code-generation time. If set, the driver will
    be created in the current working directory with the name
    "driver-MODULE-REGION.f90" where MODULE and REGION will be the
    corresponding values for this region. Defaults to False.
