"""SSP claims about data in a stated interval (the spec key claims.ssp.state_range).

A spec that writes claims.ssp.state_range = [lo, hi] next to method, property = "max_principle" and cfl claims, for
Burgers: on every periodic grid (or on the one of claims.ssp.cells cells, if that is given), for all data with every
value in [lo, hi] and every lam = dt/dx >= 0 with lam*M <= cfl, M = max(|lo|, |hi|) = max |f'| on the interval, all
new values are in [lo, hi]. lam is fixed for the step. Specs without the key never reach this module.

The rows (exact arithmetic, not floats):

- `ssp` (SUFFICIENT): every stage and the new time level. VERIFIED only by `lean_citation`: the spec is the pinned
  scheme (PINNED: half-minmod faces and the Rusanov flux, compared as parsed expressions), the method's matrix is that
  of forward Euler, SSP-RK2 or SSP-RK3 (Shu-Osher), the claimed lam*M stays at or below 2/3, and
  lean_cite.kernel_checked holds for the theorems of lean/PhysVerify/BurgersRange.lean. The row also quotes the
  theorem that 2/3 is the largest step LIMIT (LIMIT). tests/test_burgers_range_seam.py ties the Lean step to the
  checker's.
- `ssp_violation` (NECESSARY): the new time level. REFUTED only after replay.py recomputes the whole step from the spec's
  own expressions and a final value lies outside [lo, hi]. Forward Euler: the five-cell data of `euler_data`. SSP-RK3:
  first the stored data SEEDS, scaled into the interval (a limited search, with larger overshoots), then `rk3_family`.
  SSP-RK2: `rk2_family`. The families are the data of the proofs of rk2_step_limit and rk3_step_limit: one pair for every
  claimed cfl above 2/3, on MIN_CELLS or more cells. The theorems are not what refutes: a pair that does not leave
  [lo, hi] when replayed leaves the row UNKNOWN. On fewer cells the row is UNKNOWN, and that is no bound.
- `ssp_stage_violation` (SSP-RK2 and SSP-RK3; read by no named claim, since `ssp_preserves` is about the new time level):
  every stage. REFUTED by the first stage, which is the forward-Euler step.

A claim here is about a step limit: every lam with lam*M <= cfl. A claim about one lam is a different claim, and no
row here makes it (in Lean, rk2_fails and rk3_fails cover each single 2/3 < lam*M < 1; at lam*M >= 1 the RKs have none).

A value outside [lo, hi] is also outside the range of its own data, so one replay refutes both readings of "range".
"""

from __future__ import annotations

from decimal import MAX_EMAX, MIN_EMIN, Context
from fractions import Fraction
from itertools import chain
from math import ceil, isqrt
from pathlib import Path

from .. import limits
from ..expr import intern, parse, to_str
from . import checks, lean_cite, replay
from .checks import NOT_APPLICABLE, REFUTED, UNKNOWN, VERIFIED, result

KEY, CELLS = "state_range", "cells"
LEAN_FILE = Path(__file__).resolve().parents[2] / "lean" / "PhysVerify" / "BurgersRange.lean"
BOUND = Fraction(2, 3)
FACE_R = "(uL + minmod(uL - uLL, uR - uL)/2)"          # the state left of the interface
FACE_L = "(uR - minmod(uR - uL, uRR - uR)/2)"          # the state right of it
PINNED = {"pde": "u^2/2",
          "numerical_flux": f"({FACE_R}^2 + {FACE_L}^2)/4 - max(abs({FACE_R}), abs({FACE_L}))*({FACE_L} - {FACE_R})/2"}
THEOREMS = {"forward_euler": ("euler_range",), "ssprk22": ("rk2_range_written", "rk2_range", "euler_range"),
            "ssprk33": ("rk3_range_written", "rk3_range", "euler_range")}
# the bound cannot be raised: for forward Euler at any single lam, for the others as a limit on lam
LIMIT = {"forward_euler": "euler_range_iff", "ssprk22": "rk2_step_limit", "ssprk33": "rk3_step_limit"}
# every Lean name this module may cite: what the measured run's registry must hold (lean_cite.CITING)
CITED = ("euler_range", "euler_range_iff", "rk3_range", "rk3_range_written", "rk2_range", "rk2_range_written",
         "rk2_step_limit", "rk3_step_limit")

EVERY_STAGE, NEW_LEVEL = "every stage", "the new time level"
# the cells the theorems of LIMIT and the data below need; longer grids than MAX_CELLS are not replayed
MIN_CELLS, MAX_CELLS = {"forward_euler": 5, "ssprk22": 5, "ssprk33": 7}, 1000
# (lam*M, 16*g): g in [0, 1] on a periodic grid; the linear upwind step at speed 1 with half-minmod faces puts the new
# time level of SSP-RK3 above 1. v = M - s*(1 - g) with s small is close to it. A few hits of a limited search.
SEEDS = (
    ("6/5", (16, 16, 0, 12, 4, 16, 9, 16, 1)),
    ("11/10", (16, 0, 10, 11, 2, 6, 16, 0, 16)),
    ("1", (0, 16, 16, 4, 0, 6, 7, 12, 16)),
    ("19/20", (0, 16, 16, 5, 0, 4, 0, 7, 16)),
    ("9/10", (8, 3, 16, 0, 16, 16, 7, 0, 8)),
    ("43/50", (16, 16, 7, 0, 4, 6, 15, 16, 14)),
)
SHRINK = tuple(Fraction(1, 8 ** k) for k in range(6))

STATEMENT = ("the Runge-Kutta method of claims.ssp, applied to the spec's forward-Euler step, keeps the new values in "
             "claims.ssp.state_range for all data in it and every dt/dx >= 0 with (dt/dx)*max |f'| <= cfl, max |f'| over "
             "that interval")


def declared(spec: dict) -> bool:
    cfg = spec.get("claims", {}).get("ssp")
    return isinstance(cfg, dict) and KEY in cfg


def interval(spec: dict) -> tuple[Fraction, Fraction]:
    """(lo, hi); ValueError if the key is not a list of two numbers."""
    r = spec["claims"]["ssp"][KEY]
    if not isinstance(r, (list, tuple)) or len(r) != 2 or any(isinstance(x, bool) for x in r):
        raise ValueError(f"claims.ssp.{KEY} is not [lo, hi]")
    return limits.fraction(r[0]), limits.fraction(r[1])


def largest(lo: Fraction, hi: Fraction) -> Fraction:
    return max(abs(lo), abs(hi))


def lam_bound(spec: dict) -> tuple:
    """What a VERIFIED `ssp` row asks of lam, in the form of schemes._lam_restrictions."""
    M, cfl = largest(*interval(spec)), limits.fraction(spec["claims"]["ssp"]["cfl"])
    return (f"lam*M in [0, {cfl}], M = {M} (claims.ssp.cfl, claims.ssp.{KEY})", Fraction(0), False,
            cfl / M if M else None, False)


def cells(spec: dict) -> int | None:
    """The stated number of cells, None for every periodic grid; ValueError if it is no whole number >= 1."""
    n = spec["claims"]["ssp"].get(CELLS)
    if n is not None and (isinstance(n, bool) or not isinstance(n, int) or n < 1):
        raise ValueError(f"claims.ssp.{CELLS} = {n!r} is not a whole number >= 1")
    return n


def claim(label: str, reading: str, lo, hi, cfl, n) -> str:
    grid = "every periodic grid" if n is None else f"the periodic grid of {n} cells"
    return (f"{label}, {reading}: on {grid}, for all data with every value in [{lo}, {hi}] and every lam = dt/dx >= 0 "
            f"with lam*M <= {cfl}, M = max(|{lo}|, |{hi}|) = {largest(lo, hi)}, all values are in [{lo}, {hi}]")


def _config(spec: dict, check: str, reading: str):
    """((method, K, lo, hi, cfl, cells, claim), None) or (None, the row). method: a key of THEOREMS."""
    from . import ssp
    cfg = spec["claims"]["ssp"]
    prop, given = cfg["property"], cfg["method"]
    label = given if isinstance(given, str) else "the stated method"
    try:
        (lo, hi), n, cfl = interval(spec), cells(spec), limits.fraction(cfg["cfl"])
    except limits.OutsideBounds:
        raise
    except (ValueError, TypeError, ZeroDivisionError) as ex:
        return None, result(check, UNKNOWN, f"{label}: the values stay in claims.ssp.{KEY}", f"not read: {ex}")
    c = claim(label, reading, lo, hi, cfl, n)
    if lo > hi:
        return None, checks.ill_posed(check, c, f"empty set of states: claims.ssp.{KEY} = [{lo}, {hi}] has lo > hi",
                                      {"range": [str(lo), str(hi)]})
    if prop != "max_principle":
        return None, result(check, UNKNOWN, c, f'claims.ssp.{KEY} is read only with property "max_principle"')
    if cfl < 0:
        return None, result(check, UNKNOWN, c, "negative CFL bound")
    try:
        if to_str(checks.pde_flux(spec)) != to_str(parse(PINNED["pde"])):
            return None, result(check, UNKNOWN, c, f"claims.ssp.{KEY} is read only for pde.flux = {PINNED['pde']}")
        why = ssp.forward_euler_form(spec)
        K = ssp.method_K(given)[0]
    except limits.OutsideBounds:
        raise
    except Exception as ex:                                       # noqa: BLE001 (a parse error is coverage)
        return None, result(check, UNKNOWN, c, f"not read: {ex}")
    if why:
        return None, result(check, NOT_APPLICABLE, c, why)
    method = next((m for m in THEOREMS if K == ssp.method_K(m)[0]), None)
    if method is None:
        return None, result(check, UNKNOWN, c, "the time stepper is none of forward Euler, SSP-RK2 and SSP-RK3 (Shu-Osher)")
    return (method, K, lo, hi, cfl, n, c), None


# ---------------------------------------------------------------- VERIFIED: the Lean theorems

def pinned(spec: dict) -> bool:
    """pde and numerical flux equal PINNED as parsed expressions, no params, nothing else under scheme."""
    if spec.get("params") or set(spec["scheme"]) != {"numerical_flux"}:
        return False
    try:
        got = {"pde": spec["pde"]["flux"], "numerical_flux": spec["scheme"]["numerical_flux"]}
        return all(to_str(parse(got[k])) == to_str(parse(PINNED[k])) for k in PINNED)
    except Exception:                                             # noqa: BLE001
        return False


def lean_citation(spec: dict, method: str, top: Fraction) -> tuple[str | None, str | None, str]:
    """(the cited theorem, the measured store that holds it accepted, what was checked) if the Lean route applies for
    lam*M up to top, else (None, None, why not)."""
    if not pinned(spec):
        return None, None, "the spec is not the pinned scheme (half-minmod faces, Rusanov flux) the Lean theorems are about"
    names = THEOREMS[method]
    if top > BOUND:
        return None, None, f"the claimed lam*M reaches {top}, above {BOUND}, the bound of {names[0]}"
    store, how = lean_cite.kernel_checked((*names, LIMIT[method]), LEAN_FILE)
    if store is None:
        return None, None, how
    return names[0], store, (f"the spec is the pinned scheme (pde and numerical_flux equal as parsed expressions), lam*M "
                             f"<= {top} <= {BOUND}; {how}")


def ssp(spec: dict) -> dict:
    """See the module docstring."""
    got, bad = _config(spec, "ssp", f"{EVERY_STAGE} and {NEW_LEVEL}")
    if bad:
        return bad
    method, _, lo, hi, cfl, _, c = got
    name, store, how = lean_citation(spec, method, cfl if largest(lo, hi) else Fraction(0))
    if name is None:
        return result("ssp", UNKNOWN, c, f"no Lean theorem cited ({how})")
    more = f"; {LIMIT[method]}: for N >= {MIN_CELLS[method]} cells and lo < hi "
    more += (f"the step keeps the range only if lam*M <= {BOUND}" if method == "forward_euler" else
             f"{BOUND} is the largest limit on lam*M that keeps {NEW_LEVEL} in the range for all data (a statement about the "
             "limit, not about each lam*M above it)")
    return lean_cite.cited(result(
        "ssp", VERIFIED, c, f"{EVERY_STAGE} and {NEW_LEVEL}, by {name}: {how}{more}",
        {"lean theorem": name, "rests on": list(THEOREMS[method][1:]), "measured store": store},
        ["periodic grid, exact arithmetic, lam fixed for the step"]))


# ---------------------------------------------------------------- REFUTED: exact replays

def euler_data(lo: Fraction, hi: Fraction, lam: Fraction, n: int = MIN_CELLS["forward_euler"]) -> list | None:
    """Data in [lo, hi] on n cells whose forward-Euler step leaves [lo, hi] when lam*M > 2/3, or None (lam*M <= 2/3,
    lo = hi, n < 5). For M = hi: M, ..., M, M - e, M - 2e, M - 2e; the cell M - e goes above hi. For M = -lo the mirror
    image, and the cell goes below lo."""
    M = largest(lo, hi)
    d = Fraction(3, 2) * lam * M - 1
    if d <= 0 or lo == hi or n < MIN_CELLS["forward_euler"]:
        return None
    e = min(4 * d / (15 * lam), (hi - lo) / 2)
    u = [M] * (n - 3) + [M - e, M - 2 * e, M - 2 * e]
    return u if M == hi else [-x for x in reversed(u)]


def rk3_data(lo: Fraction, hi: Fraction, cfl: Fraction, n: int | None):
    """(data in [lo, hi], lam) from SEEDS with lam*M <= cfl, longest amplitude first; for a grid of n cells one value of
    the seed is repeated. Nothing says that a pair leaves [lo, hi]: the replay decides."""
    M = largest(lo, hi)
    if lo == hi:
        return
    for nu, g in SEEDS:
        nu = Fraction(nu)
        if nu > cfl or (n is not None and n < len(g)):
            continue
        pads = [g] if n in (None, len(g)) else [g[:p] + (g[p],) * (n - len(g)) + g[p:] for p in range(len(g))]
        for h in pads:
            for t in SHRINK:
                u = [M - t * (hi - lo) * (1 - Fraction(x, 16)) for x in h]
                yield (u if M == hi else [-x for x in reversed(u)]), nu / M


def _dip(lo: Fraction, hi: Fraction, nu: Fraction, e: Fraction, t: Fraction, n: int) -> tuple:
    """(data, lam) with lam*M = nu: M in every cell but the last two, which are M(1 - e) and M(1 - (1 + t)e), with e made
    smaller where [lo, hi] asks for it; the mirror image for M = -lo."""
    M = largest(lo, hi)
    e = min(e, (hi - lo) / ((1 + t) * M))
    u = [M] * (n - 2) + [M * (1 - e), M * (1 - (1 + t) * e)]
    return (u if M == hi else [-x for x in reversed(u)]), nu / M


def rk2_family(lo: Fraction, hi: Fraction, cfl: Fraction, n: int):
    """The data of the proof of rk2_step_limit at lam*M = min(cfl, 4/5): the cell before the last M goes above it."""
    if cfl > BOUND and lo != hi:
        nu = min(cfl, Fraction(4, 5))
        yield _dip(lo, hi, nu, (3 * nu - 2) / 4, 2 * (1 / nu - 1), n)


def rk3_family(lo: Fraction, hi: Fraction, cfl: Fraction, n: int):
    """The data of the proof of rk3_step_limit at lam*M = 2(1 + q^2)/3 <= cfl, q = 1/k with the least k >= 16."""
    if cfl > BOUND and lo != hi:
        k = max(16, isqrt(ceil(BOUND / (cfl - BOUND)) - 1) + 1)
        q = Fraction(1, k)
        yield _dip(lo, hi, 2 * (1 + q * q) / 3, q, (1 - 6 * q - 2 * q * q) / (1 + q * q), n)


def _outside(v: list, lo, hi) -> list:
    return [j for j, x in enumerate(v) if not lo <= x <= hi]


def _about(x: Fraction) -> str:
    """x > 0 to two digits, for reading only; not through a float, which x can be too large or too small for."""
    return f"about {Context(Emax=MAX_EMAX, Emin=MIN_EMIN).divide(x.numerator, x.denominator):.1e}"


def _refute(spec, check, reading, K, tries, lo, hi, cfl, c, failed: str, small=False) -> dict:
    """REFUTED by the first pair of `tries` whose replayed step (matrix K) has a value outside [lo, hi]. small: the row says
    by how much, and where that is less than 2^-53 of M, that a run in doubles may not show it."""
    M, H, tried = largest(lo, hi), intern(checks.update(spec)), 0
    try:
        for u, lam in tries:
            tried += 1
            v = replay.rk_step(H, K, u, lam)
            out = _outside(v, lo, hi)
            if not out:
                continue
            for x in u:
                replay.in_range("a value of the data", x, lo, hi)
            replay.require("lam is not negative", 0, "<=", lam)
            replay.in_range("lam*M", lam * M, 0, cfl)
            j = out[0]
            side = f"above {hi}" if v[j] > hi else f"below {lo}"
            wit = {"periodic state u^n": [str(x) for x in u], "lam": str(lam), "lam*M": str(lam * M), "cell": j,
                   "values after the step": [str(x) for x in v]}
            by = ""
            if small:
                over = v[j] - hi if v[j] > hi else lo - v[j]
                wit["overshoot"] = str(over)
                by = f"; it is outside by {_about(over)}"
                if over / M < Fraction(1, 2 ** 53):
                    by += (". For this counterexample that is less than 2^-53 of max(|lo|, |hi|), below the rounding of double "
                           "precision: a run in doubles may not show it")
            return result(check, REFUTED, c, f"{reading}: at lam = {lam} (lam*M = {lam * M}) cell {j} becomes {v[j]}, "
                          f"{side}, from data in [{lo}, {hi}] on {len(u)} cells (exact replay){by}", wit,
                          ["periodic grid, exact arithmetic, lam fixed for the step"])
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed(check, ex, c)
    more = f" ({tried} tried); a failed search proves nothing" if tried else "; nothing was replayed"
    return result(check, UNKNOWN, c, f"{reading}: {failed}{more}")


def _refute_euler(spec, check, reading, lo, hi, cfl, n, c) -> dict:
    from . import ssp as time
    M = largest(lo, hi)
    lam = cfl / M if M else Fraction(0)
    least = MIN_CELLS["forward_euler"]
    size = least if n is None else n
    u = euler_data(lo, hi, lam, size) if size <= MAX_CELLS else None
    why = ("lo = hi" if lo == hi else f"the claimed lam*M stays at or below {BOUND}" if cfl <= BOUND else
           f"the data need {least} to {MAX_CELLS} cells" if u is None else "the data stay in the range")
    return _refute(spec, check, reading, time.method_K("forward_euler")[0], [] if u is None else [(u, lam)], lo, hi, cfl,
                   c, f"no counterexample from the five-cell data: {why}")


def ssp_violation(spec: dict) -> dict:
    """See the module docstring."""
    got, bad = _config(spec, "ssp_violation", NEW_LEVEL)
    if bad:
        return bad
    method, K, lo, hi, cfl, n, c = got
    if method == "forward_euler":
        return _refute_euler(spec, "ssp_violation", f"{NEW_LEVEL} (for forward Euler also {EVERY_STAGE})", lo, hi, cfl, n, c)
    least = MIN_CELLS[method]
    size, tries = least if n is None else n, []
    if least <= size <= MAX_CELLS:
        tries = (rk2_family(lo, hi, cfl, size) if method == "ssprk22" else
                 chain(rk3_data(lo, hi, cfl, n), rk3_family(lo, hi, cfl, size)))
    why = ("lo = hi" if lo == hi else f"the claimed lam*M stays at or below {BOUND}" if cfl <= BOUND else
           f"the data need {least} to {MAX_CELLS} cells" if not least <= size <= MAX_CELLS else "the data stay in the range")
    return _refute(spec, "ssp_violation", NEW_LEVEL, K, tries, lo, hi, cfl, c, f"no counterexample: {why}", small=True)


def ssp_stage_violation(spec: dict) -> dict:
    """See the module docstring."""
    got, bad = _config(spec, "ssp_stage_violation", EVERY_STAGE)
    if bad:
        return bad
    _, _, lo, hi, cfl, n, c = got
    return _refute_euler(spec, "ssp_stage_violation", f"{EVERY_STAGE} (the first stage is the forward-Euler step)",
                         lo, hi, cfl, n, c)


def checkers(spec: dict) -> tuple:
    """The checks for a spec that has the key: forward Euler has one stage, so it gets no row of its own for the stages."""
    euler = spec["claims"]["ssp"].get("method") == "forward_euler"
    return (ssp, ssp_violation) if euler else (ssp, ssp_violation, ssp_stage_violation)
