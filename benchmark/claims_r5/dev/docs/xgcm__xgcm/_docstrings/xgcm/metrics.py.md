# Docstrings from xgcm/metrics.py (Python; signature line and docstring only, code bodies not shown)

[docstring: xgcm.metrics.iterate_axis_combinations (xgcm/metrics.py, line 4)]
signature: def iterate_axis_combinations(items):

A function to find the right combination of metrics


Parameters
----------
items : list
    List of axes needed for calculations to be performed on data array

Yields
-------
items_set : frozenset
    Frozen set of axes for initial double checking with metric dimensions
