# Docstrings from deploy/scripts/aphros/plot.py (Python; signature line and docstring only, code bodies not shown)

[docstring: deploy.scripts.aphros.plot.ReplaceFilename (deploy/scripts/aphros/plot.py, line 1450)]
signature: def ReplaceFilename(paths, pattern, keep_dir=True):

Replaces filename by pattern with step index substitution.
paths: `list(str)`
    Paths.
pattern: `str`
    Pattern containing a single `{}` to be replaced by step index.

Example:
>>> ReplaceFilename(["dir/vf_0001.xmf"], "sm_{}.vtk")
>>> ["dir/sm_0001.vtk"]
