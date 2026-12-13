# Proofs for the workshop paper

`main.tex` inputs `rusanov_prop.tex` in its preamble: Section 3 prints the setting, the proposition and the
simplest counterexample (`\RusanovSetting`, `\RusanovProposition`, `\RusanovExample`). The public supplement (`papers/workshop-exact-checker-supplement/`, section B)
inputs a copy of this file, kept identical by `../sync_numbers.py` and its test, and prints the lemma, the proof and
the remark (`\RusanovProof`).

## Rusanov's scheme: the sharp CFL bound 1/3

- `rusanov_prop.tex`: the single source, four macros (amsmath/amssymb only, no amsthm) with the proposition
  (monotone on the CFL box for c <= 1/3 and every lambda; for every c > 1/3 and every lambda an ordered
  pair in the box with H decreasing), a lemma for piecewise-polynomial functions with closed pieces, the
  proof, the simplest counterexample at CFL 1, and a remark on kinks. About one page at 11pt, A4, 2.5 cm.
- `rusanov_check.py`: exact checks (`uv run python papers/workshop-exact-checker/proofs/rusanov_check.py`,
  ~1 min). sympy is not a project dependency; the script re-runs itself under `uv run --with sympy` if
  it is missing. Exits non-zero on the first failed check.

### Checked by the script (tags as in the .tex)

| tag | what |
|-----|------|
| S1 | `lambda^2 F(uL,uR) = Ft(lambda uL, lambda uR)` and `lambda H(u) = G(lambda u)`, exactly, on a rational grid for 4 values of lambda |
| S2 | the expanded form of `G` as a polynomial identity (the two maxima as free symbols) |
| S3 | on each of the 32 closed cells (signs of x, y, z; order of \|x\| vs \|y\| and \|y\| vs \|z\|) the partials of the cell polynomial (the derivatives of that branch, one-sided at ties), in A=\|x\|, B=\|y\|, C=\|z\|, minimised over each cell polytope (exact vertex enumeration); the minimum over all cells is 0 for d/dx and d/dz, and -3c for dG/dy - 1, i.e. dG/dy >= 1 - 3c, attained (by the branch y >= \|x\|, \|z\| at (-c, c, -c)) |
| S4 | the family: c - a = (c - 1/3)/2, H(after) - H(before) = -(c - 1/3)^2 symbolically; and from the definition of H (no G) at 7 rational c |
| S5 | H(0, 1/2, 0) = 1/4 > H(0, 1, 0) = 0 at lambda = 1 |
| S6 | brute force from the definition of H (no G, no cells): on a 25^3 rational grid of the box, no decreasing step at c = 1/3 for lambda in {1, 2, 1/3}; decreasing steps at c = 1/3 + 1/100, 1/2, 1 (lambda in {1, 2}) |

S6 note: at c = 103/300 the uniform 25-point grid finds no decreasing step for either tested lambda; the grid with
the family's points +-a added finds 6 for each. The grids are tests, not proofs, and say nothing about where else
decreasing steps lie.

### Checked by hand only

- The Lemma (mean value theorem on each closed piece, then chaining through breakpoints).
- Reduction to one coordinate at a time (the box is a product of intervals); at c = 1/3 Lean also proves it
  (`SignCover.monotoneOn3_of_axes`, below).
- **Covering**: for each coordinate with the other two fixed, the kink points {0, +-r} cut [-c, c] into
  finitely many closed intervals on which the sign of t and each comparison \|t\| vs r are fixed, so G is
  one polynomial on each and these intervals cover [-c, c]. The checker (and S3) bound partials cell by
  cell; that per-cell bounds give monotonicity across kinks is this hand argument plus the Lemma.
  Since 2026-12-12 Lean checks part of this at c = 1/3 (benchmark/sign_cover/, tools/sign_cover.py): one
  theorem per sign cell and one whole-domain theorem saying that every point of the CFL box (every lambda > 0)
  lies on some cell, where H equals that cell's polynomial and the expressions Python computed as its partials
  are >= 0. Theorem `u7_monotone3` (standard axioms only) then proves, for every lambda > 0, that H is
  monotone in the componentwise order on the box B_{lambda,1/3} (`MonotoneOn3`, lean/PhysVerify/Scheme.lean):
  generic gluing lemmas join the cell facts along each axis (`SignCover.monotoneOn_of_cells`; there a ring
  identity checks each partial Python supplied against Lean's derivative of the cell polynomial in Horner form,
  `SignCover.hasDerivAt_horner`), and `SignCover.monotoneOn3_of_axes` joins the three axes. Still by hand:
  c < 1/3 (a smaller box) and the scaling in part (ii).
- The short inequality chains for each partial in the .tex (S3 confirms the resulting bounds on every
  cell independently, so an error in a chain would not hide a false bound).
- G continuous (composition of continuous maps); only used to say G agrees with each cell polynomial on
  the closed interval.

### Not proven / open

Nothing in the proposition is left unproven; part (ii) holds for every fixed lambda > 0 (by the scaling).
Not addressed: monotonicity under other readings of "CFL <= 1" (e.g. a global wave speed taken over the whole
grid instead of the local max(\|uL\|, \|uR\|)).

### Literature

We found no source that states the constant 1/3 for the local-speed (Rusanov) flux. The search (December 2026)
was narrow: the lecture notes by Mishra, Fjordholm and Abgrall (MAT4301 PDF, University of Oslo, autumn 2023
course page) say in Sec. 4.4.4 (p. 50) that the Rusanov scheme is monotone, "The proof follows as above", with no
constant; Sec. 4.5.1 (p. 51) lists it among three-point monotone schemes "under a CFL condition like (4.10)", and
(4.10) is max_j |f'(U_j)| dt/dx <= 1/2, where part (ii) gives a decreasing pair. The paper's published-claims
section (benchmark/published/, claim MFA-10) reads the p. 50 sentence under (4.10), our reading. Textbooks are
being examined separately; the paper claims nothing about them, and no novelty.
