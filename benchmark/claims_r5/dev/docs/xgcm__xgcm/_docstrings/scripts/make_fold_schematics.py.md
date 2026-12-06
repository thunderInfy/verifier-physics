# Docstrings from scripts/make_fold_schematics.py (Python; signature line and docstring only, code bodies not shown)

[docstring: scripts.make_fold_schematics (scripts/make_fold_schematics.py, line 1)]
signature: module scripts.make_fold_schematics

Generate the north-fold schematic figures for ``docs/grid_topology.md``.

Two publication-quality figures are written to ``docs/images``:

* ``fold_pivots.png``  -- where the pole sits for each of the four fold
  pivot conventions (center/T, corner/F, U, V).
* ``fold_halo.png``    -- how the fold reconstructs the northern halo row,
  for a scalar (mirror only) and a vector component (mirror + sign flip),
  using the most common ``corner`` (F-point) pivot.

The halo source mapping in ``fold_halo.png`` is not hand-derived: we encode
each interior cell with its flat index and run it through ``xgcm.padding.pad``,
so every arrow shows the exact cell xgcm pulls from.

    python scripts/make_fold_schematics.py

[docstring: scripts.make_fold_schematics._grid_backdrop (scripts/make_fold_schematics.py, line 62)]
signature: def _grid_backdrop(ax, nx, fold_y):

Light staggered-cell backdrop: faces (solid) and centres (dotted).

[docstring: scripts.make_fold_schematics.fig_pivots (scripts/make_fold_schematics.py, line 74)]
signature: def fig_pivots():

2x2 schematic of the four fold pivot conventions.

[docstring: scripts.make_fold_schematics._halo_source (scripts/make_fold_schematics.py, line 185)]
signature: def _halo_source(nx):

Use xgcm to get the exact interior column each halo cell pulls from,
for a center/center scalar under the ``corner`` (F) pivot.

[docstring: scripts.make_fold_schematics.fig_halo (scripts/make_fold_schematics.py, line 201)]
signature: def fig_halo():

Worked example: scalar (mirror) vs vector (mirror + sign flip).
