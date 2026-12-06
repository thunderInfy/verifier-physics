# Docstrings from deploy/scripts/paratools/paratools.py (Python; signature line and docstring only, code bodies not shown)

[docstring: deploy.scripts.paratools.paratools.ReplaceFilename (deploy/scripts/paratools/paratools.py, line 25)]
signature: def ReplaceFilename(paths, pattern, keep_dir=True):

Replaces filename by pattern with step index substitution.
paths: `list(str)`
    Paths.
pattern: `str`
    Pattern containing a single `{}` to be replaced by step index.

Example:
>>> ReplaceFilename(["dir/vf_0001.xmf"], "sm_{}.vtk")
>>> ["dir/sm_0001.vtk"]

[docstring: deploy.scripts.paratools.paratools.ApplyForceTime (deploy/scripts/paratools/paratools.py, line 53)]
signature: def ApplyForceTime(sources):

Applies ForceTime filter to sources.
Returns new sources and arrays with original time values.

[docstring: deploy.scripts.paratools.paratools.SetTimeStep (deploy/scripts/paratools/paratools.py, line 63)]
signature: def SetTimeStep(index, sources_ft, timearrays):

Sets sources to time step given by index.

[docstring: deploy.scripts.paratools.paratools.GetBoundingBox (deploy/scripts/paratools/paratools.py, line 88)]
signature: def GetBoundingBox(o):

Returns bounding box of object o.
[x0, y0, z0], [x1, y1, z1]
