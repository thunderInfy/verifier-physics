"""Reader v4, A4 amendment (name-bound threshold, entry 20261211T134848Z, part 8): mutation round on the new rule.
Hand-made mutants of overload_a4.py, each run on the A4 toys and the amendment's toys (run_toys_a4.py --one v4a4
<set> MODULE_DIR, in a subprocess). A mutant is killed when some toy's checks or counted verdict differ from the
unmutated module's (or the run crashes); a mutant no toy kills is a survivor, reported with what it means. No toy is
added after the results.

    uv run python benchmark/ec_s4/v4/mutate_a4n.py      # out/a4/A4N_MUTATION.md, out/a4/a4n_mutation.json
    uv run python benchmark/ec_s4/v4/mutate_a4n.py --rerun-a4v   # the same 10 mutants on the A4, a4n and a4v toys
        (amendment 20261211T165642Z part 7): out/a4/A4N_MUTATION_R2.md, out/a4/a4n_mutation_R2.json
    uv run python benchmark/ec_s4/v4/mutate_a4n.py --rerun-a4l DIR   # the same 10 mutants on the A4, a4n, a4v and a4l
        toys (amendment 20261211T201116Z part 6(b)): DIR/A4N_MUTATION_R3.md, DIR/a4n_mutation_R3.json
    uv run python benchmark/ec_s4/v4/mutate_a4n.py --rerun-a4s DIR   # ... and the a4s toys (amendment
        20261211T220131Z part 4(b)): DIR/A4N_MUTATION_R4.md, DIR/a4n_mutation_R4.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "a4"
sys.path.insert(0, str(HERE))
import run_toys_a4 as RT  # noqa: E402

SRC = (HERE / "overload_a4.py").read_text(encoding="utf-8")
SETS = ("a4", "a4n")
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")

# (id, the entry's rule it breaks, [(old text, new text)]): each old text occurs exactly once in overload_a4.py
MUTANTS = [
    ("nb_count_off", "N1: the first assignment used, a second binding ignored",
     [("if len(admitted) > 1 or others:", "if False:"), ("    (a,) = admitted\n", "    a = admitted[0]\n")]),
    ("nb_order_off", "N1: an assignment after the switch admitted (every top-level statement searched)",
     [("_nb_threshold(fd, body, stmts[:i], z, tvars)", "_nb_threshold(fd, body, stmts, z, tvars)")]),
    ("nb_rhs_open", "N2: any right-hand side whose A4 expression tree is a constant admitted (e.g. oftype)",
     [('    if r.kind == "num":\n        lit = r\n',
       '    if r.kind == "num":\n        lit = r\n'
       '    elif _tree(r, {}, "\\0x", "\\0y", tvars)[0] == "c":\n'
       '        lit = J.Node("num", [_tree(r, {}, "\\0x", "\\0y", tvars)[1]])\n')]),
    ("nb_type_open", "N2: convert / T() with any type admitted",
     [("if conv not in tvars and conv not in FLOAT_TYPES:", "if False:")]),
    # nb_scope_off: its anchors (the N4 scope scan) were deleted by amendment 20261211T201116Z, whose allowlist
    # refuses those kinds; re-pointed there (that entry, part 6(b)): the scope-forming kinds admitted, not looked into
    ("nb_scope_off", "N4: let, for, comprehension, local/global/const, macro, closure parameter, nested function and "
                     "try not looked at",
     [('    """Refuse a node the allowlist does not hold: the cause names its kind and line."""\n',
       '    """Refuse a node the allowlist does not hold: the cause names its kind and line."""\n'
       '    if nd.kind in SCOPE_KINDS:\n        return None\n')]),
    ("nb_param_off", "N3: an argument or keyword name admitted",
     [("if n in {p.name for p in fd.params} | {p.name for p in fd.kwparams}:", "if False:")]),
    ("nb_value_decimal", "3: the hypothesis value read as the decimal text, not its rounding",
     [('val = round_float(v, "Float64" if info["kind"] == "float64" else "Float32")', "val = v")]),
    ("nb_float32_off", "3: convert / T() / f-literal to Float32 (or Float16) read as the Float64 value",
     [('if conv in ("Float32", "Float16"):', "if False:"),
      ('"Float64" if info["kind"] == "float64" else "Float32"', '"Float64"')]),
    ("nb_label_fields_off", "4: thr_name / thr_assign / thr_assign_where / thr_exact / thr_types dropped",
     [("extra = {k: nb[k] for k in NB_FIELDS}", "extra = {}")]),
    ("nb_switch_line", "4: thr_where set to the assignment's line instead of the switch's",
     [('"thr_where": f"{fd.file}:{c.line or s.line}"',
       '"thr_where": (nb["thr_assign_where"] if nb else f"{fd.file}:{c.line or s.line}")')]),
]

MEANING = {
    "nb_type_open": "the only toy with a non-admitted conversion target (X7) writes `convert(typeof(x), ...)`, whose "
                    "first argument is a call, refused before the type test; no toy writes `Foo(1.0e-6)` or "
                    "`convert(Foo, 1.0e-6)` with a name that is neither a type parameter nor a float type",
    "nb_scope_off": "X12 (let) also contains an assignment node binding the name inside the let's binding list, "
                    "found by the assignment scan; X15 (nested function) is also refused by the series-side check "
                    "4(a) (no nested function there); no toy puts a let, for, closure parameter, macro, nested "
                    "function or try binding the name on the log side or before the switch, where only the scope "
                    "scan would catch it",
    "nb_param_off": "X10 and X11 (argument and keyword default) are refused by part 4's 'two plain positional "
                    "arguments' before the threshold rule runs; the N3 check is exercised by no toy",
    "nb_count_off": "",
    "nb_order_off": "",
}


def mutate(dirpath: Path, pairs):
    s = SRC
    for old, new in pairs:
        assert SRC.count(old) == 1, old
        s = s.replace(old, new)
    (dirpath / "overload_a4.py").write_text(s, encoding="utf-8")


def run(module_dir=None, sets=SETS):
    got = {}
    for w in sets:
        try:
            rows = RT.sub("v4a4", w, module_dir)
        except subprocess.CalledProcessError as e:
            return None, (e.stderr or "")[-1500:]
        man = {t["id"]: t for t in json.loads((RT.SETS[w] / "MANIFEST.json").read_text())["toys"]}
        for g in rows:
            got[f"{w}/{g['id']}"] = RT.checks(man[g["id"]], g, None) | {"_verdict": g["counted"]}
    return got, None


def main(sets=SETS, suffix="", out_dir=None):
    global OUT
    OUT = Path(out_dir) if out_dir else OUT
    base, err = run(sets=sets)
    assert base is not None, err
    out = []
    for mid, breaks, pairs in MUTANTS:
        with tempfile.TemporaryDirectory() as tmp:
            mutate(Path(tmp), pairs)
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
    res = {"toys": len(base), "sets": list(sets),
           "baseline_failed_checks": {t: sorted(k for k, v in c.items() if v is False)
                                      for t, c in base.items() if any(v is False for v in c.values())},
           "mutants": out}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"a4n_mutation{suffix}.json").write_text(json.dumps(res, indent=1) + "\n")
    render(res, suffix)


def render(res, suffix=""):
    out = res["mutants"]
    for r in out:
        if not r["killed"]:
            r["meaning"] = MEANING.get(r["id"], "")
    (OUT / f"a4n_mutation{suffix}.json").write_text(json.dumps(res, indent=1) + "\n")
    rerun = ([{"_R4": "Rerun (amendment 20261211T220131Z part 4(b); an unranked type refused, not a crash)",
               "_R3": "Rerun (amendment 20261211T201116Z part 6(b); nb_scope_off re-pointed to the allowlist)"}.get(
                  suffix, "Rerun (amendment 20261211T165642Z part 7)") + ": the same 10 mutants on the sets "
              + ", ".join(res["sets"]) + "; the first round's record is A4N_MUTATION.md.", ""] if suffix else [])
    L = ["# A4 amendment mutation round (name-bound threshold, entry 20261211T134848Z)", ""] + rerun + [
         f"{sum(r['killed'] for r in out)} of {len(out)} mutants killed by the {res['toys']} toys of the A4 and "
         "amendment sets (killed: some toy's checks or counted verdict differ from the unmutated module's, or the run "
         "crashes). Survivors are gaps of the toy set, reported; no toy was added after this run.", "",
         f"Reporting rule (VERIFIED-UNDER, entry 20261211T134848Z part 5): {PHYSICAL}.", "",
         "| mutant | breaks | killed by | verdict changes |", "|---|---|---|---|"]
    for r in out:
        ch = "; ".join(f"{t}: {' -> '.join(v['verdict'])}" for t, v in (r.get("changes") or {}).items())
        L.append(f"| {r['id']} | {r['breaks']} | {', '.join(r['by']) if r['killed'] else 'SURVIVES'} | {ch} |")
    L += ["", "Survivors:"] + [f"- {r['id']}: {r['meaning']}" for r in out if not r["killed"]]
    (OUT / f"A4N_MUTATION{suffix}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1:] == ["--render"]:
        render(json.loads((OUT / "a4n_mutation.json").read_text()))
    elif sys.argv[1:] == ["--rerun-a4v"]:
        main(sets=("a4", "a4n", "a4v"), suffix="_R2")
    elif sys.argv[1:2] == ["--rerun-a4l"] and len(sys.argv) == 3:
        main(sets=("a4", "a4n", "a4v", "a4l"), suffix="_R3", out_dir=sys.argv[2])
    elif sys.argv[1:2] == ["--rerun-a4s"] and len(sys.argv) == 3:
        # amendment 20261211T220131Z part 4(b): the five A4 sets, to DIR/A4N_MUTATION_R4.md, DIR/a4n_mutation_R4.json
        main(sets=("a4", "a4n", "a4v", "a4l", "a4s"), suffix="_R4", out_dir=sys.argv[2])
    elif sys.argv[1:]:
        sys.exit(f"unknown arguments {sys.argv[1:]}")
    else:
        main()
