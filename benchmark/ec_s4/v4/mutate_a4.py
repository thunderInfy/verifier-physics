"""Reader v4, A4 mutation round (entry 20261211T103408Z, part 10): hand-made mutants of overload_a4.py, each run on
the A4 toys (run_toys_a4.py --one v4a4 a4 MODULE_DIR, in a subprocess). A mutant is killed when some toy's checks
differ from the unmutated module's (or the run crashes); a mutant no toy kills is a survivor, reported with what it
means. No toy is added after the results.

    uv run python benchmark/ec_s4/v4/mutate_a4.py      # out/a4/A4_MUTATION.md, out/a4/a4_mutation.json
    uv run python benchmark/ec_s4/v4/mutate_a4.py --out DIR [SET ...]   # amendment 20261211T201116Z part 6(a):
        DIR/a4_mutation.json (set a4) or DIR/a4_mutation_all.json (the sets given)
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "a4"
sys.path.insert(0, str(HERE))
import run_toys_a4 as RT  # noqa: E402

SRC = (HERE / "overload_a4.py").read_text(encoding="utf-8")
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")

# (id, what it breaks, old text, new text): each old text occurs exactly once in overload_a4.py
MUTANTS = [
    ("series_kept", "4(e): the M5 series acceptance kept (the O(eps^k) preference on)",
     'if how is not None and not any(a.get("kind") == "series" for a in scratch):', "if how is not None:"),
    ("thr_op_ignored", "4(d): `<=` read as `<` (the hypothesis always >= thr)",
     'near, far, hyp_op = then_s, else_s, (">=" if op == "<" else ">")', 'near, far, hyp_op = then_s, else_s, ">="'),
    ("thr_literal_check_off", "4(b): the literal test of thr dropped (a name read as thr)",
     'if rhs.kind == "num" and lhs.kind != "num":', 'if lhs.kind != "num":'),
    ("thr_ge_one_admitted", "4(c): thr >= 1 admitted for Q1",
     'if qk == "f2" and thr >= 1:', 'if qk == "f2" and thr >= 10:'),
    ("thr_zero_admitted", "4(b): thr = 0 admitted", "if thr <= 0:", "if thr < 0:"),
    ("reversed_admitted", "4(d): the reversed-switch refusal dropped",
     "if rf_equal(tree_rf(nv), exact):", "if False:"),
    ("wrong_as_exact", "4(d): a wrong log branch treated as exact",
     "is_exact = rf_equal(tree_rf(ft), exact)", "is_exact = True"),
    ("wrong_search_off", "7: a wrong log branch with a VERIFIED reading not sent to the L2 search",
     'if helpers and (r["verdict"] == "REFUTED" or wrong):', 'if helpers and r["verdict"] == "REFUTED":'),
    ("region_check_off", "7: the log-branch region check of the witness dropped", "ok = q.lo > lim", "ok = True"),
    ("margin_off", "7: the 2^-50 margin dropped", 'lim = Fraction(h["thr_value"]) * MARGIN',
     'lim = Fraction(h["thr_value"])'),
    ("mpmath_check_off", "7: the mpmath second evaluation ignored",
     "ok = (v > 0) == (lo > 0) and float(lo) - 1e-30 <= float(v) <= float(hi) + 1e-30", "ok = True"),
    ("q_list_open", "4(c): any switch quantity read as Q1",
     'raise Refuse("the switch quantity is not ((x - y)/(x + y))^2, |x/y - 1|, |y/x - 1| or |x - y|")',
     'return "f2"'),
    # near_check_off: its anchor (`if nd.kind in FORBIDDEN_NEAR:`) was deleted by amendment 20261211T201116Z, which
    # moved the rule into the allowlist; re-pointed there (that entry, part 6(a)): the series side not walked
    ("near_check_off", "4(a): loops etc. on the series side admitted",
     "    for side, series in ((near, True), (far, False)):", "    for side, series in ((far, False),):"),
    ("hd_dropped", "6: the domain hypothesis H_D dropped", "for b in sorted(used - stated):",
     "for b in sorted(set()):"),
    ("discharge_always", "6: every H_S call discharged", "(dis if pos <= stated else und).append(",
     "dis.append("),
    ("discharge_never", "6: no H_S call discharged", "(dis if pos <= stated else und).append(", "und.append("),
    ("narrow_unused", "7: a narrower stated domain alone does not make A4 used",
     "narrow = domain is not None and stated_positive(kind, domain) != set(DEFAULT_POSITIVE[kind])",
     "narrow = False"),
    ("gt0_guard_off", "5: the x > 0 guard rule off", "return _sqrt_gt0(src, fd, acc)", "raise e"),
    ("sqrt_hyp_not_recorded", "5: M2/M3 sqrt acceptances carry no H_S", 'if how.startswith(("M2", "M3")):',
     "if False:"),
    ("g0_off", "7: G0 not applied", 'if claim == "float" and (helpers or sqrts):', "if False:"),
    ("tags_on_g0_unknown", "7: A4 tags put on a G0 UNKNOWN",
     'return _with(r, rec | {"state": "G0", "g0": True}, verdict="UNKNOWN", code="G0", reason=G0_REASON)',
     'return _with(r, rec | {"state": "G0", "g0": True}, verdict="UNKNOWN", code="G0", reason=G0_REASON, '
     'tags=sorted(set(r["tags"]) | {TAG_SQRT} | {TAG_HELPER[h] for h in helpers}))'),
    ("helper_tag_off", "7: no [overload:package-math:<helper>] tag",
     '| {TAG_HELPER[h] for h in helpers}', "| set()"),
    ("refusal_text_replaced", "4(d): the A3' reason text replaced by A4's on refusal",
     "raise err                               # the A3' reason text stands",
     'raise PM.NotReduced(f"A4: {e}")'),
]

MEANING = {
    "region_check_off": "no toy has a refutation whose first nonzero residual involves a helper call outside its log "
                        "branch while the reader's witness is not already a Tadmor point in the log branch; the "
                        "check is exercised only through toys where it passes",
    "margin_off": "no toy has a helper call with q within 2^-50 (relative) of thr at a witness point",
    "mpmath_check_off": "the second evaluation agrees on every toy; no toy makes the interval evaluator wrong",
    "q_list_open": "every toy's switch quantity is in the closed list; no toy switches on another quantity "
                   "(e.g. (x - y)^2 or |log(x/y)|)",
    "narrow_unused": "every toy with a narrower stated domain also uses a package sqrt or helper; no toy states a "
                     "narrower domain on a flux with no A4 allowance",
    "refusal_text_replaced": "the mutation round does not rerun the frozen reader, so the toys' 'frozen reason kept' "
                             "checks are not evaluated here (they are in run_toys_a4.py's main run); no other check "
                             "reads the reason text of a refusal",
}


def mutate(dirpath: Path, old: str, new: str):
    assert SRC.count(old) == 1, old
    (dirpath / "overload_a4.py").write_text(SRC.replace(old, new), encoding="utf-8")


def run(module_dir=None, sets=("a4",)):
    got = {}
    for w in sets:
        try:
            rows = RT.sub("v4a4", w, module_dir)
        except subprocess.CalledProcessError as e:
            return None, (e.stderr or "")[-1500:]
        man = {t["id"]: t for t in json.loads((RT.SETS[w] / "MANIFEST.json").read_text())["toys"]}
        for g in rows:      # one set (as designed): the toy id; several (amendment 20261211T201116Z): set/id
            got[g["id"] if sets == ("a4",) else f"{w}/{g['id']}"] = RT.checks(man[g["id"]], g, None) \
                | {"_verdict": g["counted"]}
    return got, None


def main(sets=("a4",), out_dir=None, name="a4_mutation"):
    global OUT
    OUT = Path(out_dir) if out_dir else OUT
    base, err = run(sets=sets)
    assert base is not None, err
    out = []
    for mid, breaks, old, new in MUTANTS:
        with tempfile.TemporaryDirectory() as tmp:
            mutate(Path(tmp), old, new)
            got, err = run(tmp, sets=sets)
        if got is None:
            out.append({"id": mid, "breaks": breaks, "killed": True, "by": ["crash"], "crash": err})
            print(mid, "killed (crash)", flush=True)
            continue
        by = sorted(t for t in base if got[t] != base[t])
        out.append({"id": mid, "breaks": breaks, "killed": bool(by), "by": by,
                    "changes": {t: {"verdict": [base[t]["_verdict"], got[t]["_verdict"]],
                                    "checks_failed": sorted(k for k, v in got[t].items() if v is False)}
                                for t in by},
                    "meaning": MEANING.get(mid, "") if not by else ""})
        print(mid, "killed by" if by else "SURVIVES", by, flush=True)
    res = {"toys": len(base), "sets": list(sets), "baseline_failed_checks": {t: sorted(k for k, v in c.items() if v is False)
                                                         for t, c in base.items()
                                                         if any(v is False for v in c.values())},
           "mutants": out}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    render(res, name)


def render(res, name="a4_mutation"):
    """out/a4/A4_MUTATION.md from the record (`--render`: from out/a4/a4_mutation.json, the meanings re-read)."""
    out = res["mutants"]
    for r in out:
        if not r["killed"]:
            r["meaning"] = MEANING.get(r["id"], "")
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    base = range(res["toys"])
    L = ["# A4 mutation round (overload_a4.py)", "",
         f"{sum(r['killed'] for r in out)} of {len(out)} mutants killed by the {len(base)} toys of the sets "
         f"{', '.join(res.get('sets') or ['a4'])} (killed: some toy's "
         "checks differ from the unmutated module's, or the run crashes). Survivors are gaps of the toy set, "
         "reported; no toy was added after this run.", "",
         f"VERIFIED-UNDER in the changes below (reporting rule, amendment 20261211T134848Z part 5): {PHYSICAL}.", "",
         "| mutant | breaks | killed by | verdict changes |", "|---|---|---|---|"]
    for r in out:
        ch = "; ".join(f"{t}: {' -> '.join(v['verdict'])}" for t, v in (r.get("changes") or {}).items())
        L.append(f"| {r['id']} | {r['breaks']} | {', '.join(r['by']) if r['killed'] else 'SURVIVES'} | {ch} |")
    L += ["", "Survivors:"] + [f"- {r['id']}: {r['meaning']}" for r in out if not r["killed"]]
    (OUT / f"{name.upper()}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1:] == ["--render"]:
        render(json.loads((OUT / "a4_mutation.json").read_text()))
    elif sys.argv[1:2] == ["--out"]:
        # amendment 20261211T201116Z part 6(a): `--out DIR [SET ...]` (default set a4; the name says which)
        ss = tuple(sys.argv[3:]) or ("a4",)
        main(ss, sys.argv[2], "a4_mutation" if ss == ("a4",) else "a4_mutation_all")
    else:
        main()
