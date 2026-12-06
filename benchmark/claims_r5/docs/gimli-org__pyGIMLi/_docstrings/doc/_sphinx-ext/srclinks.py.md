# Docstrings from doc/_sphinx-ext/srclinks.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc._sphinx-ext.srclinks (doc/_sphinx-ext/srclinks.py, line 1)]
signature: module doc._sphinx-ext.srclinks

Sphinx extension to add ReadTheDocs-style "Edit on GitHub" links to the
sidebar.

Loosely based on https://github.com/astropy/astropy/pull/347

| https://gist.github.com/westurner/d89c1ea1af05c5c514f9
| Src: https://gist.github.com/d89c1ea1af05c5c514f9.git

[docstring: doc._sphinx-ext.srclinks.Context.__init__ (doc/_sphinx-ext/srclinks.py, line 45)]
signature: def __init__(self, app=None, pagename=None, templatename=None, context=None, doctree=None, path=None, project=None):

Create a new Context from
urlstr and/or more specifically, project

[docstring: doc._sphinx-ext.srclinks.Context.get_url (doc/_sphinx-ext/srclinks.py, line 130)]
signature: def get_url(self, view=None, path=None, conf=None, tmpl=None, rev=None):

This is the general pattern of both bitbucket and github,
with ``s/(blame|annotate)/annotate/`` and ``s/(blob|src)/src/``
e.g. for testing.

subclasses can/should generate an ``https://url`` ::

    [code block removed]

[docstring: doc._sphinx-ext.srclinks.Context.get_page_action_urls (doc/_sphinx-ext/srclinks.py, line 214)]
signature: def get_page_action_urls(self, app=None, path=None):

Subclases can/should override this method

[docstring: doc._sphinx-ext.srclinks.html_page_context (doc/_sphinx-ext/srclinks.py, line 347)]
signature: def html_page_context(app=None, pagename=None, templatename=None, context=None, doctree=None, urlstr=None):

Sphinx HTML page context
