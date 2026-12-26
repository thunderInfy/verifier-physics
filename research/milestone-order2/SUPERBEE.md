# PyClaw 5.15.0's Python superbee is not superbee (fixed upstream)

2026-12-24. Read from the public repositories on that date.

**Update, 2026-12-26: fixed on PyClaw's master branch.** Pull request 796, "Fix the Python superbee limiter"
(https://github.com/clawpack/pyclaw/pull/796), was opened on 2026-12-25 and merged on 2026-12-26 (merge 44d7b93).
`superbee_limiter` now sets `b[0,:] = 2`, so it computes max(0, min(1, 2r), min(2, r)), the textbook superbee. The pull
request adds two regression tests: the limiter against the formula, and the Python kernel against the Fortran kernel on
1D advection. Its text reports a largest difference of 0.018 between the kernels before the change and exact agreement
after it. We read this and did not run it.

What this note and `EXACT_LIMIT.md` call "PyClaw's Python superbee" (`superbeePy` in Lean) is the 5.15.0 code. We did not
check which other releases have the old lines, or whether a release with the fix is out. The exact limit of our step with
the textbook formula is also 3/4 (Lean: `superbee_range_iff`, `superbee_tv_iff`, and with the entropy fix
`superbee_fix_range_iff`, `superbee_fix_tv_iff`). Those theorems are about our formula for the step. We have not
transcribed or run master's file.

`superbee_limiter` in PyClaw 5.15.0 (`src/pyclaw/limiters/tvd.py`, vendored here under
`physverify/solvers/vendor/clawpack/pyclaw/limiters/`, lines 155-170) returns max(0, min(1, 2r)). Superbee is
max(0, min(1, 2r), min(2, r)). The two agree for r <= 1 and differ for r > 1, where the code gives 1 and superbee
gives min(2, r).

The lines:

    b = np.zeros((2,len(r)))          # l.160: b[0,:] is 0
    b[1,:] = r                        # l.165
    c[2,:] = np.minimum(b[0], b[1])   # l.168: min(0, r), never positive

`b[0,:]` would have to be 2 for l.168 to be min(2, r).

**Data where they differ** (EXACT CHECK; `superbee_difference` in `exact_limit.py`). dt/dx = 1/4, entropy fix off,
limiter 2, cells 0, 0, 2, 3, 3, 0, 0. Between the cells 2 and 3 the ratio is r = 2.

| | cells after one step |
|---|---|
| PyClaw's Python kernel | 0, 0, 177/128, 319/128, 3, 9/8, 0 |
| textbook superbee | 0, 0, 81/64, 167/64, 3, 9/8, 0 |

`tests/test_order2_exact_limit.py` runs the vendored code on these cells and gets the first line.

**Is the vendored file upstream's?** Its sha256 is the one pinned in `PINS.json` for the 5.15.0 file, and
`PINS.json` records that the upstream tag serves the same bytes (checked 2026-12-16).

**Current upstream.** Master has the textbook formula since pull request 796 (merged 2026-12-26, see the update above);
on 2026-12-24 its `tvd.py` still had the old lines.

**Was there an open issue?** We found none on 2026-12-24. Searching clawpack/pyclaw for "superbee" gave 0 issues and 0 pull
requests. Over the whole clawpack organisation GitHub returned one closed pull request (geoclaw 291, on shallow-water
Riemann solvers). An issue that does not use the word would have been missed. Pull request 796 has since settled it.

**The Fortran kernel is right.** `src/pyclaw/classic/philim.f90` (master), case 2:
`philim = dmax1(0.d0, dmin1(1.d0, 2.d0*r), dmin1(2.d0, r))`. `philim.f90` in clawpack/classic has the same formula.
We read these files and did not run them.

**Examples.** No PyClaw example is vendored here. Upstream (master), we read the 14 example scripts for one space
dimension; none selects superbee. Those that set a limiter use minmod, van Leer or MC. We did not read the examples in
two and three dimensions, or the notebooks.

## Who is affected

- **Affected:** in PyClaw 5.15.0, and in any other version with those lines (we did not check which), runs with
  `solver.kernel_language = 'Python'`, order 2, and limiter 2 (`tvd.superbee`). They are in one space
  dimension, since the classic solver has no Python kernel in 2D or 3D. They get a valid limiter that sharpens
  less than superbee. It stays in the class of `EXACT_LIMIT.md`, so it is range-preserving and TVD for Burgers up to
  dt/dx max|u| = 3/4, like superbee.
- **Not affected:** PyClaw's master branch from 44d7b93 on; the Fortran kernel, which is PyClaw's default;
  and every other limiter in the Python kernel, including the default minmod. We checked limiters 1, 3 and 4 against their formulas, and not limiters 5 and up.
- **This repo:** our order-2 rows accept minmod, MC and no limiter only; a setup with limiter 2 is refused, so no
  verdict here depends on it.
