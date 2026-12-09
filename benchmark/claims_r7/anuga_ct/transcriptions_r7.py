"""Round 7 anuga COMPUTED-TRANSCRIBED, phase A: our Python transcriptions of the state helpers of anuga's generic
RK2/RK3 step (PREREG_R7.md, compiled-grades entry, items 1(i) and 1(v)).

Each transcription is kept as SOURCE TEXT (so `mutation_harness.mutants` can seed faults in it) and mirrors, statement
by statement, the C code at the record commit; every statement carries the C file:line it mirrors. Argument lists are
`helpers_r7.SIGS` for the three C helpers; the numpy division at generic_domain.py:2415 is named like a helper,
`_py_divide_centroid_values`, with the argument list in `SIGS` below.

Written to run later on exact types: the only literals are the integers 0 and 1 (exact in every number type; on
doubles `1 - t` and `x / 1` give the same IEEE result as the C `1.0 - t`, `x / 1.0`), comparisons are `==` / `<=`
against 0, and there are no float-only calls (no math.*, float(), fma, copysign, hex). A stored integer 0 reads as
+0.0 on doubles, which is what the C `0.0` stores.

This module is pure Python (no numpy, no anuga), so both the repository's interpreter and the anuga wheel venv load it.
"""
from __future__ import annotations

RECORD_COMMIT = "2eb1c9b8731cb3a9999128c81de49762d22be3e0"
C_REL = "anuga/abstract_2d_finite_volumes/quantity_openmp.c"
PYX_REL = "anuga/abstract_2d_finite_volumes/quantity_openmp_ext.pyx"
GD_REL = "anuga/abstract_2d_finite_volumes/generic_domain.py"

D, DP, N_ = "double", "double*", "int64"
SIGS = {
    # the first three equal helpers_r7.SIGS (checked by the tests)
    "_update": [("N", N_), ("timestep", D), ("centroid_values", DP), ("explicit_update", DP),
                ("semi_implicit_update", DP)],
    "_saxpy_centroid_values": [("N", N_), ("a", D), ("b", D), ("centroid_values", DP),
                               ("centroid_backup_values", DP)],
    "_backup_centroid_values": [("N", N_), ("centroid_values", DP), ("centroid_backup_values", DP)],
    # generic_domain.py:2415, `Q.centroid_values[:] = Q.centroid_values / c` (numpy, per quantity, RK3 only)
    "_py_divide_centroid_values": [("N", N_), ("c", D), ("centroid_values", DP)],
}

# What each transcription mirrors (C helper range, or the Python line), and the Cython entry that is its reference.
ORIGIN = {
    "_update": {"source": f"{C_REL}:613-649", "entry": f"{PYX_REL}:38 update (C call at 84; assert err == 0 at 86)"},
    "_saxpy_centroid_values": {"source": f"{C_REL}:596-610",
                               "entry": f"{PYX_REL}:105 saxpy_centroid_values (C call at 119)"},
    "_backup_centroid_values": {"source": f"{C_REL}:581-593",
                                "entry": f"{PYX_REL}:89 backup_centroid_values (C call at 103)"},
    "_py_divide_centroid_values": {"source": f"{GD_REL}:2415",
                                   "entry": f"{GD_REL}:2408 Generic_Domain.saxpy_conserved_quantities (runs 2415)"},
}

SOURCES = {
    "_update": '''def _update(N, timestep, centroid_values, explicit_update, semi_implicit_update):
    err = 0  # quantity_openmp.c:623
    for k in range(N):  # quantity_openmp.c:626
        x = centroid_values[k]  # quantity_openmp.c:630
        semi_implicit_update[k] = 0 if x == 0 else semi_implicit_update[k] / x  # quantity_openmp.c:631
        centroid_values[k] += timestep * explicit_update[k]  # quantity_openmp.c:634
        denominator = 1 - timestep * semi_implicit_update[k]  # quantity_openmp.c:637
        if denominator <= 0:  # quantity_openmp.c:638
            err = -1  # quantity_openmp.c:639 (the OpenMP min-reduction of err, 625, gives -1 too)
        else:
            centroid_values[k] /= denominator  # quantity_openmp.c:641
        semi_implicit_update[k] = 0  # quantity_openmp.c:645
    return err  # quantity_openmp.c:648
''',
    "_saxpy_centroid_values": '''def _saxpy_centroid_values(N, a, b, centroid_values, centroid_backup_values):
    for k in range(N):  # quantity_openmp.c:605
        centroid_values[k] = a * centroid_values[k] + b * centroid_backup_values[k]  # quantity_openmp.c:606
    return 0  # quantity_openmp.c:609
''',
    "_backup_centroid_values": '''def _backup_centroid_values(N, centroid_values, centroid_backup_values):
    for k in range(N):  # quantity_openmp.c:588
        centroid_backup_values[k] = centroid_values[k]  # quantity_openmp.c:589
    return 0  # quantity_openmp.c:592
''',
    "_py_divide_centroid_values": '''def _py_divide_centroid_values(N, c, centroid_values):
    for k in range(N):  # generic_domain.py:2415 (numpy elementwise true division by the scalar c)
        centroid_values[k] = centroid_values[k] / c  # generic_domain.py:2415
    return 0  # (a Python statement has no return value; 0 stands for "no error")
''',
}

HELPERS = list(SOURCES)


def load(name: str, source: str | None = None):
    """The transcription `name` (or a mutant `source` of it) as a plain function."""
    ns: dict = {}
    exec(compile(source or SOURCES[name], f"<transcription {name}>", "exec"), ns)  # noqa: S102 - our own source
    return ns[name]


def cited_lines(name: str) -> list[str]:
    """Every `file:line` cited in the transcription's comments, in order."""
    import re
    return re.findall(r"(?:quantity_openmp\.c|generic_domain\.py):\d+", SOURCES[name])
