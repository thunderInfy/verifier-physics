# Docstrings from src/psyclone/domain/gocean/transformations/gocean_extract_trans.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.psyclone.domain.gocean.transformations.gocean_extract_trans (src/psyclone/domain/gocean/transformations/gocean_extract_trans.py, line 1)]
signature: module src.psyclone.domain.gocean.transformations.gocean_extract_trans

This module contains the GOcean-specific extract transformation.

[docstring: src.psyclone.domain.gocean.transformations.gocean_extract_trans.GOceanExtractTrans (src/psyclone/domain/gocean/transformations/gocean_extract_trans.py, line 22)]
signature: class GOceanExtractTrans(ExtractTrans):

GOcean API application of ExtractTrans transformation
to extract code into a stand-alone program. For example:

>>> from psyclone.tests.utilities import get_psylayer_schedule
>>> filename = "eg1/shallow_alg.f90"
>>> schedule = get_psylayer_schedule(filename, "gocean-examples")
>>>
>>> from psyclone.domain.gocean.transformations import GOceanExtractTrans
>>> etrans = GOceanExtractTrans()
>>>
>>> # Apply GOceanExtractTrans transformation to selected Nodes
>>> etrans.apply(schedule.children[0])

[docstring: src.psyclone.domain.gocean.transformations.gocean_extract_trans.GOceanExtractTrans.validate (src/psyclone/domain/gocean/transformations/gocean_extract_trans.py, line 39)]
signature: def validate(self, node_list: list[Node], options: dict[str, Any] | None=None, **kwargs: Any) -> None:

Perform GOcean API specific validation checks before applying
the transformation.

:param node_list: the list of Node(s) we are checking.
:param options: a dictionary with options for transformations.

:raises TransformationError: if transformation is applied to an
    inner Loop without its parent outer Loop.

[docstring: src.psyclone.domain.gocean.transformations.gocean_extract_trans.GOceanExtractTrans.apply (src/psyclone/domain/gocean/transformations/gocean_extract_trans.py, line 69)]
signature: def apply(self, nodes: Node | list[Node], options: dict[str, Any] | None=None, create_driver: bool=False, **kwargs: Any) -> None:

Apply this transformation to a subset of the nodes within a
schedule - i.e. enclose the specified Nodes in the schedule within
a single PSyData region. Note that this implementation just calls
the base class, it is only added here to provide the documentation
for this function, since it accepts different options
to the base class (e.g. create_driver, which is passed to the
ExtractNode instance that will be inserted.).

:param nodes: can be a single node or a list of nodes.
:param options: a dictionary with options for transformations.
:param create_driver: whether or not to create a
    driver program at code-generation time. If set, the driver will
    be created in the current working directory with the name
    "driver-MODULE-REGION.f90" where MODULE and REGION will be the
    corresponding values for this region. Defaults to False.
