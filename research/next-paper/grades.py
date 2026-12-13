"""Counts for research/next-paper/inventory.md: every VERIFIED verdict of a store, its assurance level (exactly as
tools/sign_cover.py levels it for ASSURANCE.md), the claim theorems on record for it, and its grade.

Usage: uv run python research/next-paper/grades.py [--store PATH] [--units]   (default: MAIN_STORE, then PAPER_STORE;
--units also lists every VERIFIED verdict but the G1 consistent and conservative ones, one row per verdict)

Read-only: it imports tools/sign_cover.py and the stores, regenerates the claim-theorem statements the way the
ASSURANCE tables do (so a record counts only if its sha matches today's statement text) and prints markdown. It writes
nothing and runs no Lean.

Grades (the rules below are the team's judgement, written down so that the counts are reproducible):
  G1  a Lean theorem of the claim itself (statement in the spec's own variables, accepted, standard axioms only);
  G2  a Lean theorem plus a step done by hand, in Python or cited from the literature (the step is printed);
  G3  no Lean theorem for this verdict.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_spec = importlib.util.spec_from_file_location("sign_cover_ro", ROOT / "tools" / "sign_cover.py")
sc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sc)

# claim kinds whose Lean statement carries `0 < lam` in front of the claimed nu range (lean_cert.positivity_statement,
# lean_cert._tvd_head): where the range contains nu = 0 the statement is narrower than the claim by that endpoint
LAM_POSITIVE_KINDS = ("positive_under_cfl", "tvd_under_cfl")


def nu_range(kind: str, spec: dict) -> tuple[Fraction, Fraction] | None:
    from physverify import schemes
    from physverify.schemes import checks, limiters
    spec = schemes.exact_numbers(spec)
    if kind == "positive_under_cfl":
        return tuple(Fraction(x) for x in spec["claims"]["positive_cfl"])
    if kind == "tvd_under_cfl":
        return tuple(Fraction(x) for x in limiters._tvd_range(spec))
    return None


def lam_divides(spec: dict) -> bool:
    """True if the scalar update H divides by an expression in lam (then H is undefined at lam = 0)."""
    from physverify import schemes
    from physverify.expr import variables
    from physverify.schemes import checks
    seen, todo = set(), [checks.update(schemes.exact_numbers(spec))]
    while todo:
        e = todo.pop()
        if id(e) in seen:
            continue
        seen.add(id(e))
        if (e.kind == "div" and "lam" in variables(e.args[1])) or (e.kind == "powi" and e.q < 0
                                                                     and "lam" in variables(e.args[0])):
            return True
        todo.extend(e.args)
    return False


def grade(kind: str, level: str, uid: str, claim_thm: dict, spec: dict | None) -> tuple[str, str]:
    """(grade, the step outside Lean or '') of one VERIFIED verdict."""
    if level == "Lean, whole statement":
        if kind in LAM_POSITIVE_KINDS and spec is not None:
            lo, hi = nu_range(kind, spec)
            if lo <= 0 <= hi:
                why = ("H divides by lam, so undefined at lam = 0" if lam_divides(spec)
                       else "at lam = 0, H = u_i (by hand)")
                return "G2", f"nu = 0 endpoint of the claimed range not stated (lam > 0 assumed); {why}"
        return "G1", ""
    if level in ("Lean, whole domain (new)", "Lean, per cell + cover in Python"):
        st = claim_thm.get(uid, {}).get("status")
        if kind == "selects_entropy_solution":
            return "G2", "Crandall-Majda (1980) cited, not in Lean (on Lean monotonicity, conservation, consistency)"
        if kind == "monotone_under_cfl":
            return ("G1", "") if st == "accepted" else ("G2", "per-cell facts to H non-decreasing, by hand")
        if kind == "local_max_principle_under_cfl":
            return ("G1", "") if st == "accepted" else ("G2", "cover argument in Python")
        if kind == "positive_depth_under_cfl":
            return ("G2", "one time step only, induction over n not proved") if st == "accepted" else \
                ("G2", "cover argument in Python; one time step only")
        return "G2", "cover argument in Python"
    if level == "coefficient identities Lean-checked":
        return "G2", "series model, clearing and truncation argument in Python (reconstruction_lean.py docstring)"
    return "G3", ""


def claim_theorems(store: dict) -> dict:
    """{claim kind: {unit id: status entry}}: the claim theorem on record per unit, matched by the sha of today's text
    (gluing `<tag>_monotone3`, tvd_harten `<tag>_local_max_principle`, depth `<tag>_positive_depth`)."""
    load = lambda p: json.loads(p.read_text()) if p.exists() else {"theorems": {}}
    glue = sc.gluing_status(store, load(sc.GLUE_RESULTS))
    harten = sc.harten_status(store, load(sc.HARTEN_RESULTS))
    depth = sc.depth_status(store, load(sc.DEPTH_RESULTS))
    return {"monotone_under_cfl": glue, "selects_entropy_solution": glue,
            "local_max_principle_under_cfl": harten, "positive_depth_under_cfl": depth}


def report(path: Path | None) -> str:
    path, store, whole, rows = sc.level_rows(path)
    thm = claim_theorems(store)
    rows_v = []
    for uid, rec in store["specs"].items():
        for v in rec.get("claims", []):
            if v["verdict"] != "VERIFIED":
                continue
            ok = sc.lifted(store, uid, v) and whole.get(uid, (False,))[0]
            rows_v.append((uid, v.get("kind") or v["claim"], sc.level(v, ok)))
    need = {uid for uid, k, lv in rows_v if k in LAM_POSITIVE_KINDS and lv == "Lean, whole statement"}
    specs = sc.unit_specs(need)
    graded = []
    for uid, kind, lv in rows_v:
        g, step = grade(kind, lv, uid, thm.get(kind, {}), specs.get(uid))
        graded.append((kind, lv, g, step, uid, thm.get(kind, {}).get(uid, {}).get("name")))
    out = [f"## {path.relative_to(ROOT)}", "",
           f"{len(store['specs'])} units, {sum(len(r.get('claims', [])) for r in store['specs'].values())} verdicts, "
           f"{len(graded)} VERIFIED.", "",
           "| grade | VERIFIED verdicts |", "|---|---:|"]
    per_grade = Counter(g for _, _, g, _, _, _ in graded)
    out += [f"| {g} | {per_grade[g]} |" for g in ("G1", "G2", "G3")] + [f"| total | {len(graded)} |", ""]
    out += ["| claim kind | level | grade | step outside Lean | VERIFIED | claim theorems on record |",
            "|---|---|---|---|---:|---|"]
    groups = defaultdict(list)
    for kind, lv, g, step, uid, name in graded:
        groups[kind, lv, g, step].append(name)
    for (kind, lv, g, step), names in sorted(groups.items()):
        named = sorted({n for n in names if n})
        out.append(f"| {kind} | {lv} | {g} | {step or '-'} | {len(names)} | {', '.join(named) or '-'} |")
    out.append("")
    if "--units" in sys.argv:
        out += ["| claim kind | grade | unit | claim theorem |", "|---|---|---|---|"]
        out += [f"| {kind} | {g} | {uid} | {name or '-'} |" for kind, lv, g, step, uid, name in sorted(graded)
                if (kind, g) not in (("conservative", "G1"), ("consistent", "G1"))]
        out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    pn = sc._paper_numbers()
    if "--store" in sys.argv:
        p = Path(sys.argv[sys.argv.index("--store") + 1])
        paths = [p if p.is_absolute() else (ROOT / p)]
    else:
        paths = [pn.MAIN_STORE, pn.PAPER_STORE]
    print("\n".join(report(p.resolve()) for p in paths))
