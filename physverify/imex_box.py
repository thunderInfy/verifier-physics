"""IMEX (additive Runge-Kutta) order of a PRINTED pair under box semantics: reading (a) of the IMEX stage 2 entry.

THE QUESTION. A pair (A_E, b_E) explicit, (A_I, b_I) harvested from code is printed to some number of decimal
digits. Reading (a) of benchmark/prereg/20261209T105719Z-imex-stage2.md (d) asks whether SOME exact pair within
its printed half-ulp box has IMEX order p on the coloured trees. Entries follow rk_box's typed-entry convention
(rk_box.entry): a decimal literal with d digits after the point is the closed interval of half-width 5*10^-(d+1)
around its exact decimal value; an integer or a fraction "a/b" (or an int / Fraction) is exact; a binary float is
refused. Every printed decimal entry is its own box variable, even when two entries print the same digits.

STRUCTURE. On and above the diagonal of A_E every entry must read as 0 (A_E strictly lower triangular, as
irk_imex.imex_order requires; anything else is refused) and is an exact structural zero, whether printed "0" or
"0.000". On and above the diagonal of A_I a printed zero ("0", "0.000") is an exact structural zero (rk_box's rule
for implicit tables); any other entry there is read like every other entry. Below the diagonal and in b_E, b_I a
printed "0.000" is a box entry. Box variables are numbered A_E row-major (below the diagonal), then b_E, then A_I
row-major (all of it), then b_I; this order fixes the witness tie order (rk_box) and so points_tried.

THE CONDITIONS. One per coloured tree of irk_imex.coloured_trees(p) (2, 4, 14 trees up to p = 1, 2, 3): the
residual sum_i b^{col(root)}_i Phi_i(t) - 1/gamma(t), Phi_i(leaf) = 1, a child of colour C contributing
sum_j A^C_ij Phi_j(child), expanded as a polynomial with rational coefficients in the box variables. This is the
AUTONOMOUS form, the default of irk_imex.imex_order (check_c=False): no row-sum condition c_E = c_I, no given c,
and nothing else is added. Order p > IMEX_MAX_ORDER = 3 (the stage-1 cap) is refused.

n AND m (top-level integers of every certificate and of the returned dict):
  n = the number of box variables, i.e. the decimal entries of A_E, b_E, A_I, b_I that are not structural zeros
      (exact entries, integers and fractions, are not variables);
  m = the number of coloured-tree conditions whose EXPANDED polynomial still contains a box variable. A condition
      that holds identically, involves only exact entries, or whose box variables cancel in the expansion is
      checked exactly (it is a number) and is NOT counted in m; a nonzero one is a box-wide REFUTED.
  benchmark/imex_s2/NM_CONVENTION.md sets this rule beside the predictions entry's (c) convention.

THE VERDICTS (rk_box's semantics, its search reused unchanged: rk_box.Problem / rk_box._Search):
* route "box_wide", REFUTED: some condition's enclosure over the WHOLE printed box (natural, then mean-value form)
  excludes 0. Never a refutation from a sub-box or a point.
* route "exact": n = 0 (every entry exact; the pair is a point): the verdict is irk_imex.imex_order's on the same
  pair (check_c=False), cross-checked against our own constant conditions. Or n > 0 with m = 0: every condition is a
  number, each holds exactly, so every pair in the printed box has order p.
* route "exact_witness" (a1), VERIFIED: rk_box's exact-witness search (the simplest rationals of each half-ulp
  box, then the written decimal, points in order of increasing rank sum); at the witness every condition is 0
  exactly.
* route "krawczyk" (a2), VERIFIED: rk_box's LP start, Gauss-Newton, free sets of complete pivoting and Krawczyk
  test: uniqueness is certified only in the free entries' sub-box X, the other n - m box entries fixed at the
  Newton point's values (inside their boxes); the system is square (m free entries for the m conditions) and holds
  every condition that involves a box entry (all equalities of the claim in one system).
* UNKNOWN otherwise, with the reason; with n < m and no witness the reason says "fewer decimal entries (n) than
  conditions that involve them (m): no square system" (rk_box's words).
A VERIFIED never says the decimal pair has the property: the texts are, for (a2), the entry's (d)(a2) sentence
verbatim, "an exact order-p tableau x* in the box, the root certified unique in sub-box X with the listed entries
fixed at the listed values, has the property", and for (a1) the same with the exact witness in place of the root.

THE RE-CHECK. Every VERIFIED and REFUTED, and the n and m of every verdict that counted them, are re-derived by
physverify/imex_box_recheck.py, which shares no code with this module or rk_box.py (its own coloured trees by
grafting, its own polynomial expansion for n, m and the exact checks, rk_box_recheck's interval forward-mode
arithmetic for enclosures and the Krawczyk image). A failure there is UNKNOWN('certificate failed re-check: ...').

LIMITS (policy limits, not claims about any input; a hit is UNKNOWN('limit: ...') with n and m counted):
  IMEX_MAX_STAGES = 8 stages per side (rk_box.MAX_STAGES and irk.MAX_STAGES; NOT rk_box.MAX_STAGES_IMPLICIT = 4,
      which bounds the Leibniz determinant of the R(inf) row, and no determinant is formed here);
  IMEX_MAX_SECONDS = 60 s of wall time per verdict;
  IMEX_MAX_WITNESS_POINTS = 512 is rk_box's MAX_WITNESS_POINTS: the reused witness search reads rk_box's constant,
      so this name records the value in force (checked at import) rather than sets it (rk_box.py is unchanged);
  IMEX_MAX_FREE_SETS = 4: the first 4 of rk_box's free sets (its list holds up to 20) are tried.
  And one search change against rk_box: Gauss-Newton starts at the printed values (u = 0, so the first point is the
  least 2-norm change) instead of rk_box's LP start (least max-norm change, exact simplex). Both are search only
  (nothing certified rests on the point). Why: on stage-1-sized pairs the exact simplex took 16 s of a 5-stage
  order-3 verdict, and each Krawczyk attempt on a 20 x 20 system 1-3 s. Cost: rk_box's LP-based UNKNOWN ("the
  conditions linearized at the printed values need max |u| > 1") does not occur here; such a box ends in "the
  least-change point leaves the box" or a failed Krawczyk test instead, UNKNOWN either way.
  Measured on the 2-CPU VM (tests/test_imex_box.py): non-degenerate synthetic order-2 pairs of 4..8 stages
  (24..80 box entries) certify on the first free set in under 1 s; the slow path, a 6-stage order-3 pair with
  42 box entries whose system is singular (every free set fails), ends in about 16 s.
  A NOTE ON REGULARITY (not a limit, a property of the conditions): n >= m is necessary for (a2), not sufficient.
  The coloured conditions can be dependent at the exact pair: with c_E = c_I the order-3 coupling conditions are
  (ARS443's exact Jacobian has rank 14 of 20), and with b_E = b_I and c_E = c_I already order 2 is (E[E] - E[I] -
  I[E] + I[I] is stationary there). Then no square regular system exists and (a2) is UNKNOWN; only (a1) decides.
"""

from __future__ import annotations

import time
from fractions import Fraction

from . import irk_imex, rk_box
from .rk_box import Unsupported, _ivstr, _padd, _pconst, _pmul, _pvars, _shown, _widths
from .schemes.checks import REFUTED, UNKNOWN, VERIFIED

IMEX_MAX_ORDER = irk_imex.IMEX_MAX_ORDER     # 3: the stage-1 cap of IMEX order conditions
IMEX_MAX_STAGES = 8                          # stages per side
IMEX_MAX_SECONDS = 60.0                      # wall time of one verdict
IMEX_MAX_WITNESS_POINTS = 512                # = rk_box.MAX_WITNESS_POINTS (the reused search reads rk_box's)
IMEX_MAX_FREE_SETS = 4                       # free sets tried (the first 4 of rk_box's list)
assert IMEX_MAX_WITNESS_POINTS == rk_box.MAX_WITNESS_POINTS and IMEX_MAX_FREE_SETS <= rk_box.MAX_FREE_SETS

C_CONVENTION = ("autonomous form, as irk_imex.imex_order(check_c=False): coloured-tree conditions only; "
                "no c_E = c_I row-sum condition and no given c")
ROUTE_BOX = {"exact": "printed", "box_wide": "printed", "exact_witness": "witness", "krawczyk": "krawczyk_X"}


class ImexProblem(rk_box.Problem):
    """rk_box.Problem's interface (names, center, half, conditions) for an IMEX pair: the box variables of
    A_E, b_E, A_I, b_I and one condition per coloured tree. Raises Unsupported on a malformed pair."""

    def __init__(self, AE, bE, AI, bI, p: int):
        self.p = p
        self.names, self.center, self.half = [], [], []
        self.extra, self.assumptions = [], []
        self.implicit, self.claim_extra, self.detA = False, None, None
        self.form = "imex"
        if not isinstance(bE, list) or not isinstance(bI, list) or not isinstance(AE, list) \
                or not isinstance(AI, list):
            raise Unsupported("an IMEX pair: A_E, A_I (s rows of s) and b_E, b_I (s entries) as lists")
        s = len(bE)
        if s < 1 or len(bI) != s:
            raise Unsupported(f"b_E has {s} entries and b_I {len(bI)}: both need the same s >= 1")
        for nm, A in (("A_E", AE), ("A_I", AI)):
            if len(A) != s or any(not isinstance(r, list) or len(r) != s for r in A):
                raise Unsupported(f"{nm} must be {s} x {s}")
        self.s = s
        upper = [(i + 1, j + 1) for i in range(s) for j in range(i, s) if rk_box.entry(AE[i][j])[0] != 0]
        if upper:
            raise Unsupported(f"A_E is not strictly lower triangular (nonzero at {upper})")
        zI = [[j >= i and rk_box.entry(AI[i][j])[0] == 0 for j in range(s)] for i in range(s)]
        for nm, A, z in (("A_E", AE, [[j >= i for j in range(s)] for i in range(s)]), ("A_I", AI, zI)):
            self.assumptions += [{"entry": f"{nm}[{i + 1}][{j + 1}]", "printed": str(A[i][j]), "value": "0"}
                                 for i in range(s) for j in range(i, s)
                                 if z[i][j] and rk_box.entry(A[i][j])[1] != 0]
        AEp = [[{} if j >= i else self._poly(f"A_E[{i + 1}][{j + 1}]", AE[i][j]) for j in range(s)]
               for i in range(s)]
        bEp = [self._poly(f"b_E[{i + 1}]", x) for i, x in enumerate(bE)]
        AIp = [[{} if zI[i][j] else self._poly(f"A_I[{i + 1}][{j + 1}]", AI[i][j]) for j in range(s)]
               for i in range(s)]
        bIp = [self._poly(f"b_I[{i + 1}]", x) for i, x in enumerate(bI)]
        self.tabs = {"E": (AEp, bEp), "I": (AIp, bIp)}
        self.A, self.b = AIp, bIp
        if isinstance(p, int) and not isinstance(p, bool) and 1 <= p <= IMEX_MAX_ORDER:
            self.conditions = self._coloured_conditions()
        else:
            self.conditions = None          # n is counted; the order is refused by the caller

    def _coloured_conditions(self):
        s, phi, rows = self.s, {}, {}

        def row(col, i, label):
            key = (col, i, label)
            if key not in rows:
                acc, A, w = {}, self.tabs[col][0], weights(label)
                for j in range(s):
                    if A[i][j]:
                        acc = _padd(acc, _pmul(A[i][j], w[j]))
                rows[key] = acc
            return rows[key]

        def weights(label):
            if label not in phi:
                vec = [_pconst(1)] * s
                for ch in irk_imex._cchildren(label):
                    vec = [_pmul(vec[i], row(ch[0], i, ch)) for i in range(s)]
                phi[label] = vec
            return phi[label]

        out = []
        for label, _n, gamma in irk_imex.coloured_trees(self.p):
            w, b = weights(label), self.tabs[label[0]][1]
            g = _pconst(Fraction(-1, gamma))
            for i in range(s):
                g = _padd(g, _pmul(b[i], w[i]))
            out.append((label, g, Fraction(1, gamma)))
        return out

    def m(self) -> int:
        """Conditions whose expanded polynomial contains a box variable."""
        return sum(1 for _lab, g, _r in self.conditions if _pvars(g))


class _ImexSearch(rk_box._Search):
    """rk_box's search with this module's limits: the wall time named in the reason, at most IMEX_MAX_FREE_SETS
    free sets, and Gauss-Newton started at the printed values (no LP start; module docstring, LIMITS)."""

    def __init__(self, prob, deadline, seconds):
        super().__init__(prob, deadline)
        self.seconds = seconds

    def tick(self, what):
        if time.monotonic() > self.deadline:
            raise rk_box._Limit(f"limit: more than {self.seconds} s ({what}; physverify/imex_box.py "
                                "IMEX_MAX_SECONDS)")

    def lp_start(self, rows):
        return None, None               # rk_box.newton_point then starts at u = 0, the printed values

    def free_sets(self, rows, x):
        return super().free_sets(rows, x)[:IMEX_MAX_FREE_SETS]


def _claim(p) -> str:
    return f"IMEX order {p} on the coloured trees (autonomous form)"


def text(verdict: str, route: str | None, p: int, cert: dict | None, reason: str | None = None) -> str:
    """The printed sentence, generated from the verdict, its route and certificate (never 'the decimal pair')."""
    if verdict == VERIFIED:
        if route == "exact":
            if cert["n"] == 0:
                return f"VERIFIED: this pair has {_claim(p)}"
            return (f"VERIFIED: every pair in the box has {_claim(p)} (no condition involves a box entry; each "
                    "holds exactly)")
        if route == "exact_witness":
            return (f"VERIFIED: an exact order-{p} tableau x* in the box, the exact witness (simplest rationals of "
                    f"the half-ulp boxes; witness: {_shown(cert['search'])}), has the property ({_claim(p)})")
        S = cert["search"]
        return (f"VERIFIED: an exact order-{p} tableau x* in the box, the root certified unique in sub-box X with "
                f"the listed entries fixed at the listed values, has the property ({_claim(p)}; X: sub-box of "
                f"{', '.join(S['free'])}; listed fixed entries: {len(S['fixed'])}, the certificate's 'fixed')")
    if verdict == REFUTED:
        if route == "exact":
            return f"REFUTED: this pair does not have {_claim(p)} (coloured tree {cert['failing']} fails)"
        return (f"REFUTED: no pair in the box has {_claim(p)} (coloured tree {cert['search']['condition']} "
                f"excluded over the box; box per entry: {_widths(cert['printed_box'])})")
    return f"UNKNOWN: {reason}"


def imex_order_box(AE, bE, AI, bI, p: int, *, free_sets: list | None = None, seconds: float | None = None,
                   witness: bool = True) -> dict:
    """The verdict on "a pair in the printed box of (A_E, b_E, A_I, b_I) has IMEX order p" (reading (a); module
    docstring). Never raises on an input: a malformed one is UNKNOWN with "refused": True. Returns {"claim",
    "verdict", "text", "reason", "route", "n", "m", "refused", "certificate", "witness_search", "seconds"};
    n and m are integers whenever the input got as far as counting them (None before). free_sets, seconds and
    witness are rk_box.order's (free-set names such as "A_I[2][2]", "b_E[1]")."""
    from . import imex_box_recheck
    t0 = time.monotonic()
    limit = IMEX_MAX_SECONDS if seconds is None else seconds
    out = {"claim": "imex_order_box", "p": p, "route": None, "n": None, "m": None, "refused": False,
           "certificate": None, "witness_search": None}
    cert: dict = {}

    def done(verdict, route=None, reason=None, refused=False):
        if cert:
            cert.update(route=route, box=ROUTE_BOX.get(route))
            ok, why = imex_box_recheck.recheck({"verdict": verdict, "certificate": cert})
            if not ok:
                verdict, reason, route = UNKNOWN, f"certificate failed re-check: {why}", None
                cert.update(route=None, box=None)
        out.update(verdict=verdict, route=route, reason=reason, refused=refused,
                   certificate=cert or None, n=cert.get("n"), m=cert.get("m"),
                   text=text(verdict, route, p, cert, reason), seconds=time.monotonic() - t0)
        return out

    try:
        prob = ImexProblem(AE, bE, AI, bI, p)
    except Unsupported as e:
        return done(UNKNOWN, reason=f"refused: {e}", refused=True)
    n = len(prob.names)
    cert.update(kind="imex_order_box", p=p, input={"A_E": AE, "b_E": bE, "A_I": AI, "b_I": bI}, n=n, m=None,
                route=None, box=None, c_convention=C_CONVENTION, assumptions=prob.assumptions,
                printed_box={nm: _ivstr(iv) for nm, iv in zip(prob.names, prob.box())})
    if prob.conditions is None:
        return done(UNKNOWN, reason=f"refused: order {p!r}: IMEX order is decided for 1..{IMEX_MAX_ORDER} (the "
                                    f"stage-1 cap IMEX_MAX_ORDER = {IMEX_MAX_ORDER}); m not counted", refused=True)
    m = prob.m()
    cert.update(m=m, conditions_exact=[lab for lab, g, _ in prob.conditions if not _pvars(g)])
    if prob.s > IMEX_MAX_STAGES:
        return done(UNKNOWN, reason=f"limit: {prob.s} stages per side (physverify/imex_box.py IMEX_MAX_STAGES = "
                                    f"{IMEX_MAX_STAGES}); n = {n}, m = {m}")

    if n == 0:
        # the pair is a point: stage 1's exact decision, cross-checked against our constant conditions
        ex = irk_imex.imex_order(*[_exact_text(x) for x in (AE, bE, AI, bI)], p)
        ours = [lab for lab, g, _ in prob.conditions if g]
        cert.update(exact_verdict=ex, failing=(ex.get("certificate") or {}).get("failing"))
        if ex["verdict"] not in (VERIFIED, REFUTED):
            return done(UNKNOWN, reason=f"irk_imex.imex_order: {ex['reason']}")
        if (ex["verdict"] == VERIFIED) != (not ours) or (ours and cert["failing"] != ours[0]):
            return done(UNKNOWN, reason="internal: irk_imex.imex_order and the expanded conditions disagree")
        return done(ex["verdict"], "exact")

    search = _ImexSearch(prob, t0 + limit, limit)
    try:
        ref = search.refute()
        if ref is not None:
            cert["search"] = {"kind": "refuted", **ref}
            out["witness_search"] = search.witness_stats
            return done(REFUTED, "box_wide")
        sc, why = search.verify(free_sets, witness)
    except rk_box._Limit as e:
        out["witness_search"] = search.witness_stats
        return done(UNKNOWN, reason=f"{e}; n = {n}, m = {m}")
    out["witness_search"] = search.witness_stats
    if sc is None:
        return done(UNKNOWN, reason=f"no condition excluded over the box; {why} (n = {n}, m = {m})")
    cert["search"] = {"kind": "verified", **sc}
    if sc.get("method") == "exact witness":
        return done(VERIFIED, "exact_witness")
    if not sc["conditions"]:
        return done(VERIFIED, "exact")
    return done(VERIFIED, "krawczyk")


def _exact_text(x):
    """An exact entry (or a nested list of them) as the text irk reads (a Fraction or int as 'a/b')."""
    if isinstance(x, list):
        return [_exact_text(v) for v in x]
    return str(rk_box.entry(x)[0])
