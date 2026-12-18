"""The order-2 link: a PyClaw ClawSolver1D setup at order 2 on Burgers, linked to the wave-propagation spec its
limiter and efix select, with the rows of research/milestone-order2/SCOPE.md (sections 1, 2 and 4) for its run.
Trust label: exact (tested, not proven) for the selection, the step check and the certificate; the rows that cite
or argue say so; the float64 note is EMPIRICAL and decides nothing.

- Selection (`select`). The limiter is read by pyclaw_step._limiter_number (clawpack.py's readers; names resolved to
  the vendored tvd.py's numbers, pyclaw_defaults()["tvd"]) and efix by clawpack.efix_value. minmod, MC and 0 (no
  limiting) select a spec of specs/wave-propagation/ (SPEC_FOR); anything else, or an unresolved limiter or efix, is
  UNRESOLVED with the reason. Nothing is guessed.
- The step (`step_matches`). One exact run of the vendored order-2 step (Python kernel, fixed dt = lam dx, BC.extrap,
  the setup's limiter number and efix) on the cases of tests/test_order2_spec_fidelity.py laid end to end, five cells
  each: the step has radius 2, so the middle cell of each case is the step on that case alone. Each middle cell must
  equal the selected spec's update (checks.update, evaluated exactly by schemes/replay.value). lam runs over LAMS and,
  for a fixed-dt run, the run's own dt/dx (a superset of the test's lams). solver.cfl_max is raised above the
  largest Courant number of the cases, so PyClaw's accept test passes; it changes no value.
- The certificate (`harten`, `certificate`). For every accepted step of the setup's own float64 run (pyclaw_step.
  logged_run, keep_cells), the cells u^n and lam_n = dt_n/dx as exact Fractions of the floats, the coefficients C_j,
  D_j of SCOPE.md section 1 in exact arithmetic, and the check C_j >= 0, D_j >= 0, C_j + D_j <= 1 at every
  interface. The update v_i = u_i + C_i Delta_i - D_{i-1} Delta_{i-1} is the vendored exact step (tested). It
  certifies the exact step at the logged inputs; the float64 rounding of the run is not covered.
- Rows (`rows`): selection, the selected broken spec's REFUTED TVD claim (with the checker's witness), the step,
  TVD, the boundary (argued, when TVD is covered), the weak-solution limit, entropy, and for efix off with uL < uR
  a float64 note (EMPIRICAL)."""
from __future__ import annotations

import functools
import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPECS = ROOT / "specs" / "wave-propagation"
SCOPE = "research/milestone-order2/SCOPE.md"
# (efix, limiter) -> spec; the limiter is tvd.py's name, or 0 for no limiting (phi = 1)
SPEC_FOR = {(False, "minmod"): "burgers-wave-propagation-minmod-roe", (False, "MC"): "burgers-wave-propagation-mc-roe",
            (False, 0): "broken-burgers-wave-propagation-unlimited-roe-tvd",
            (True, "minmod"): "burgers-wave-propagation-minmod", (True, "MC"): "burgers-wave-propagation-mc",
            (True, 0): "broken-burgers-wave-propagation-unlimited-tvd"}
# SCOPE.md section 2 (PROVEN on paper): C, D >= 0 and C + D <= 1 when the max Courant number is at most 1 - P/8
THRESHOLD = {"minmod": Fraction(7, 8), "MC": Fraction(3, 4)}
LAMS = (Fraction(1, 4), Fraction(1, 2), Fraction(9, 10), Fraction(1))
PHI = {"minmod": lambda r: max(Fraction(0), min(Fraction(1), r)),
       "MC": lambda r: max(Fraction(0), min((1 + r) / 2, Fraction(2), 2 * r)),
       0: lambda r: Fraction(1)}
EXTRAP = ("extrap ends: the ghost cells copy the end cells, so the step on the interval is the step on its constant "
          "extension, whose outside cells do not change; Harten's lemma on the line, [L02] Thm 6.1 p.116, then "
          f"bounds TV on the interval ({SCOPE} section 1)")
ENTROPY = (f"NOT COVERED at order 2: [L02] section 12.11 p.243, the Lax-Wendroff theorem does not give the entropy "
           f"condition, and no discrete entropy inequality is proved for this step ({SCOPE} section 4); efix off "
           "with minmod converges to an entropy-violating weak solution on Riemann (-1, 2) (section 5)")


def _names() -> dict:
    """number -> name for the limiters SPEC_FOR knows, from the vendored tvd.py (0: no limiting)."""
    from . import clawpack as K
    tvd = K.pyclaw_defaults()["tvd"]
    return {tvd["minmod"]: "minmod", tvd["MC"]: "MC", 0: 0}


def select(config: dict) -> dict:
    """{'verdict': 'PASS', 'spec', 'limiter' (name or 0), 'number', 'efix', 'how'} or {'verdict': 'UNRESOLVED',
    'why'}."""
    from . import clawpack as K
    from .pyclaw_step import _limiter_number
    num, lhow = _limiter_number(config)
    est, efix, ehow = K.efix_value(config)
    why = []
    if num is None:
        why.append(f"limiters: {lhow}")
    elif num not in _names():
        why.append(f"limiters: {lhow}; no wave-propagation spec for limiter {num} (specs exist for minmod, MC and 0)")
    if est != "ok":
        why.append(f"efix: {ehow}")
    if why:
        return {"verdict": "UNRESOLVED", "why": "; ".join(why)}
    lim = _names()[num]
    return {"verdict": "PASS", "spec": SPEC_FOR[(efix, lim)], "limiter": lim, "number": num, "efix": efix,
            "how": f"limiters {lhow}; efix {efix} ({ehow})"}


@functools.cache
def _spec(name: str) -> dict:
    return json.loads((SPECS / f"{name}.json").read_text())


@functools.cache
def broken_claim(name: str) -> dict:
    """The checker's tvd_under_cfl verdict on a selected broken spec, with its tv_increase witness."""
    from .. import schemes
    rep = schemes.check(_spec(name))
    verdict = {c["claim"]: c["verdict"] for c in rep["claims"]}["tvd_under_cfl"]
    row = {r["check"]: r for r in rep["checks"]}["tv_increase"]
    return {"verdict": verdict, "witness": row.get("witness"), "detail": row.get("detail")}


# ------------------------------------------------------------------ the step: the vendored step against the spec

def cases() -> list:
    """The five-cell cases of tests/test_order2_spec_fidelity.py (CASES there, the same list in the same order: the
    5^5 grid on {-1, -1/2, 0, 1/2, 1}, 400 seeded random cases, the limiter-kink cases)."""
    import itertools
    import random
    grid = (Fraction(-1), Fraction(-1, 2), Fraction(0), Fraction(1, 2), Fraction(1))
    rng, rand = random.Random(20261218), []
    for _ in range(400):
        u = []
        for _ in range(5):
            p = rng.random()
            if u and p < 0.2:
                u.append(u[-1])
            elif p < 0.3:
                u.append(Fraction(0))
            else:
                d = rng.randint(1, 6)
                u.append(Fraction(rng.randint(-2 * d, 2 * d), d))
        rand.append(u)
    kinks = []
    for r in (Fraction(0), Fraction(1, 3), Fraction(1), Fraction(2), Fraction(3), Fraction(-1)):
        for w in (Fraction(1, 2), Fraction(-1, 2)):
            for base in (Fraction(1), Fraction(-1), Fraction(1, 4)):
                uL, uR = base, base + w
                kinks.append([uL - 2 * r * w, uL - r * w, uL, uR, uR + r * w])
                kinks.append([uL - r * w, uL, uR, uR + r * w, uR + 2 * r * w])
    return [list(u) for u in itertools.product(grid, repeat=5)] + rand + kinks


def exact_step(cells: list, lam: Fraction, number: int, efix: bool) -> list:
    """One step of the vendored ClawSolver1D on exact rationals (pyclaw_step.run's set-up: Python kernel, order 2,
    solver.limiters = number, fixed dt = lam dx with dx = 1/len(cells), problem_data efix, BC.extrap), from arbitrary
    cells, with cfl_max above the step's Courant number."""
    import types

    from .pyclaw_step import Exact, pyclaw
    E, P, n = Exact, pyclaw(True), len(cells)
    dx = E(1, n)
    grid = types.SimpleNamespace(num_cells=[n], delta=[dx], dimensions=["x"], on_lower_boundary=[True],
                                 on_upper_boundary=[True], gauges=[])
    solver = P["ClawSolver1D"](riemann_solver=P["rp"], claw_package="clawpack.pyclaw")
    solver.kernel_language, solver.order, solver.dt_variable, solver.limiters = "Python", 2, False, number
    solver.cfl_max = float(lam * max(abs(Fraction(c)) for c in cells)) * 2 + 1
    solver.dt_initial = solver.dt = E(lam) * dx
    solver.bc_lower[0] = solver.bc_upper[0] = P["BC"].extrap
    state = P["State"](types.SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data["efix"] = efix
    state.q[0, :] = [E(c) for c in cells]
    solution = types.SimpleNamespace(state=state, states=[state], t=state.t, num_aux=state.num_aux)
    solver.evolve_to_time(solution, E(lam) * dx)
    out = list(state.q[0])
    if any(type(v) is not Exact for v in out):
        raise TypeError("a cell left exact arithmetic")
    return [Fraction(v) for v in out]


@functools.cache
def _step_one(spec: str, number: int, efix: bool, lam: Fraction) -> str | None:
    """None when every case's middle cell equals the spec's update at lam, else the first case that differs."""
    from ..schemes import checks, replay
    cs = cases()
    out = exact_step([c for u in cs for c in u], lam, number, efix)
    H = checks.update(_spec(spec))
    for k, u in enumerate(cs):
        want = replay.value(H, {x: u[2 + o] for x, o in checks.OFFSET5.items()} | {"lam": lam})
        if out[5 * k + 2] != want:
            return f"u = ({', '.join(map(str, u))}), lam = {lam}: PyClaw {out[5 * k + 2]}, spec {want}"
    return None


def step_matches(sel: dict, own_lam: Fraction | None) -> dict:
    """The row 'PyClaw's step is the spec's update' for a PASS selection."""
    lams = sorted(set(LAMS) | ({own_lam} if own_lam is not None else set()))
    n = len(cases())
    for lam in lams:
        bad = _step_one(sel["spec"], sel["number"], sel["efix"], lam)
        if bad:
            return {"verdict": "REFUTED", "text": f"the vendored step at limiter {sel['number']}, efix {sel['efix']} "
                    f"differs from {sel['spec']}: {bad}"}
    own = f" and the run's own dt/dx = {own_lam}" if own_lam is not None and own_lam not in LAMS else ""
    return {"verdict": "PASS", "text": f"exact: the vendored order-2 step (limiter {sel['number']}, efix "
            f"{sel['efix']}, as the setup) equals the update of {sel['spec']} on all {n} cases of "
            f"tests/test_order2_spec_fidelity.py at lam in {{{', '.join(map(str, LAMS))}}}{own}"}


# ------------------------------------------------------------------ the Harten certificate (SCOPE.md section 1)

def harten(u: list, lam: Fraction, phi) -> tuple:
    """(C, D, v) for one efix-off step of the cells u with extrap ends: the cells padded with two copies of each end
    cell (w), C[m], D[m] at the interface between w[m] and w[m+1], and v the updated cells, v_i = w_m + C_m Delta_m
    - D_{m-1} Delta_{m-1} with m = i + 2. An interface with a zero jump gets C = D = 0 (they multiply a zero jump);
    a correction whose upwind jump is 0 stays on its own jump (only phi = 1 has phi(0) != 0)."""
    w = [u[0]] * 2 + list(u) + [u[-1]] * 2
    d = [w[m + 1] - w[m] for m in range(len(w) - 1)]
    jump = lambda j: d[j] if 0 <= j < len(d) else 0
    C, D = [Fraction(0)] * len(d), [Fraction(0)] * len(d)
    for j, dj in enumerate(d):
        if dj == 0:
            continue
        s = (w[j] + w[j + 1]) / 2
        c = lam * abs(s)
        k = c * (1 - c) / 2
        up = jump(j - 1) if s > 0 else jump(j + 1)
        r = up / dj
        f = phi(r)
        if s > 0:
            D[j] += c - k * f
            if up != 0:
                D[j - 1] += k * f / r
            else:
                C[j] -= k * f
        else:
            C[j] += c - k * f
            if up != 0:
                C[j + 1] += k * f / r
            else:
                D[j] -= k * f
    v = [w[m] + C[m] * d[m] - D[m - 1] * d[m - 1] for m in range(2, len(w) - 2)]
    return C, D, v


def tv(u: list) -> Fraction:
    return sum((abs(u[i + 1] - u[i]) for i in range(len(u) - 1)), Fraction(0))


def certificate(cells: list, lams: list, phi) -> dict:
    """Requires one cell array per ratio and at least one accepted step. For each step n (cells[n] = u^n,
    lams[n] = dt_n/dx), 'holds' True when every step has
    C_j, D_j >= 0 and C_j + D_j <= 1 at every interface; else the failing steps, the first with its interface and
    coefficients, and 'tv_rises', the first failing step whose exact v has TV(v) > TV(u^n) (None if none)."""
    if not lams:
        raise ValueError("no accepted steps to certify")
    fails, rises = [], None
    for n, (u, lam) in enumerate(zip(cells, lams, strict=True)):
        C, D, v = harten(u, lam, phi)
        bad = next((j for j in range(len(C)) if C[j] < 0 or D[j] < 0 or C[j] + D[j] > 1), None)
        if bad is None:
            continue
        fails.append({"step": n + 1, "interface": bad - 2, "C": C[bad], "D": D[bad], "lam": lam})
        if rises is None and tv(v) > tv(u):
            rises = {"step": n + 1, "TV(u^n)": tv(u), "TV(u^{n+1})": tv(v), "lam": lam}
    return {"holds": not fails, "steps": len(cells), "fails": fails, "tv_rises": rises}


# ------------------------------------------------------------------ the rows

def _row(name: str, verdict: str, text: str, **kw) -> dict:
    return {"row": name, "verdict": verdict, "text": text, **kw}


def _logged(config: dict) -> tuple:
    """(params, run, why): pyclaw_step's order-2 logged run of the setup with its cells kept, or the reasons."""
    from . import pyclaw_step as S
    p, reasons = S.step_log_params(config, order=2)
    if reasons:
        return None, None, "; ".join(reasons)
    try:
        return p, S.logged_run(p, keep_cells=True), None
    except Exception as e:          # PyClaw's refusals (a fixed dt that does not divide tfinal, CFL too large)
        return p, None, f"the logged run raised {type(e).__name__}: {e}"


def _ends(p: dict, steps: int) -> dict:
    """Radius-2 boundary certificate: at least 2*steps + 1 cells hold each end state (scalar_riemann.certificate's
    argument with r = 2: the ends, and the cells the whole-line run has just outside, keep uL and uR)."""
    from .hypotheses import riemann_constant_cells
    left, right = riemann_constant_cells(Fraction(p["lower"]), Fraction(p["upper"]), p["num_cells"],
                                         Fraction(p["x0"]))
    ok = min(left, right) >= 2 * steps + 1
    return {"ok": ok, "why": f"{steps} steps of a radius-2 step reach {2 * steps} cells; {left} constant cells at "
            f"the lower end and {right} at the upper" + ("" if ok else ": an end is reached")}


def rows(config: dict) -> list:
    """The order-2 rows for one setup (its order already read as 2)."""
    out = []
    sel = select(config)
    if sel["verdict"] != "PASS":
        out.append(_row("spec selection", "UNRESOLVED", sel["why"]))
    else:
        out.append(_row("spec selection", "PASS", f"{sel['spec']} ({sel['how']})", spec=sel["spec"]))
        if sel["spec"].startswith("broken-"):
            b = broken_claim(sel["spec"])
            out.append(_row("selected spec's TVD claim", b["verdict"], f"the checker's tvd_under_cfl on "
                            f"{sel['spec']}: {b['detail']}", witness=b["witness"]))
    p, run, rwhy = _logged(config)
    lams = [dt / run["dx"] for dt, _s in run["log"]] if run else []
    completed = bool(lams) and run["complete"]
    own = lams[0] if completed and not p["dt_variable"] and lams[0] > 0 and len(set(lams)) == 1 else None
    if sel["verdict"] == "PASS":
        out.append(_row("PyClaw's step is the spec's update", **step_matches(sel, own)))
    else:
        out.append(_row("PyClaw's step is the spec's update", "UNRESOLVED", "no spec selected"))
    # TVD (SCOPE.md sections 1-2)
    if sel["verdict"] != "PASS":
        tvd = _row("TVD", "UNDETERMINED", f"no spec selected: {sel['why']}")
    elif sel["efix"]:
        tvd = _row("TVD", "NOT COVERED", f"efix on is not scoped ({SCOPE} section 1 is the efix-off step; the "
                   "transonic fix changes the fluctuations)")
    elif run is None:
        tvd = _row("TVD", "UNDETERMINED", f"the run's steps are not known: {rwhy}")
    elif not lams:
        tvd = _row("TVD", "UNDETERMINED", "no accepted steps to certify")
    else:
        c = certificate(run["cells"], lams, PHI[sel["limiter"]])
        if c["holds"]:
            tvd = _row("TVD", "COVERED", f"exact Harten certificate on all {c['steps']} accepted steps: C_j >= 0, "
                       f"D_j >= 0, C_j + D_j <= 1 at every interface (max dt/dx = {max(lams)}); certifies the exact "
                       "step at the logged float64 inputs, not the rounding; the ends: the boundary row")
        elif c["tv_rises"]:
            w = c["tv_rises"]
            tvd = _row("TVD", "REFUTED", f"at accepted step {w['step']} (dt/dx = {w['lam']}) the exact step raises "
                       f"TV from {w['TV(u^n)']} to {w['TV(u^{n+1})']}")
        else:
            f = c["fails"][0]
            tvd = _row("TVD", "NOT COVERED", f"the Harten certificate fails at accepted step {f['step']} (interface "
                       f"{f['interface']}, cells numbered from 0: C = {f['C']}, D = {f['D']}, dt/dx = {f['lam']}); "
                       f"{len(c['fails'])} of {c['steps']} steps fail; TV does not rise on any of them")
        tvd["certificate"] = {"holds": c["holds"], "steps": c["steps"], "failing steps": len(c["fails"])}
    if run and not run["complete"]:
        tvd["text"] += ". " + run["incomplete_reason"]
        tvd["complete"] = False
    out.append(tvd)
    if tvd["verdict"] == "COVERED":
        scope = "" if run["complete"] else "for the logged accepted steps only, "
        out.append(_row("boundary", "COVERED (argued)", scope + EXTRAP))
    out.append(_weak(sel, p, run, rwhy, lams, tvd))
    out.append(_row("entropy", "NOT COVERED", ENTROPY))
    if (completed and sel["verdict"] == "PASS" and not sel["efix"] and len(run["final"]) > 1
            and Fraction(p["left"]) < Fraction(p["right"])):
        u = run["final"]
        j = max(range(len(u) - 1), key=lambda i: u[i + 1] - u[i])
        out.append(_row("float64 note", "EMPIRICAL", f"decides nothing: the largest increasing jump in the final "
                        f"float64 cells is {float(u[j + 1] - u[j]):.6g} (cells {j}, {j + 1}: {float(u[j]):.6g}, "
                        f"{float(u[j + 1]):.6g}); the entropy solution of uL < uR is a fan, and a jump that does not "
                        f"shrink as dx does is the entropy-violating limit of {SCOPE} section 5 (minmod, efix off)"))
    return out


def _weak(sel, p, run, rwhy, lams, tvd) -> dict:
    """The weak-solution limit row (SCOPE.md section 4): CITED at fixed dt/dx only."""
    name = "weak-solution limit"
    if sel["verdict"] != "PASS":
        return _row(name, "UNDETERMINED", f"no spec selected: {sel['why']}")
    if sel["efix"]:
        return _row(name, "NOT COVERED", "efix on is not scoped")
    if sel["limiter"] == 0:
        return _row(name, "NOT COVERED", f"phi = 1 (limiter 0) is not TVD at any Courant number ({SCOPE} section "
                    "2), so no TV bound uniform in dt is known")
    if p is not None and p["dt_variable"]:
        return _row(name, "NOT COVERED", f"dt_variable at order 2: [L02] Thms 12.2/12.3 as read assume a fixed "
                    f"dt/dx ({SCOPE} section 4)")
    if run is None:
        return _row(name, "UNDETERMINED", f"the run's steps are not known: {rwhy}")
    if not lams:
        return _row(name, "UNDETERMINED", "no accepted steps to establish a fixed dt/dx")
    nu, th = lams[0], THRESHOLD[sel["limiter"]]
    missing = []
    if any(lam <= 0 for lam in lams):
        missing.append("the fixed dt/dx must be strictly positive")
    different = next((lam for lam in lams if lam != nu), None)
    if different is not None:
        missing.append(f"nonconstant logged dt/dx ({nu} and {different}) despite dt_variable=False. "
                       f"{SCOPE} section 4 requires a fixed dt/dx")
    if not run["complete"]:
        missing.append(run["incomplete_reason"])
    if missing:
        return _row(name, "NOT COVERED", "; ".join(missing))
    a_priori = nu * max(abs(Fraction(p["left"])), abs(Fraction(p["right"])))
    ends = _ends(p, run["accepted"])
    why = [w for ok, w in ((tvd["certificate"]["holds"], "the Harten certificate does not hold on every step"),
                           (a_priori <= th, f"dt/dx * max(|uL|, |uR|) = {a_priori} > {th}, the {sel['limiter']} "
                                            f"threshold of {SCOPE} section 2"),
                           (ends["ok"], f"ends: {ends['why']}")) if not ok]
    if why:
        return _row(name, "NOT COVERED", "; ".join(why))
    return _row(name, "CITED", f"at fixed dt/dx = {nu} only: [L02] Thm 12.3 p.251 (conservative, Lipschitz-"
                f"consistent and TV-stable: convergent to the set of weak solutions) and Thm 12.1 p.240 (Lax-Wendroff: "
                f"a limit is a weak solution), for Riemann data ({p['left']}, {p['right']}) on the line. TV-stable: the "
                f"step is TVD whenever the max Courant number is at most {th} ({SCOPE} section 2, proved on paper; "
                f"the checker's tvd_under_cfl is VERIFIED once the measured Lean store's registry holds the cited "
                f"theorems accepted), and with the ends fixed the cells stay in "
                f"[min, max] of the two states (section 4), so the Courant number stays at most dt/dx * "
                f"max(|uL|, |uR|) = {a_priori} at every step on every grid; this run's certificate held on all "
                f"{run['accepted']} steps; on the line: {ends['why']}. Which weak solution is not said (entropy: NOT "
                f"COVERED); a variable dt is not covered")


def summary(rws: list) -> str:
    by = {r["row"]: r["verdict"] + ("" if r.get("complete", True) else " (incomplete evolution)") for r in rws}
    return "order 2: " + "; ".join(f"{k} {by[k]}" for k in ("spec selection", "PyClaw's step is the spec's update",
                                                             "TVD", "boundary", "weak-solution limit", "entropy")
                                if k in by)
