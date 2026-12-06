# Docstrings from doc/_sphinx-ext/pyvista_dirhtml_fix.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc._sphinx-ext.pyvista_dirhtml_fix (doc/_sphinx-ext/pyvista_dirhtml_fix.py, line 1)]
signature: module doc._sphinx-ext.pyvista_dirhtml_fix

Replacement for pyvista.ext.viewer_directive that works under -b dirhtml.

The upstream directive builds the iframe `src` from the .rst source-tree depth
and reuses it as the URL from the rendered HTML page to `_static/viewer.html`.
That assumption only holds for the default `html` builder; `dirhtml` writes
each page as `<page>/index.html`, which is one level deeper, so the iframe URL
ends up too shallow and the viewer 404s. We override the directive and let
Sphinx's own URI machinery compute the path.
