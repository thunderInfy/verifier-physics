# Docstrings from doc/_ext/apilinks.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc._ext.apilinks (doc/_ext/apilinks.py, line 1)]
signature: module doc._ext.apilinks

This module defines a Sphinx plugin which enables the use of a
':ref_guide:' role within Sphinx documentation. The link targets
are then generated using the 'ref_guide_base' (configuration
variable) as a base. This is set in the 'conf.py' of the documentation
and enables link targets to be configured at build time.

[docstring: doc._ext.apilinks.setup (doc/_ext/apilinks.py, line 19)]
signature: def setup(app):

Sets-up this Sphinx plugin.

:param app: the Sphinx application object.
:type app: :py:class:`sphinx.application.Sphinx`
