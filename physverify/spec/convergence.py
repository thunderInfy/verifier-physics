"""The convergence report of a spec: for every scheme, the cited theorem ([CM]; [S] for the rate), one row per
hypothesis H1-H11 of research/milestone-burgers/CONVERGENCE_SCOPE.md with what discharges it, a verdict line, the
TESTED evidence and the gaps. Generated, untrusted: the report is evidence that points at checks, it decides nothing
itself. Each row says what discharges it: a Lean theorem (named only when a kernel-accepted theorem of exactly that
property, for an equal row, is in the measured Lean store), an exact check, an argued step (with the file holding
the argument), an input, or nothing.

Spec level (written by `physverify.spec` into specs/generated/<system>/convergence_report.{json,md}): H1-H5 from
the spec, H6-H11 "decided per run". Run mode fills H6-H11 (and the run's lines for H1, H2) from the solver link's
own per-field verdicts (physverify/solvers/clawpack.py, `link`, called as is):

    python -m physverify.spec.convergence SPEC [--scheme NAME] [--run SETUP.py [--function F] [--arg NAME=VALUE]...] [--json] [--fresh]

Without --fresh the spec-level part comes from the committed convergence_report.json when its spec_sha256 is the
spec's (otherwise, or with --fresh, it is recomputed: about a minute, the checker on every row). In run mode
H6 and H7v recheck the selected scheme's H5 status and bound. H6 also rechecks H2 for the extension to every
step. Run mode uses only H1-H5 from the cached hypotheses and rebuilds every run row. The H6 shock-study
note belongs to the spec-only report.

A key under `pde` or `scheme` that no check reads (physverify/schemes/step_keys.py) makes H2 to H5 of that scheme NOT
CERTIFIED, whatever the checks say about the step as read: the spec then describes more than that step. H6 and H7v
lose their support with them. A stored report is not reused for a spec that has such a key.

Exit codes. Without --run: 0 when the report is printed, whatever it says. With --run:

    0  COVERED up to the requested time T, by our bound for one jump or by the cited theorem
    1  NOT COVERED: a hypothesis of the cited theorem fails, and our bound does not cover the run either
    2  bad usage or invalid input: an error message and no report
    3  one of two things: UNDETERMINED (something needed is not decided), or COVERED by our bound only up to a time
       before T, because the accepted steps add up to less than T

For our bound the time reached is tau, the exact sum of the accepted steps, not PyClaw's float clock. It counts as T when
tau >= T or tau is below T by at most T/10^9. The bound is then against the exact solution at T, and it includes what the
difference costs, |a-b| M |T - tau| (Lean: pyclaw_jump_bound_near_at, for any tau; the tolerance is our choice). When
research/milestone-burgers/JumpTime.check.json does not record that theorem for the current sources, only tau >= T counts,
and the bound is at tau.

The two ways to 0 say different things, for a fixed step too: `decided_by` in the --json output, in schemes[0].run, says
which one it is. "our bound": an explicit bound on this grid's error holds up to T, in real arithmetic. "the cited
theorem": that theorem covers the run, so the scheme converges as dx -> 0; it bounds no error on this grid. When our bound
decides, `fixed_step` keeps the cited theorem's summary, verdict and exit. When it holds and does not decide (a fixed step
whose accepted steps add up to less than T, where the cited theorem covers the run), it is in `route`.

A script tells the two cases of 3 apart by `verdict`: "UNDETERMINED" in the first; in the second it is "COVERED", with
`reached_T` false and `covered_to` = tau, an exact fraction; with exit 0, `reached_T` is true and `covered_to` is T. Only a
run that our bound decides has these two fields. An uncaught Python error, such as a SPEC file that does not exist, also exits 1; then there is a traceback and
no report.

Two functions here read files: `lean_evidence` (the measured Lean store, the schemes/*.json files it ran and, for the
hand files the spec replaced, the generated rows with the same bytes: replaced.py) and `spec_theorem` (the record of
the Lean theorem about the bytes of this spec); `report` and `render` are pure."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

from ..schemes import checks as C
from ..schemes import exact_numbers, shockspeed, step_keys
from .replaced import HAND_FILES, REPLACED, same_bytes

ROOT = Path(__file__).resolve().parents[2]
FORMAT = "physverify.spec.convergence/1"
SCOPE = "research/milestone-burgers/CONVERGENCE_SCOPE.md"
RESULTS = "research/milestone/scalar-riemann-l1/RESULTS.md"
H10_REDUCTION = "research/milestone-burgers/H10_REDUCTION.md"
PAPER_NUMBERS = "papers/scheme-claims/paper_numbers.py"
SCHEME_LEAN = "lean/PhysVerify/Scheme.lean"
THEOREM_DIR = "research/milestone-burgers"
THEOREM_RECORD = f"{THEOREM_DIR}/GodunovSpec.check.json"  # written by check_godunov.py --write

CERTIFIED, NOT_CERTIFIED, ARGUED, INPUT, PER_RUN = "CERTIFIED", "NOT CERTIFIED", "ARGUED", "INPUT", "decided per run"
REFUTED = "REFUTED"  # the check refuted the hypothesis (NOT CERTIFIED: no support either way)
LEAN, EXACT, BY_ARGUMENT, AN_INPUT, NONE = ("Lean theorem", "exact check (exact arithmetic in Python, not Lean)",
                                            "argued", "input", "not certified")
LINK = "exact check (the solver link's per-field check of the run's setup, physverify/solvers/clawpack.py; not proven)"

# (id, level, the hypothesis in CONVERGENCE_SCOPE.md section 3's wording, shortened)
HYPOTHESES = (
    ("H1", "spec", "Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask)."),
    ("H2", "spec", "Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical "
                   "flux F."),
    ("H3", "spec", "Consistency: F(u, u) = f(u) for all u."),
    ("H4", "spec", "F Lipschitz ([S]: \"Lipschitz continuous\"; [CM] Theorem 1: the same, no interval named)."),
    ("H5", "spec", "Monotone: H non-decreasing in each argument on the states the run reaches."),
    ("H6", "run", "CFL: λ·max|f'(u)| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps."),
    ("H7", "run", "Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 "
                  "at fixed λ."),
    ("H8", "run", "The run is that first-order update: order 1, no limiter, no second-order correction."),
    ("H9", "run", "The run computes the update the spec writes (the solver's fluctuations equal the flux "
                  "differences of the spec's F)."),
    ("H10", "run", "Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell "
                   "averages."),
    ("H11", "run", "Whole line, no boundaries."),
)
FLUX_CHECKS = {"H2": "conservation", "H3": "consistency", "H4": "flux_lipschitz", "H5": "monotonicity"}
DIRECT = {"conservation": C.conservation, "consistency": C.consistency, "flux_lipschitz": shockspeed.flux_lipschitz,
          "monotonicity": C.monotonicity, "shock_scope_monotone": shockspeed.shock_scope_monotone}

CITED = {
    "label": "CITED",
    "K": "[S] F. Şabac, SIAM J. Numer. Anal. 34 (1997), 2306-2318, Theorem 2.1 (attributed there to Kuznetsov, 1976; [K] "
         "is USSR Comput. Math. Math. Phys. 16 (1976), no. 6, 105-119): a monotone, conservative and consistent scheme "
         "with a Lipschitz continuous numerical flux converges in L∞([0,T], L1(R)) to the entropy solution for any "
         "u0 in L1 ∩ L∞(R); if u0 also has bounded variation, the L1 error is at most C_T·√Δx for 0 ≤ t ≤ T.",
    "CM": "[CM] M. G. Crandall and A. Majda, Math. Comp. 34 (1980), no. 149, 1-21, Theorem 1: consistent conservation-form schemes, "
          "monotone on [a, b], Lipschitz numerical fluxes, u0 in L1 ∩ L∞ in [a, b], fixed λ: L1 convergence, no rate.",
    "provenance": [
        "[CM]: the full text was read on page images (2026-12-22). Theorem 1 is printed for two space dimensions; "
        "the 1D form is our reading.",
        "[K]: read on page images; its Theorem 4 has the rate for the Lax scheme only, so the rate here rests on [S].",
        "C_T: what it depends on (TV(u0), T, the flux's Lipschitz constant): no source we read says so for a merely Lipschitz flux.",
        "The √Δx rate is an upper bound for all BV data ([S] shows it attained for some data), not a prediction of "
        "any observed rate.",
    ],
    "source": f"{SCOPE}, section 2",
}

# The scalar L1 Riemann study (never rerun here). Its specs' fluxes equal these rows' (tests/test_convergence_report.py).
_STUDY = (f"{RESULTS} (specs in research/milestone/scalar-riemann-l1/specs/): riemann_l1 NOT_REFUTED on the "
          "preregistered Riemann cases (shock, one-sided and transonic rarefaction), so converges_to_riemann_solution "
          "is NOT_REFUTED (empirical, never VERIFIED). The observed orders in that file are TESTED on those data and "
          "grids; none of them is the cited theorem.")
PYCLAW = "research/milestone/pyclaw-step/README.md"
# PyClaw's classic step (never rerun here): section 1 equals the godunov row's update exactly (TESTED, 8 cases),
# section 2 runs it in float64. tests/test_convergence_report.py checks that the bridge's row is the godunov row.
_PYCLAW = (f"Also TESTED (float, on those data and grids): {PYCLAW}, section 2, ran PyClaw's classic order-1 solver "
           "(Python kernel, efix on), whose step equals the godunov row's update cell for cell on that file's 8 exact "
           "cases (section 1: TESTED, not a proof), in float64 on its four Riemann problems to T = 1/4 at dt/dx = "
           "2/5, N = 80 to 5120, with a boundary certificate on every row. Its observed L1 errors hold for those data "
           "and grids only; none of them is the cited theorem.")
TESTED = {
    "godunov-max-form": f"{_STUDY} The study's flux is this row's. {_PYCLAW} That run's flux is the godunov row's, "
                        "equal to this one by the identity flux-equality-godunov-max-form-square-form (VERIFIED, the "
                        "godunov row's licence).",
    "godunov": f"{_STUDY} The study ran this flux in its max form (the row godunov-max-form), equal to this one by "
               f"the identity flux-equality-godunov-max-form-square-form (VERIFIED, the row's licence). {_PYCLAW} That "
               "run's flux is this row's.",
    "broken-roe-no-entropy-fix": f"{RESULTS}: on the transonic rarefaction (uL, uR) = (-1, 2) the study is "
                                 "REFUTED_EMPIRICALLY, as preregistered: the L1 error against the entropy solution "
                                 "stays above the preregistered floor and changes by less than the 10% threshold "
                                 "from N = 400 to N = 800. An empirical refutation, separate from the hypotheses.",
}
NO_STUDY = (f"none: the study in {RESULTS} ran Godunov and Roe without an entropy fix only, and {PYCLAW} ran "
            "PyClaw's Godunov step only.")



# ------------------------------------------------------------------ the Lean store (reads files)

def store_path(root: Path = ROOT) -> Path:
    """The measured Lean store the paper reads: the MAIN_STORE line of papers/scheme-claims/paper_numbers.py."""
    m = re.search(r'^MAIN_STORE\s*=\s*.*?"(lean_measured_[A-Za-z0-9_]+\.json)"', (root / PAPER_NUMBERS).read_text(),
                  re.M)
    if not m:
        raise ValueError(f"{PAPER_NUMBERS}: no MAIN_STORE line naming a lean_measured_*.json store")
    return root / "papers" / "scheme-claims" / m.group(1)


def _suffixes(names, check: str) -> list:
    pat = re.compile(rf"^s\d+_{re.escape(check)}_(.+)$")
    return sorted(m.group(1) for n in names if (m := pat.match(n)) and not m.group(1).startswith(("semidiscrete",)))


def negation(statement: str) -> bool:
    """True when the Lean statement is a negation as a whole: '¬ (...)' with the parenthesis opened after '¬'
    closing at the very end (read from the statement text, never from the theorem's name)."""
    s = statement.strip()
    if not s.startswith("¬ (") or not s.endswith(")"):
        return False
    depth = 0
    for i, ch in enumerate(s[2:], 2):
        depth += {"(": 1, ")": -1}.get(ch, 0)
        if depth == 0:
            return i == len(s) - 1
    return False


def _store_rows(store: dict, root: Path) -> dict:
    """store path -> (the row it ran, the file that holds those bytes today) for the store's schemes/ entries: the
    file itself when it exists; for a hand file the spec replaced (replaced.HAND_FILES), the generated file, only when
    its bytes have the hand file's sha256 (replaced.same_bytes), never on the path alone."""
    out = {}
    for p in store["specs"]:
        if not p.startswith("schemes/"):
            continue
        if (root / p).is_file():
            out[p] = (json.loads((root / p).read_text()), p)
        elif p in HAND_FILES and same_bytes(p, root):
            out[p] = (json.loads((root / REPLACED[p]).read_text()), REPLACED[p])
    return out


def lean_evidence(slugs: list, rows: list, statements: list, root: Path = ROOT) -> dict:
    """slug -> check -> what the measured Lean store holds for an equal row: the schemes/*.json file it ran (`file`,
    the store's path) and the file with those bytes today (`now`), its status and guarantee for the check, the
    theorem names of lean_statements.md for that check, which of them state a negation (`negated`, from the statement
    text), and `accepted`: True only when every one of the store's theorems for the check was accepted by the kernel
    and their names are exactly those lean_statements.md gives the check (up to the row index prefix)."""
    store = json.loads(store_path(root).read_text())
    files = _store_rows(store, root)
    out: dict = {}
    for slug, row in zip(slugs, rows):
        hits = sorted(p for p, (r, _) in files.items() if r == row)
        if not hits:
            continue
        entry = store["specs"][hits[0]]
        names = [n for n, _ in entry["theorems"]]
        ok = {n: store["theorems"].get(sha, {}).get("status") == "accepted" for n, sha in entry["theorems"]}
        for c in entry["checks"]:
            mine = [s for s in statements if s["scheme"] == slug and s["check"] == c["check"] and "theorem" in s]
            ours = [s["theorem"] for s in mine]
            theirs = [n for n in names if _suffixes([n], c["check"])]
            out.setdefault(slug, {})[c["check"]] = {
                "file": hits[0], "now": files[hits[0]][1], "status": c["status"], "guarantee": c["guarantee"],
                "theorems": ours,
                "negated": [negation(s["statement"]) for s in mine], "store_theorems": theirs,
                "accepted": bool(theirs) and all(ok[n] for n in theirs)
                and _suffixes(theirs, c["check"]) == _suffixes(ours, c["check"])}
    return out


def spec_theorem(spec_sha: str, root: Path = ROOT) -> dict | None:
    """The record of the Lean run on H2 to H6 for one row of a spec (THEOREM_RECORD), or None when there is none, when
    it is about other bytes than the spec's, or when a Lean source, the toolchain or the Mathlib pin has changed since.
    The record says what a run printed; `check_godunov.py` repeats that run."""
    path = root / THEOREM_RECORD
    if not path.is_file():
        return None
    rec = json.loads(path.read_text())
    now = lambda p: hashlib.sha256((root / p).read_bytes()).hexdigest()
    same = (rec["exit"] == 0 and rec["spec_sha256"] == spec_sha
            and all(now(f"{THEOREM_DIR}/{name}") == sha for name, sha in rec["sources"].items())
            and rec["toolchain"] == (root / "lean/lean-toolchain").read_text().strip()
            and rec["lake_manifest_sha256"] == now("lean/lake-manifest.json"))
    return rec if same else None


# ------------------------------------------------------------------ the report (pure)

def _flux_results(row: dict, report: dict) -> dict:
    """check name -> its result: the row of `schemes.check`'s report, or (when the report has no row for it, e.g.
    monotonicity without a claimed CFL bound) the check called directly on the row."""
    have = {r["check"]: r for r in report["checks"]}
    out = {}
    for name, fn in DIRECT.items():
        r = have.get(name)
        if r is None:
            r = {**fn(exact_numbers(row)), "from": "called directly: schemes.check gives no row for it"}
        out[name] = {k: r.get(k) for k in ("check", "status", "claim", "detail", "assumptions", "from") if r.get(k)}
    return out


def _lean(ev: dict | None, status: str) -> dict | None:
    """The first theorem of the check when the store holds kernel-accepted Lean theorems of it, with the status the
    exact check gives now and the plain label 'proven (Lean)': {theorem, store_theorem, file, negation, companions};
    None otherwise. `negation` is read from the statement text (`negation`), never from the name."""
    if not ev or not ev["accepted"] or ev["status"] != status or ev["guarantee"] != "proven (Lean)" or not ev["theorems"]:
        return None
    first = ev["theorems"][0]
    same = [n for n in ev["store_theorems"] if n.split("_", 1)[1] == first.split("_", 1)[1]]
    if any(ev["negated"][1:]):
        raise ValueError(f"{first}: a companion theorem states a negation; the report would not label it")
    return {"theorem": first, "store_theorem": same[0], "file": ev["file"], "now": ev.get("now", ev["file"]),
            "negation": ev["negated"][0], "companions": len(ev["theorems"]) - 1}


def _lean_text(lt: dict, negates: str | None = None) -> str:
    """'<theorem> (states the negation of ...) (with N companion theorems) of lean_statements.md, kernel-accepted in
    the measured Lean run of <file> (that file's bytes are now <generated file>, when the spec replaced it) (the same
    statement is named <name> in that run's per-scheme file)'. A negation
    theorem always says what it negates; `negates` is that, in the hypothesis's words."""
    if lt["negation"] and not negates:
        raise ValueError(f"{lt['theorem']} states a negation and the row does not say of what")
    rest = lt["companions"]
    side = f" (with {rest} companion theorem{'s' * (rest > 1)}{', not a negation' * lt['negation']})" if rest else ""
    return (f"{lt['theorem']}{f' (states the negation of {negates})' if lt['negation'] else ''}{side} of "
            f"lean_statements.md, kernel-accepted in the measured Lean run of {lt['file']}"
            + (f" (that file's bytes are now {lt['now']})" if lt.get("now", lt["file"]) != lt["file"] else "")
            + (f" (the same statement is named {lt['store_theorem']} in that run's per-scheme file)"
               if lt["store_theorem"] != lt["theorem"] else ""))


def _missing(rows: list, needed: tuple) -> str:
    """'' when every hypothesis in `needed` is CERTIFIED among `rows`, else e.g. 'H5 fails (REFUTED) and H3 is not
    certified'."""
    st = {r["id"]: r["status"] for r in rows}
    bad = [f"{h} fails (REFUTED)" if st[h] == REFUTED else f"{h} is not certified" for h in needed
           if st[h] != CERTIFIED]
    return " and ".join(bad)


# What H6's extension to every step goes through: the maximum principle of a monotone scheme in conservation form.
# H2 alone keeps a flat state (H(k, k, k) = k for every numerical flux F, consistent or not) and H5 gives the bounds,
# so H3 is not among them (MAX_LEAN states it in Lean). The convergence theorem itself ([CM], [S]) still needs H3 and
# H4: CONVERGENCE, the group the verdict reads (tests/test_convergence_report.py checks that H3 stays in it).
MAX_PRINCIPLE, CONVERGENCE = ("H2", "H5"), ("H2", "H3", "H4", "H5")
MAX_LEAN = "research/milestone-burgers/MaxPrinciple.lean, MaxPrincipleH6.iterate_mem_Icc (lake env lean, unmeasured)"


def _scope_detail(sc: dict, row: dict, c, rows: list) -> str:
    """The detail of the shock-scope note, saying which of its two conditions is missing when the check gives one
    detail for both (no claimed bound, or no shock-study cases), and, when the scheme claims a bound that H5 does not
    certify, that the range the note compares with is the claimed one."""
    detail = sc.get("detail", "")
    cases = row.get("claims", {}).get("shock_speed", {}).get("cases")
    if sc["status"] == "NOT_APPLICABLE" and (c is None or not cases):
        detail = " and ".join(x for x in ("no monotone CFL bound is claimed (claims.monotone_cfl)" * (c is None),
                                          "the scheme lists no shock-study cases (claims.shock_speed.cases)"
                                          * (not cases)) if x)
    h5 = {r["id"]: r["status"] for r in rows}["H5"]
    if c is not None and h5 != CERTIFIED:
        detail += (f"; the claimed bound is c = {c}, which the H5 row "
                   + ("refutes" if h5 == REFUTED else "does not certify") + ", so no monotone range is certified")
    return detail


def _withheld(r: dict, unread: list) -> dict:
    """One of H2 to H5 when the row has keys that no check reads: not certified, with the check's answer for the step
    as read in the reason (step_keys.withhold does the same to a named claim)."""
    return _row(r["id"], r["level"], r["hypothesis"], NOT_CERTIFIED, NONE,
                f"{step_keys.why(unread)}. For the step as read: {r['status']} ({r['reason']})",
                short=f"{r['id']} not certified (no check reads {', '.join(unread)})")


def gaps(rows: list, c, unread: list = ()) -> list:
    """The scheme's gaps: the argued steps, each said to have no support when a hypothesis it goes through is not
    CERTIFIED for this scheme (H4's step needs H5 and H6; H6's extension needs H5's maximum principle, which needs H2
    and H5: MAX_PRINCIPLE, not H3; on H5's range, read from the H5 row; a supported H6 gap still names H3 when H3 is
    not certified, since the convergence theorem needs it), the H10 reductions, and the run-level hypotheses. `unread`:
    the row's keys that no check reads."""
    st = {r["id"]: r["status"] for r in rows}
    h4 = f"{SCOPE}, section 3, H4 row"
    if unread:
        g4 = (f"H4: the argued step to Lipschitz on [min u0, max u0] has no support: {step_keys.why(unread)}.")
    elif st["H4"] == CERTIFIED:
        g4 = ("H4: the Lean theorem gives the Lipschitz bound on each box of states [m, M], not on all of R (F is "
              "quadratic); that the box is enough for the cited theorem is argued: the scheme never leaves it (H6), "
              f"so F may be changed outside it ({h4}).")
    elif st["H4"] == ARGUED:
        g4 = (f"H4: the step from locally Lipschitz (the exact check, by form) to Lipschitz on [min u0, max u0] is "
              f"argued, through H5 and H6 ({h4}).")
    elif st["H2"] != CERTIFIED:
        g4 = (f"H4: H2 {'fails' if st['H2'] == REFUTED else 'is not certified'}, so no numerical flux is established, "
              f"the Lipschitz check does not apply and the argued step to Lipschitz on [min u0, max u0] has no support.")
    elif st["H5"] != CERTIFIED:
        why = (f"fails here (REFUTED under the claimed CFL c = {c})" if st["H5"] == REFUTED else
               "is not certified here (no CFL bound claimed)" if c is None else "is not certified here")
        g4 = (f"H4: the argued step to Lipschitz on [min u0, max u0] (from locally Lipschitz, the H4 row's check) "
              f"goes through H5, which {why}, so that step has no support ({h4}).")
    else:
        g4 = "H4: the Lipschitz check itself is not certified (H4 row); there is no step to argue."
    miss, h3, h5 = _missing(rows, MAX_PRINCIPLE), _missing(rows, ("H3",)), {r["id"]: r for r in rows}["H5"]
    g6 = (f"H6: the extension of the CFL condition from the data to every step is argued for {h5.get('cfl_range')} "
          f"(the H5 row's range), through the maximum principle of a monotone scheme in conservation form, which needs "
          f"H2 and H5, not H3 ({SCOPE}, section 3, H6 row)" + (f"; the convergence theorem still needs H3, and {h3}"
                                                               if h3 else "") + "." if not miss else
          f"H6: the extension of the CFL condition from the data to every step would go through H5's maximum "
          f"principle (the range a monotone conservative scheme keeps), and {miss}"
          + (f" ({step_keys.why(unread)})" if unread else "") + ", so the extension has no support; a "
          "run's cfl_bound line covers the run's data only.")
    return [g4, g6, f"H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in "
            f"{H10_REDUCTION}.", "H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run "
            "mode: the solver link)."]


def _row(hid: str, level: str, text: str, status: str, assurance: str, reason: str, **extra) -> dict:
    return {"id": hid, "level": level, "hypothesis": text, "status": status, "assurance": assurance,
            "reason": reason, **{k: v for k, v in extra.items() if v is not None}}


def scheme_report(slug: str, row: dict, report: dict, lean: dict) -> dict:
    """The report of one scheme (spec level)."""
    res, ev = _flux_results(row, report), lean.get(slug, {})
    c = row.get("claims", {}).get("monotone_cfl")
    pde = row.get("pde", {}).get("flux")
    words = {h: (lvl, t) for h, lvl, t in HYPOTHESES}
    rows = [_row("H1", *words["H1"], INPUT, AN_INPUT, f"the spec's pde.flux = {pde}: an input, not a check (C^1 and "
                 "convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run.")]
    cons = res["conservation"]
    if cons["status"] == "VERIFIED":
        lt = _lean(ev.get("conservation"), "VERIFIED")
        rows.append(_row("H2", *words["H2"], CERTIFIED, EXACT, f"checks.conservation: {cons['detail']}"
                         + (f" (assumed: {'; '.join(cons['assumptions'])})" if cons.get("assumptions") else ""),
                         note=f"Lean theorem {_lean_text(lt)} states Conserves (the periodic sum is kept), a "
                              "consequence of flux form, not flux form itself; so H2's assurance stays the exact "
                              "check." if lt else None, lean=lt and dict(lt, cited_in="note")))
    else:
        lt = _lean(ev.get("conservation"), cons["status"])
        rows.append(_row("H2", *words["H2"], REFUTED if cons["status"] == "REFUTED" else NOT_CERTIFIED,
                         EXACT if cons["status"] == "REFUTED" else NONE,
                         f"checks.conservation {cons['status']}: {cons.get('detail', '')}",
                         short="H2 fails: the update is not in flux form (checks.conservation REFUTED)"
                         if cons["status"] == "REFUTED" else f"H2 not certified (checks.conservation {cons['status']})",
                         note=f"Lean theorem {_lean_text(lt, 'Conserves: the update does not keep the periodic sum')}"
                              f"; flux form implies Conserves (conserves_of_telescoping, {SCHEME_LEAN}), so flux form "
                              "fails too, but no single Lean theorem states the failure of H2, so H2's assurance stays "
                              "the exact check." if lt else None, lean=lt and dict(lt, cited_in="note")))
    cst = res["consistency"]
    lt = _lean(ev.get("consistency"), cst["status"])
    if cst["status"] in ("VERIFIED", "REFUTED"):
        rows.append(_row("H3", *words["H3"], CERTIFIED if cst["status"] == "VERIFIED" else REFUTED,
                         f"{LEAN} {_lean_text(lt, 'H3')}" if lt else EXACT,
                         f"checks.consistency {cst['status']}: {cst['detail']}",
                         short="H3 fails: F(u, u) differs from f(u) (checks.consistency REFUTED)"
                         if cst["status"] == "REFUTED" else None, lean=lt and dict(lt, cited_in="assurance")))
    else:
        rows.append(_row("H3", *words["H3"], NOT_CERTIFIED, NONE,
                         f"checks.consistency {cst['status']}: {cst.get('detail', '')}",
                         short="H3 not certified: the update has no numerical flux" if cons["status"] != "VERIFIED"
                         else f"H3 not certified (checks.consistency {cst['status']})"))
    lip, mono = res["flux_lipschitz"], res["monotonicity"]
    if cons["status"] != "VERIFIED":
        rows.append(_row("H4", *words["H4"], NOT_CERTIFIED, NONE, "no numerical flux: H2 is not certified, and "
                         "shockspeed.flux_lipschitz reads the flux the update would have if it were conservative",
                         short="H4 not certified (no numerical flux)"))
    elif lip["status"] != "VERIFIED":
        rows.append(_row("H4", *words["H4"], NOT_CERTIFIED, NONE,
                         f"shockspeed.flux_lipschitz {lip['status']}: {lip.get('detail', '')}",
                         short=f"H4 not certified (shockspeed.flux_lipschitz {lip['status']})"))
    elif mono["status"] != "VERIFIED":
        h5 = (f"which fails here (checks.monotonicity REFUTED under the claimed c = {c})"
              if mono["status"] == "REFUTED" else "which is not certified here (no CFL bound claimed)" if c is None
              else f"which is not certified here (checks.monotonicity {mono['status']})")
        rows.append(_row("H4", *words["H4"], NOT_CERTIFIED, NONE, "shockspeed.flux_lipschitz VERIFIED: F is locally "
                         f"Lipschitz by form (exact check); the step to Lipschitz on [min u0, max u0] goes through H5, "
                         f"{h5}, so it has no support",
                         short="H4 not certified (locally Lipschitz by form only; the argued step needs H5)"))
    else:
        rows.append(_row("H4", *words["H4"], ARGUED, BY_ARGUMENT, "shockspeed.flux_lipschitz VERIFIED: F is locally "
                         "Lipschitz by form (exact check); with H5 and H6 the values stay in [min u0, max u0], where "
                         "local means Lipschitz: that step is argued, not checked", argued_in=f"{SCOPE}, section 3, H4 "
                         "row"))
    lt = _lean(ev.get("monotonicity"), mono["status"])
    per_cell = ev.get("monotonicity", {}).get("guarantee", "").startswith("proven (Lean, per cell")
    if mono["status"] == "VERIFIED":
        rows.append(_row("H5", *words["H5"], CERTIFIED, EXACT, f"checks.monotonicity: {mono['claim']} "
                         f"(c = claims.monotone_cfl = {c}); {mono['detail']}", cfl_range=mono["claim"].partition(" for ")[2],
                         note="the measured Lean run has kernel-accepted theorems for each cell, but the cover of "
                              "the CFL region by the cells is exact Python, so no single Lean theorem states H5"
                         if per_cell and ev["monotonicity"]["accepted"] else None))
    elif mono["status"] == "REFUTED":
        rows.append(_row("H5", *words["H5"], REFUTED,
                         f"{LEAN} {_lean_text(lt, f'H5 under the claimed CFL c = {c}')}" if lt else EXACT,
                         f"checks.monotonicity REFUTED under the claimed c = {c}: {mono['detail']} (a smaller c is "
                         "not decided by this row)",
                         short=f"H5 fails under the claimed CFL c = {c} (checks.monotonicity REFUTED; counterexample "
                               "in the H5 row)", lean=lt and dict(lt, cited_in="assurance")))
    else:
        rows.append(_row("H5", *words["H5"], NOT_CERTIFIED, NONE,
                         f"checks.monotonicity {mono['status']}: {mono.get('detail', '')}",
                         short="H5 not certified: no CFL bound claimed (claims.monotone_cfl)" if c is None
                         else f"H5 not certified (checks.monotonicity {mono['status']})"))
    unread, tested = step_keys.unread_step(row), TESTED.get(slug, NO_STUDY)
    if unread:
        named = ", ".join(unread)
        rows = [dict(rows[0], reason=f"{rows[0]['reason']} No check reads {named}: the spec may describe another law or "
                     "step than the one the rows below name.")] + [_withheld(r, unread) for r in rows[1:]]
        tested = f"(about the step without {named}) {tested}" if slug in TESTED else tested
    sc, h5, h3 = res["shock_scope_monotone"], {r["id"]: r for r in rows}["H5"], _missing(rows, ("H3",))
    unsupported = _missing(rows, MAX_PRINCIPLE)
    rows.append(_row("H6", *words["H6"], PER_RUN, NONE, "a run's data and λ decide it (the solver link's cfl_bound "
                     f"line, for a fixed step); the extension to every step is argued for {h5.get('cfl_range')} (the H5 "
                     "row's range), through the maximum principle, which needs H2 and H5, not H3"
                     + (f" (the convergence theorem does, and {h3})" if h3 else "") if not unsupported else
                     "a run's data and λ decide it at the data (the solver link's cfl_bound line, for a fixed step); "
                     f"the extension to every step goes through H5's maximum principle, and {unsupported}"
                     + (f" ({step_keys.why(unread)})" if unread else "") + ", so it has no support for this scheme", argued_in=f"{SCOPE}, section 3, H6 row; {MAX_LEAN}" if not unsupported else None,
                     note=f"the spec's own shock-study cases (shockspeed.shock_scope_monotone): not decided: "
                     f"{step_keys.why(unread)}." if unread else
                     f"the spec's own shock-study cases (shockspeed.shock_scope_monotone): "
                     f"{sc['status']}: {_scope_detail(sc, row, c, rows)}. A note on the spec's study, not a hypothesis "
                     "of a run."))
    rows.append(_row("H7", *words["H7"], PER_RUN, NONE, "checks.update builds this update from the spec by "
                     "construction (not a check); for a run, the link's dt_variable and time_integrator lines. One "
                     "run is one Δx: no run decides the refinement itself."))
    rows.append(_row("H8", *words["H8"], PER_RUN, NONE, "the link's order, limiters and kernel_language lines."))
    rows.append(_row("H9", *words["H9"], PER_RUN, NONE, "the link's implied flux, riemann_solver and efix lines "
                     "(the vendored Riemann solver's fluctuations against the spec's flux)."))
    rows.append(_row("H10", *words["H10"], PER_RUN, NONE, "the link's data_class line; its reductions are argued",
                     argued_in=H10_REDUCTION))
    rows.append(_row("H11", *words["H11"], PER_RUN, NONE, "the link's bc and bc_certificate lines."))
    return {"slug": slug, "name": row["name"], "monotone_cfl": c, "hypotheses": rows,
            "verdict": verdict(rows, c), "tested": tested, "gaps": gaps(rows, c, unread)}


def with_theorem(scheme: dict, rec: dict) -> dict:
    """The scheme's report with H2 to H5, and H6's extension to every step, resting on the Lean theorem of `rec`
    (`spec_theorem`). It changes assurances and words, and one status: H4 from ARGUED to CERTIFIED. A scheme whose
    exact checks do not give H2, H3 and H5, or whose claimed bound is not the theorem's 1, is left as it is."""
    rows, c = {r["id"]: r for r in scheme["hypotheses"]}, scheme["monotone_cfl"]
    if [rows[h]["status"] for h in CONVERGENCE] != [CERTIFIED, CERTIFIED, ARGUED, CERTIFIED] or Fraction(str(c)) != 1:
        return scheme
    name = rec["theorem"].rpartition(".")[2]
    by = (f"{LEAN} {name} ({THEOREM_DIR}/GodunovSpec.lean.in), kernel-accepted for the flux Lean reads from the bytes "
          f"of this spec ({THEOREM_RECORD}); real arithmetic, no rounding")
    box = "for all real m <= M and lam > 0 with lam*max(|m|, |M|) <= 1"
    says = {
        "H2": "the spec gives this row a numerical flux F and no separate update; the update is defined from F in this "
              "form (docs/spec-format.md), so the form is a definition, not a finding. The theorem states what it "
              "gives: over any run of neighbouring cells the sum changes by -lam times F at the right end minus F at "
              "the left end",
        "H3": "F(u, u) = u^2/2 for every real u, and u^2/2 is the pde.flux Lean reads from the same bytes",
        "H4": "|F(a, b) - F(a', b')| <= max(|m|, |M|)*max(|a - a'|, |b - b'|) for a, b, a', b' in [m, M], every m <= "
              "M: Lipschitz on each box of states, not on all of R",
        "H5": f"{box}, the update is non-decreasing in each of its three arguments on [m, M]"}
    new = []
    for r in scheme["hypotheses"]:
        if r["id"] in says:
            r = {k: v for k, v in r.items() if k not in ("argued_in", "note", "lean")}
            r.update(status=CERTIFIED, assurance=by, lean={"theorem": rec["theorem"], "record": THEOREM_RECORD,
                                                           "cited_in": "assurance"},
                     reason=f"{says[r['id']]}. The exact check agrees: {rows[r['id']]['reason'].partition('; with H5')[0]}")
        elif r["id"] == "H6":
            r = {k: v for k, v in r.items() if k != "argued_in"}
            r["reason"] = ("a run's data and λ decide it at the data (the solver link's cfl_bound line, for a fixed "
                           f"step); the extension to every step is part of the {by}: {box}, from any data in [m, M] on "
                           "the whole line, every later step stays in [m, M], so lam*|u| <= 1 at every step")
        new.append(r)
    gone = [g for g in gaps(new, c) if not g.startswith("H6: ")]
    return dict(scheme, hypotheses=new, verdict=verdict(new, c), gaps=gone)


def verdict(rows: list, c) -> str:
    """The flux-level verdict line: H2-H5 (CONVERGENCE, H3 included even where H6's maximum principle does not need
    it) hold under c, or the hypotheses that fail or are not certified."""
    bad = [r for r in rows if r["id"] in CONVERGENCE and r["status"] in (REFUTED, NOT_CERTIFIED)]
    if not bad:
        h4 = {r["id"]: r["status"] for r in rows}["H4"]
        how = "H4 through an argued step" if h4 == ARGUED else "by one Lean theorem in real arithmetic, H4 on each box"
        return (f"flux-level hypotheses H2-H5 hold under CFL c = {c}, {how} (the run-level hypotheses are decided per "
                "run)")
    return ("theorem not shown to apply: " + "; ".join(r["short"] for r in bad) + ". A failed hypothesis does not by itself imply "
            "non-convergence: it means only that the cited theorem is not shown to cover this scheme.")


def report(spec: dict, sha: str, slugs: list, rows: list, reports: list, lean: dict, theorem: dict | None = None) -> dict:
    """`theorem` is `spec_theorem(sha)`: it regrades the one scheme it names."""
    schemes = [scheme_report(s, r, rep, lean) for s, r, rep in zip(slugs, rows, reports, strict=True)]
    if theorem:
        schemes = [with_theorem(s, theorem) if s["slug"] == theorem["scheme"] else s for s in schemes]
    return {"format": FORMAT, "generator": "physverify.spec.convergence", "label": "generated, untrusted: evidence "
            "that points at checks", "spec_sha256": sha, "system": spec["system"].get("slug"), "scope": SCOPE,
            "cited": CITED, "levels": {"spec": "decided from the spec (H1-H5)", "run": "decided per run by the "
            "solver link (H6-H11; H1 and H2 also have run lines)"},
            "schemes": schemes}


# ------------------------------------------------------------------ run mode (the link's verdicts, unchanged)

RUN_ARGUED = {"H6": f"{SCOPE}, section 3, H6 row (the CFL condition at every step, from the data)",
              "H10": H10_REDUCTION}


def _selected_row(spec: dict, slug: str) -> dict:
    from . import scheme_rows, slugs
    return scheme_rows(spec)[slugs(spec).index(slug)]


def required_for(spec: dict, slug: str, numerics: dict) -> dict:
    """The solver binding with `scheme` and `spec_scheme` taken from the selected row, plus
    dt_variable false. Only the selected row's claims.monotone_cfl can supply cfl_bound."""
    row = _selected_row(spec, slug)
    req = {**numerics["required"], "dt_variable": False}
    req.pop("cfl_bound", None)
    c = row.get("claims", {}).get("monotone_cfl")
    if c is not None:
        req["cfl_bound"] = str(Fraction(str(c)))
    selected = {k: row[k] for k in ("name", "pde", "scheme", "params") if k in row}
    return {k: numerics[k] for k in ("code", "solver", "riemann_solver")} | {
        "scheme": slug, "spec_scheme": selected, "required": req}


_SPEC_IDS = {h for h, level, _ in HYPOTHESES if level == "spec"}


def _run_hypotheses(scheme: dict) -> list:
    """Keep supplied spec rows by id and start each run decision from the current claim alone."""
    rows = [r for r in scheme["hypotheses"]
            if isinstance(r, dict) and isinstance(r.get("id"), str) and r["id"] in _SPEC_IDS]
    rows.extend(_row(h, level, text, PER_RUN, NONE, "") for h, level, text in HYPOTHESES if level == "run")
    return rows


def run_rows(scheme: dict, res: dict, hypothesis: dict, *, checked_cfl=None, theorem: dict | None = None) -> dict:
    """Apply the link's verdicts to H6-H11 and add its lines for H1 and H2. A refutation at the data takes
    precedence over any missing support for induction. The CLI supplies the selected spec's checked CFL
    premises. Without them, H6 is conditional on the supplied report's H2 and H5. With `theorem` (`spec_theorem` of the
    selected spec, never the supplied report) naming this scheme, H6's step to every time step is that theorem's."""
    if checked_cfl is None:
        _, h6_issue = c_mono(scheme)
        h6_issue = h6_issue or _h2_issue(scheme)
    else:
        _, h6_issue = checked_cfl
    lines: dict = {}
    for line in res["flux"] + res["verdicts"]:
        name = line.get("check", line.get("field"))
        lines.setdefault(hypothesis.get(name, "other") or "information", []).append(
            {"line": name, "verdict": line["verdict"], **({"value": line["value"]} if "value" in line else {}),
             **({"why": line["why"]} if "why" in line else {})})
    s = res["summary"]
    notes = {line["field"]: line.get("note", "") for line in res["verdicts"] if line["verdict"] == "UNRESOLVED"}
    out = dict(scheme, hypotheses=[])
    for r in _run_hypotheses(scheme):
        h, mine = r["id"], lines.get(r["id"], [])
        r = dict(r, link_lines=mine)
        bad = s["not met"].get(h)
        open_ = s["not decided"].get(h)
        if h in _SPEC_IDS:
            # Keep incomplete cached premises displayable.
            r = {"hypothesis": dict(H1="Scalar law", H2="Conservation form", H3="Consistency", H4="Lipschitz flux", H5="Monotonicity")[h],
                 "status": NOT_CERTIFIED, "assurance": NONE, "reason": f"Incomplete {h} row", **r}
        if h not in _SPEC_IDS:
            if bad:
                r.update(status=REFUTED, assurance=LINK, reason=f"fails for this run: {', '.join(bad)}"
                         + (f"; not decided by the link: {', '.join(open_)}" if open_ else ""))
            elif open_ or not mine:
                r.update(status=NOT_CERTIFIED, assurance=NONE, reason="not decided by the link: "
                         + (", ".join(open_) if open_ else "no line"))
            elif h == "H6" and h6_issue:
                r.update(status=NOT_CERTIFIED, assurance=NONE, reason="every link line holds at the data; the "
                         f"extension to every step has no support: {h6_issue}")
            elif h == "H6" and theorem and theorem["scheme"] == scheme.get("slug"):
                r.update(status=CERTIFIED, assurance=LINK, reason="every link line holds at the data; the step from "
                         f"the data to every step at this fixed λ is {theorem['theorem'].rpartition('.')[2]} "
                         f"({THEOREM_RECORD}), in real arithmetic on the whole line, not PyClaw's floating point")
            elif h in RUN_ARGUED and (h != "H10" or any(a.startswith("H10") for a in s["argued"])):
                r.update(status=ARGUED, assurance=BY_ARGUMENT, argued_in=RUN_ARGUED[h],
                         reason="every link line holds" + ("; " + "; ".join(a for a in s["argued"] if a.startswith(h))
                                                           if h == "H10" else
                                                           "; the step from the data to every step is argued"))
            else:
                r.update(status=CERTIFIED, assurance=LINK, reason="every link line holds"
                         + ("; one run is one Δx: the refinement itself is not decided" if h == "H7" else ""))
            if "fixed_schedule" in notes:
                if h == "H7":
                    r["reason"] += ". " + notes["fixed_schedule"]
                if h == "H6" and "cfl_bound" in notes:
                    r["reason"] += ". " + notes["cfl_bound"]
        else:
            r["level"] = "spec"
            r["run"] = (f"fails for this run: {', '.join(bad)}" if bad else
                        f"not decided by the link: {', '.join(open_)}" if open_ else
                        "the link's lines hold" if mine else "no link line")
        out["hypotheses"].append(r)
    out["run"] = {"summary": s["text"], "verdict": s["verdict"], "exit": res["exit"], "decided_by": BY_CITED,
                  "information": lines.get("information", []), "other": lines.get("other", [])}
    return out


# H7v: the per-step CFL check on the run's logged accepted steps. A row of its own next to H7, run mode only; it
# changes no other row, no verdict and no exit code.
H7V = ("H7v", "run", "Per-step CFL on the run's accepted steps: c_n = Δt_n/Δx · sup|f'| over [min u^n, max u^n] ≤ "
                     "cfl_max and < the H5 bound at every accepted step n, Δt_n as the run took it (variable Δt "
                     "included).")
LOGGED = ("exact check (exact on the logged accepted steps: Fraction arithmetic on the run's recorded floats, "
          "physverify/solvers/hypotheses.py per_step_cfl; not Lean)")
NOT_COVERED = ("H7v checks only the CFL inequalities on logged accepted steps. It leaves H7 unchanged and establishes "
               "neither variable-step convergence nor the H10 and H11 conditions for variable steps.")


def _approx(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator} (≈ {float(x):.17g})" if x.denominator != 1 else str(x)


def _premise(scheme: dict, hid: str, recheck: dict | None, accepted: tuple = ()) -> tuple:
    """The one `hid` row of a supplied report, or why it cannot be used. With a recheck its status must agree; with
    `accepted` its status must be one of these; with either it must be a spec-level row."""
    rows = [r for r in scheme["hypotheses"] if isinstance(r, dict) and r.get("id") == hid]
    if len(rows) != 1:
        return None, f"expected one {hid} row, found {len(rows)}"
    row = rows[0]
    if recheck is not None:
        status = recheck["status"]
        expected = {C.VERIFIED: CERTIFIED, C.REFUTED: REFUTED}.get(status, NOT_CERTIFIED)
        if row.get("status") != expected:
            return None, f"reported {hid} status disagrees with the {FLUX_CHECKS[hid]} recheck ({status})"
    if (recheck is not None or accepted) and row.get("level") != "spec":
        return None, f"expected a spec-level {hid} row"
    if accepted and row.get("status") not in accepted:
        return None, f"{hid} is {row['status']}" if "status" in row else f"{hid} has no status"
    return row, None


def _h2_issue(scheme: dict, recheck: dict | None = None) -> str | None:
    h2, why = _premise(scheme, "H2", recheck)
    if why:
        return why
    if h2.get("status") != CERTIFIED:
        return f"H2 is {h2.get('status', 'absent')}, so conservation form is not established"
    return None


def c_mono(scheme: dict, *, recheck: dict | None = None) -> tuple:
    """Read a supplied H5 bound. With a recheck, require the same status and inequality before reading its end."""
    h5, why = _premise(scheme, "H5", recheck)
    if why:
        return None, why
    text = h5.get("cfl_range")
    lhs, _, rhs = text.partition("<=") if isinstance(text, str) else ("", "", "")
    if recheck is not None and recheck["status"] == C.VERIFIED:
        condition = recheck["claim"].partition(" for ")[2].partition("<=")[0]
        if lhs.strip() != condition.strip():
            return None, "H5 cfl_range does not state the verified CFL condition"
    if h5.get("status") != CERTIFIED:
        return None, f"H5 is {h5.get('status', 'absent')} with no certified CFL range, so there is no monotone bound"
    if re.fullmatch(r"\d+(?:\.\d+|/\d+)?", rhs.strip()):
        try:
            bound = Fraction(rhs)
            if bound > 0:
                return bound, None
        except (ValueError, ZeroDivisionError):
            pass
    return None, "H5 cfl_range has no valid positive CFL bound"


def _guarded(check, row: dict) -> dict:
    from .. import schemes
    raw = schemes._run(check, row)
    result, = schemes._nonempty(row, schemes._on_the_domain(row, raw))
    return result


def _checked_h5(row: dict, slug: str, reports: list) -> tuple:
    """Validate the selected scalar row and recheck H5. The report can veto the bound but cannot supply it."""
    from .. import limits, schemes
    if len(reports) != 1 or reports[0].get("slug") != slug or reports[0].get("name") != row["name"]:
        return None, f"expected one matching H5 report for {slug}"
    try:
        names = row["named_claims"]
        schemes.claims.validate(names)
        if schemes.systems.is_system(row) or (names and set(names) <= schemes.CLASS_ONLY.keys()):
            return None, f"H5 for {slug} requires a scalar scheme"
        unread = step_keys.unread_step(row)
        if unread:
            return None, f"H5 for {slug} is not certified: {step_keys.why(unread)}"
        why = schemes.undefined(row)
        if why:
            return None, f"H5 for {slug} is undefined: {'; '.join(why)}"
        mono = _guarded(C.monotonicity, row)
        cached, why = c_mono(reports[0], recheck=mono)
        if mono["status"] != C.VERIFIED or why:
            return None, why
        bound = limits.fraction(row["claims"]["monotone_cfl"])
    except (ValueError, TypeError, KeyError, ArithmeticError, RecursionError) as exc:
        return None, f"H5 check for {slug} refused: {exc}"

    if bound <= 0 or cached != bound:
        return None, f"reported H5 does not match {slug}'s verified CFL bound {bound}"
    return bound, None


def _checked_cfl(spec: dict, slug: str, reports: list) -> tuple:
    """Return the H5 result for H7v and any obstacle to H6's induction on the same validated row."""
    row = exact_numbers(_selected_row(spec, slug))
    h5 = _checked_h5(row, slug, reports)
    if h5[1]:
        return h5, h5[1]
    try:
        return h5, _h2_issue(reports[0], _guarded(C.conservation, row))
    except (ValueError, TypeError, KeyError, ArithmeticError, RecursionError) as exc:
        return h5, f"H2 check for {slug} refused: {exc}"


def per_step_row(scheme: dict, config: dict, flux: str) -> dict:
    """Compare the logged steps conditional on the supplied H5. The CLI checks H5 against the input spec."""
    return _per_step_row(config, flux, *c_mono(scheme))


def _per_step_row(config: dict, flux: str, mono: Fraction | None, why: str | None) -> dict:
    """H7v on the logged accepted steps, even when PyClaw misses an output time."""
    from ..solvers import hypotheses as Hy
    from ..solvers import pyclaw_step as S
    row = lambda status, assurance, reason, **kw: _row(*H7V, status, assurance, reason, **kw)
    speed, fwhy = Hy.flux_speed(flux)
    p, reasons = S.step_log_params(config)
    reasons = [w for w in (why, fwhy if speed is None else None) if w] + reasons
    if reasons:
        return row(NOT_CERTIFIED, NONE, "per-step CFL check not decided: " + "; ".join(reasons) + f". {NOT_COVERED}")
    try:
        r = S.logged_run(p, flux, keep_cells=True)
    except Exception as e:       # PyClaw's own refusals (a fixed dt that does not divide, CFL too large) and ours
        return row(NOT_CERTIFIED, NONE, f"per-step CFL check not decided: the logged run raised {type(e).__name__}: "
                   f"{e}. {NOT_COVERED}")
    c_max = Fraction(p["cfl_max"])  # Use the exact binary64 value, as for the logged dt, dx and speeds.
    c = Hy.per_step_cfl(r["log"], r["dx"], c_max, mono)
    c0 = Hy.per_step_cfl(r["log"], r["dx"], c_max, mono, s0=r["s0"])
    log = {"dx": str(r["dx"]), "s0": str(r["s0"]), "accepted": r["accepted"], "rejected": r["rejected"],
           "steps": [[str(dt), str(s)] for dt, s in r["log"]], "clock": float(r["t"]), "complete": r["complete"],
           "missed_outputs": r["missed_outputs"], "final": [float(v).hex() for v in r["final"]]}
    scope = "" if r["complete"] else f"{r['incomplete_reason']}. "
    if c["holds"] is None:
        return row(NOT_CERTIFIED, NONE, f"per-step CFL check not decided: {c['why']}. {scope}{NOT_COVERED}", step_log=log)
    plural = lambda n, word: f"{n} {word}" + ("" if n == 1 else "s")
    nums = (f"{plural(r['accepted'], 'accepted step')}, {plural(r['rejected'], 'rejected attempt')} (not logged); Δx = {_approx(r['dx'])}; "
            f"k_- = min Δt_n = {_approx(c['k_minus'])}, k_+ = max Δt_n = {_approx(c['k_plus'])}, max c_n = "
            f"{_approx(c['max_c'])}, ε = c_mono - max c_n = {_approx(c['eps'])}; initial hull: s_0* = sup|f'| over "
            f"[min u^0, max u^0] = {_approx(r['s0'])}, max c_n* = max Δt_n/Δx · s_0* = {_approx(c0['max_c'])}, "
            f"ε* = c_mono - max c_n* = {_approx(c0['eps'])} (c_max = cfl_max = {_approx(c_max)}, c_mono = {mono}, "
            f"the H5 row's bound)")
    per = {k: str(c[k]) for k in ("k_minus", "k_plus", "max_c", "eps")}
    per.update(s0=str(r["s0"]), max_c_star=str(c0["max_c"]), eps_star=str(c0["eps"]))
    if c["holds"] and c0["holds"]:
        return row(CERTIFIED, LOGGED, f"per-step CFL check passed, exact on the logged accepted steps, with the "
                   f"step's own speed s_n and with the initial-hull speed s_0*: {nums}. {scope}{NOT_COVERED}",
                   per_step=per, step_log=log)
    w, which = (c["witness"], "s_n") if not c["holds"] else (c0["witness"], "s_0*")
    star = "" if which == "s_n" else "*"
    return row(REFUTED, LOGGED, f"per-step CFL check failed at accepted step n = {w['n']} with speed {which}: Δt_n = "
               f"{_approx(w['dt'])}, {which} = {_approx(w['s'])}, c_n{star} = {_approx(w['c'])}, {w['fails']}; "
               f"{nums}. {scope}{NOT_COVERED}", per_step=per, step_log=log,
               witness=dict({k: str(v) for k, v in w.items()}, speed=which))


def with_per_step(scheme: dict, config: dict, flux: str, *, checked_h5=None) -> dict:
    """The run-mode scheme report with the H7v row inserted right after H7 (nothing else changes)."""
    rows = list(scheme["hypotheses"])
    at = next(i for i, r in enumerate(rows) if r["id"] == "H7") + 1
    h7v = per_step_row(scheme, config, flux) if checked_h5 is None else _per_step_row(config, flux, *checked_h5)
    return dict(scheme, hypotheses=rows[:at] + [h7v] + rows[at:])


BY_CITED, BY_OURS = "the cited theorem", "our bound"    # run["decided_by"]


def with_jump_route(scheme: dict, res: dict, checked_cfl: tuple, supplied: dict) -> dict:
    """The report of a run, with our bound for one jump in run["route"] (clawpack.jump_route, on the H7v row's step log)
    once H1-H5, H8 and H9 hold as for the fixed step and the link found the flux to be Godunov's for Burgers. When the route
    holds it decides, for a fixed and a variable step: the run's summary and verdict are the route's, run["fixed_step"]
    keeps the link's, and run["covered_to"] and run["reached_T"] say how far. `reached_T` is the route's: whether our bound
    covers the requested T. It rests on the exact sum of the accepted steps and one tolerance (clawpack.jump_route), never
    on PyClaw's float clock. The exit code is 0 if reached_T, and 3 (undecided, for the run as asked) when the run is covered
    up to an earlier time. One exception: a fixed-step run whose steps end before T and that the cited theorem covers (exit
    0) keeps the link's summary, verdict and exit, with the route beside them, because the route covers less than was asked.
    run["decided_by"] is BY_OURS or BY_CITED. When the route is refused nothing changes. No row
    changes: H6, H7, H10 and H11 are the cited theorem's. dt_variable not read: unchanged. H9 with efix=False: the route
    takes the run for data of one sign, where it is the run with the fix (clawpack.same_run_without_fix), and only if
    the flux with the fix is the spec's. H2, H3 and H4 are read by H6's rule (_premise) from `supplied`, the spec-level
    report behind `scheme`: run_rows sets every level to spec and fills in what a row lacks."""
    from ..solvers import clawpack as K
    known, variable, _ = K._variable(res["config"])
    if known != "ok":
        return scheme
    h7v = next(r for r in scheme["hypotheses"] if r["id"] == "H7v")
    s, (h5, issue) = res["summary"], checked_cfl
    mine = {"H6": ["cfl_bound"], "H7": ["dt_variable=True"], "H10": ["data_class"], "H11": ["bc_certificate"]}  # the route's own
    with_fix = res.get("implied_flux_with_fix") == "PASS" and K.same_run_without_fix(res["config"])
    if with_fix:
        mine["H9"] = [x for x in s["not met"].get("H9", []) if x == "efix=False" or x.startswith("implied flux fails")]
    reasons = [f"{h} {word}: {', '.join(left)}" for word, lines in (("not met", s["not met"]), ("not decided", s["not decided"]))
               for h in lines for left in [[x for x in lines[h] if x not in mine.get(h, [])]] if left]
    accepted = {"H2": (CERTIFIED,), "H3": (CERTIFIED,), "H4": (CERTIFIED, ARGUED)}
    reasons += [why for h, ok in accepted.items() for why in [_premise(supplied, h, None, ok)[1]] if why]
    reasons += [issue] * (issue not in reasons) if issue else [] if h5[0] is not None else ["no checked H5 bound"]
    if not with_fix and not any(ln["check"] == "implied flux" and ln["verdict"] == "PASS" for ln in res["flux"]):
        reasons.append("the flux is not shown to be Godunov's for Burgers")
    route = K.jump_route(res["config"], h7v.get("step_log"), h7v.get("reason", ""))
    if reasons or route["verdict"] != "HOLDS":
        kept = {k: route[k] for k in ("by", "argued", "numbers") if k in route}
        return dict(scheme, run=dict(scheme["run"], route={**kept, "verdict": "REFUSED", "reasons": reasons + route["reasons"]}))
    old = scheme["run"]
    if not variable and not route["reached_T"] and old["exit"] == 0:
        return dict(scheme, run=dict(old, route=route))
    return dict(scheme, run=dict(old, summary=route["text"], verdict="COVERED", exit=0 if route["reached_T"] else 3,
                                 decided_by=BY_OURS, covered_to=route["covered_to"], reached_T=route["reached_T"], route=route,
                                 fixed_step={k: old[k] for k in ("summary", "verdict", "exit")}))


# ------------------------------------------------------------------ markdown

def _cell(x) -> str:
    return str(x).replace("|", "\\|").replace("\n", " ")


def _decided(run: dict, holds: bool) -> str:
    """Which of the two results gave the run's verdict and exit code, and what that one says."""
    if run.get("decided_by") == BY_OURS:
        at_T = run["reached_T"]
        return ("**Decided by our bound.** It bounds the error on this grid by an explicit number, in real arithmetic, up to " +
                ("the requested time T" if at_T else "the time the accepted steps reach") + ". This check is of this grid only. The same "
                "formula holds on any other grid whose run meets the same conditions; those runs were not checked. " +
                ("The bound covers T, so the exit code is 0." if at_T else
                 "The accepted steps add up to less than T and the bound does not cover T, so the exit code is 3."))
    return ("**Decided by the cited theorem.** Where its hypotheses hold it says that the scheme converges as Δx → 0; it bounds no "
            "error on this grid." + (" Our bound holds, but only up to a time before T, so it does not take the place of the "
                                     "cited result." if holds else ""))


def render(rep: dict, head: str = "") -> str:
    c = rep["cited"]
    out = [head + f"# Convergence report: {rep['system']}", "",
           f"Generated from the spec, untrusted: evidence that points at checks; the hypotheses and their wording are "
           f"those of {rep['scope']} (section 3). Statuses: CERTIFIED (by the check named), REFUTED (the check named "
           "refuted the hypothesis), NOT CERTIFIED (no support either way, with the reason), ARGUED (the step is an argument, in the file named), INPUT, decided per run. Assurance: a Lean "
           "theorem (named only when the kernel accepted a theorem of exactly that property, or of its negation, "
           "which the row then says, for an equal row), an "
           "exact check, argued, input, or not certified.", "",
           f"## Theorem: {c['label']}", "", f"- {c['K']}", f"- {c['CM']}", ""]
    out += [f"- Provenance: {p}" for p in c["provenance"]] + [f"- Source: {c['source']}.", ""]
    out += ["## Flux-level verdicts", "", "| scheme | verdict |", "|---|---|"]
    out += [f"| {s['slug']} | {_cell(s['verdict'])} |" for s in rep["schemes"]] + [""]
    for s in rep["schemes"]:
        out += [f"## {s['slug']}", "", f"{s['name']}", "", f"**Verdict:** {s['verdict']}", ""]
        if "run" in s:
            run, route = s["run"], s["run"].get("route", {})
            holds = route.get("verdict") == "HOLDS"
            ours = ["**Run, our bound for one jump:** " + (f"{route['text']}." if holds else
                    f"NOT COVERED: {'; '.join(route['reasons'])}."), ""] if route else []
            cited = [f"**Run, the cited theorem (the solver link's summary, unchanged):** "
                     f"{run.get('fixed_step', run)['summary']}", ""]
            out += (ours + cited if holds else cited + ours) + [_decided(run, holds), ""]
        out += ["| # | level | hypothesis | status | assurance | reason |", "|---|---|---|---|---|---|"]
        for r in s["hypotheses"]:
            parts = [r["reason"]] + [f"{label}: {r[k]}" for k, label in
                                     (("argued_in", "Argued in"), ("note", "Note"), ("run", "Run")) if k in r]
            why = " ".join(p if p.endswith(".") else p + "." for p in parts)
            out.append(f"| {r['id']} | {r['level']} | {_cell(r['hypothesis'])} | {r['status']} | "
                       f"{_cell(r['assurance'])} | {_cell(why)} |")
        out.append("")
        if "run" in s:
            out += ["Link lines (verdicts as the link gives them):", ""]
            for r in s["hypotheses"]:
                for ln in r.get("link_lines", []):
                    out.append(f"- {r['id']} {ln['line']}: {ln['verdict']}"
                               + (f" (value {ln['value']!r})" if "value" in ln else ""))
            for ln in s["run"]["information"] + s["run"]["other"]:
                out.append(f"- (decides no hypothesis) {ln['line']}: {ln['verdict']}")
            out.append("")
        out += [f"**TESTED:** {s['tested']}", "", "**Gaps:**", ""] + [f"- {g}" for g in s["gaps"]] + [""]
    return "\n".join(out)


# ------------------------------------------------------------------ generator hook and command line

def artifacts(spec: dict, sha: str, head: str, slugs: list, rows: list, reports, statements) -> list:
    """(name, thunk) for convergence_report.json and .md; `reports` and `statements` are thunks shared with
    lean_statements.md, so the checker runs once."""
    import functools

    from . import dump

    @functools.cache
    def rep():
        return report(spec, sha, slugs, rows, reports(), lean_evidence(slugs, rows, statements()),
                      spec_theorem(sha))
    return [("convergence_report.json", lambda: dump(rep())),
            ("convergence_report.md", lambda: render(rep(), head).encode())]


def _spec_level(spec_path: Path, data: bytes, fresh: bool) -> dict:
    from . import loads, scheme_rows, sha256
    spec = loads(data)
    committed = spec_path.parent / "generated" / spec["system"]["slug"] / "convergence_report.json"
    # A stored report of a spec with an unread key can be older than the rule: recompute it.
    if not fresh and committed.is_file() and not any(step_keys.unread_step(r) for r in scheme_rows(spec)):
        rep = json.loads(committed.read_text())
        if rep.get("spec_sha256") == sha256(data):
            return rep
    from . import artifacts as all_artifacts
    return json.loads(dict(all_artifacts(data))["convergence_report.json"]())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m physverify.spec.convergence")
    ap.add_argument("spec")
    ap.add_argument("--scheme")
    ap.add_argument("--run")
    ap.add_argument("--function")
    ap.add_argument("--arg", action="append", metavar="NAME=VALUE")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fresh", action="store_true")
    a = ap.parse_args(argv)
    if a.run and not a.scheme:
        ap.error("--run needs --scheme")
    if a.arg and not a.run:
        ap.error("--arg needs --run")
    from . import loads, numerics_config, slugs
    path = Path(a.spec)
    data = path.read_bytes()
    try:
        spec = loads(data)
        if a.run:
            if a.scheme not in slugs(spec):
                ap.error(f"no scheme {a.scheme!r} in {a.spec}")
            required = required_for(spec, a.scheme, numerics_config(spec))
            row = required["spec_scheme"]
            if not isinstance(row["pde"].get("flux"), str):
                ap.error("run mode requires a scalar system.pde.flux string")
            if not isinstance(row["scheme"], dict) or not isinstance(row.get("params", {}), dict):
                ap.error("run mode requires scheme and any params to be objects")
            if "numerical_flux" in row["scheme"] and not isinstance(row["scheme"]["numerical_flux"], str):
                ap.error("run mode requires a scalar numerical_flux string")
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError, RecursionError) as exc:
        ap.error(f"invalid spec, solver binding or CFL claim: {exc}")
    rep = _spec_level(path, data, a.fresh)
    if a.scheme:
        rep = dict(rep, schemes=[s for s in rep["schemes"] if s.get("slug") == a.scheme])
        if not rep["schemes"]:
            ap.error(f"no scheme {a.scheme!r} in {a.spec}")
    code = 0
    if a.run:
        from ..solvers import clawpack as K
        try:
            res = K.link(a.run, required, a.function, K.parse_arguments(a.arg))
        except K.SetupArgumentError as exc:
            ap.error(str(exc))
        told = {"arguments": res["config"]["arguments"]} if a.arg else {}
        cfl = _checked_cfl(spec, a.scheme, rep["schemes"])
        current = run_rows(rep["schemes"][0], res, K.HYPOTHESIS, checked_cfl=cfl,
                           theorem=spec_theorem(hashlib.sha256(data).hexdigest()))
        current = with_per_step(current, res["config"], spec["system"]["pde"]["flux"], checked_h5=cfl[0])
        current = with_jump_route(current, res, cfl, rep["schemes"][0])
        rep = dict(rep, run={"setup": a.run, "required": required, **told}, schemes=[current])
        code = current["run"]["exit"]
    if a.json:
        print(json.dumps(rep, indent=1, ensure_ascii=False, sort_keys=True))
    else:
        if a.run:
            req = required["required"]
            bound = f"cfl_bound = {req['cfl_bound']}" if "cfl_bound" in req else "no cfl_bound claimed"
            print(f"Run mode: {a.run}; solver binding with {a.scheme} selected, dt_variable = false, "
                  f"{bound} for {a.scheme}: {json.dumps(req, sort_keys=True)}\n")
            if a.arg:
                print("Arguments of the setup function:\n" + "".join(f"- {x}\n" for x in K.argument_lines(res["config"])))
        print(render(rep))
    return code


if __name__ == "__main__":
    sys.exit(main())
