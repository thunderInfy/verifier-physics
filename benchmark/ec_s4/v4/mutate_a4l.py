"""Reader v4, A4 amendment (the helper body is read by an allowlist; entry 20261211T201116Z, part 6(d)): mutation
round on the allowlist. Hand-made mutants of overload_a4.py, each run on the A4, name-bound, executed-value and
allowlist toys (run_toys_a4.py --one v4a4 <set> MODULE_DIR, in a subprocess). A mutant is killed when some toy's checks
or counted verdict differ from the unmutated module's (or the run crashes); a mutant no toy kills is a survivor,
reported. No toy is added after the results.

    uv run python benchmark/ec_s4/v4/mutate_a4l.py      # out/a4/al/A4L_MUTATION.md, out/a4/al/a4l_mutation.json
    uv run python benchmark/ec_s4/v4/mutate_a4l.py --out DIR    # amendment 20261211T220131Z: with the a4s toys, to DIR
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "a4" / "al"
sys.path.insert(0, str(HERE))
import mutate_a4n as MN  # noqa: E402  (mutate / run helpers; its own MUTANTS are not used here)

SETS = ("a4", "a4n", "a4v", "a4l")
PHYSICAL = MN.PHYSICAL

# (id, the entry's rule it breaks, [(old text, new text)]): each old text occurs exactly once in overload_a4.py
MUTANTS = [
    ("al_lead_open", "2(c)/(e): a Lead right side admitted unread (main's behaviour)",
     [("            expr(s.args[1], lead_names, False)\n", "            pass\n")]),
    ("al_series_off", "2: the series side not walked",
     [("    for side, series in ((near, True), (far, False)):", "    for side, series in ((far, False),):")]),
    ("al_calls_open", "2(f): a call of any name admitted (its arguments not looked at)",
     [("                raise Refuse(f\"call to {f} at line {nd.line or '?'} (not in the A4 known-function list)"
       "{OUTSIDE}\")", "                return None")]),
    ("al_ssa_off", "2(d): a second assignment of a name admitted", [("        if n in names:\n", "        if False:\n")]),
    ("al_rettype_off", "2(a): a return-type annotation admitted",
     [("    if fd.rettype is not None:\n", "    if False:\n")]),
    ("al_abs_unjudged", "2(f): the package's abs not judged",
     [('            if f == "abs" and (src.funcs.get("abs")', '            if False and (src.funcs.get("abs")')]),
    ("al_defmacro_open", "2(a): any macro on the definition admitted",
     [("        if m[0] not in DEF_MACROS:\n", "        if False:\n")]),
]

MEANING = {"al_defmacro_open": "no toy puts a macro other than @inline on a helper definition (expected survivor, "
                               "entry part 6(d))"}


def main(sets=SETS):
    base, err = MN.run(sets=sets)
    assert base is not None, err
    out = []
    for mid, breaks, pairs in MUTANTS:
        with tempfile.TemporaryDirectory() as tmp:
            MN.mutate(Path(tmp), pairs)
            got, err = MN.run(tmp, sets=sets)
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
    res = {"toys": len(base), "sets": list(sets),
           "baseline_failed_checks": {t: sorted(k for k, v in c.items() if v is False)
                                      for t, c in base.items() if any(v is False for v in c.values())},
           "mutants": out}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "a4l_mutation.json").write_text(json.dumps(res, indent=1) + "\n")
    L = ["# A4 amendment mutation round (body allowlist; entry 20261211T201116Z part 6(d))", "",
         f"{sum(r['killed'] for r in out)} of {len(out)} mutants killed by the {res['toys']} toys of the sets "
         f"{', '.join(sets)} (killed: some toy's checks or counted verdict differ from the unmutated module's, or the "
         "run crashes). Survivors are gaps of the toy set, reported; no toy was added after this run.", "",
         f"Reporting rule (VERIFIED-UNDER, entry 20261211T134848Z part 5): {PHYSICAL}.", "",
         "| mutant | breaks | killed by | verdict changes |", "|---|---|---|---|"]
    for r in out:
        ch = "; ".join(f"{t}: {' -> '.join(v['verdict'])}" for t, v in (r.get("changes") or {}).items())
        L.append(f"| {r['id']} | {r['breaks']} | {', '.join(r['by']) if r['killed'] else 'SURVIVES'} | {ch} |")
    L += ["", "Survivors:"] + ([f"- {r['id']}: {r['meaning'] or 'no toy distinguishes it'}" for r in out
                                if not r["killed"]] or ["- none"])
    (OUT / "A4L_MUTATION.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--out"] and len(sys.argv) == 3:
        # amendment 20261211T220131Z part 4(b): the five A4 sets (with a4s), to DIR/a4l_mutation.json
        OUT = Path(sys.argv[2])
        main(SETS + ("a4s",))
    elif sys.argv[1:]:
        sys.exit(f"unknown arguments {sys.argv[1:]}")
    else:
        main()
