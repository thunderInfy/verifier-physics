"""Reader v4, A4 amendment (the executed threshold value; no rebound argument; entry 20261211T165642Z, part 7):
mutation round on the new rule. Hand-made mutants of overload_a4.py, each run on the A4 toys, the name-bound
amendment's toys and this amendment's toys (run_toys_a4.py --one v4a4 <set> MODULE_DIR, in a subprocess). A mutant is
killed when some toy's checks or counted verdict differ from the unmutated module's (or the run crashes); a mutant no
toy kills is a survivor, reported. No toy is added after the results.

    uv run python benchmark/ec_s4/v4/mutate_a4v.py      # out/a4/A4V_MUTATION.md, out/a4/a4v_mutation.json
    uv run python benchmark/ec_s4/v4/mutate_a4v.py --al DIR    # amendment 20261211T201116Z part 6(c): on the a4, a4n,
        a4v and a4l toys, to DIR/A4V_MUTATION.md, DIR/a4v_mutation.json
    uv run python benchmark/ec_s4/v4/mutate_a4v.py --sv DIR    # amendment 20261211T220131Z part 4(b): ... and the a4s
        toys
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "a4"
sys.path.insert(0, str(HERE))
import mutate_a4n as MN  # noqa: E402  (mutate / run helpers; its own MUTANTS are not used here)

SETS = ("a4", "a4n", "a4v")
PHYSICAL = MN.PHYSICAL

# (id, the entry's rule it breaks, [(old text, new text)]): each old text occurs exactly once in overload_a4.py
MUTANTS = [
    ("ev_inline_decimal", "2(b): an inline literal at its decimal value (A4's old reading)",
     [("val = round_float(v, LIT_FORMAT[kind])", "val = v")]),
    ("ev_f32_as_f64", "2(b): a Float32 literal at the Float64 rounding of its decimal",
     [("val = round_float(v, LIT_FORMAT[kind])", 'val = round_float(v, "Float64")')]),
    ("ev_round_to_args", "2(c): a Float64 literal rounded to Float32 when q is Float32",
     [("    qtypes = q_types(fd, qtree)\n",
       '    qtypes = q_types(fd, qtree)\n    thr = round_float(thr, "Float32") if qtypes == {"Float32"} else thr\n')]),
    ("ev_type_open", "2(a): an unreadable argument type read as unannotated",
     [("if p.type in READ_AS_UNANNOTATED:", "if p.type in READ_AS_UNANNOTATED or p.type not in FLOAT_TYPES:")]),
    ("ev_bigfloat_dropped", "2(a): an unannotated q read as Float16 / Float32 / Float64 only",
     [('UNANNOTATED_Q = ("Float16", "Float32", "Float64", "BigFloat")',
       'UNANNOTATED_Q = ("Float16", "Float32", "Float64")')]),
    ("ev_cmp_off", "4: thr_literal_type, thr_q_types, thr_cmp dropped from the record",
     # the record loses the fields, the hypothesis text keeps them (the first version of this mutant also took them
     # from the text, which then raised KeyError: a crash that said nothing about the rule; replaced after that run)
     [('"hypothesis": hyp, "exact": is_exact, "far": ft} | ev | extra',
       '"hypothesis": hyp, "exact": is_exact, "far": ft} | {"thr_exact": ev["thr_exact"]} | extra')]),
    ("ev_exact_text_off", "4: the inline hypothesis without its exact value and comparison type",
     [("    hyp = (f\"{Q_TEXT[qk]} {hyp_op} {tn.args[0]} ({ev['thr_literal_type']} literal; exactly {ev['thr_exact']}; "
       "\"\n           f\"compared in {cmp_text})\")",
       '    hyp = f"{Q_TEXT[qk]} {hyp_op} {tn.args[0]}"')]),
    ("ev_q1_decimal", "2(b): V > 0 and Q1's V < 1 checked on the decimal value (the record keeps V)",
     [('thr = lit["value"] if nb is None else nb["value"]', 'thr = read_literal(tn.args[0])[0] if nb is None else nb["value"]'),
      ('ev = {"thr_exact": exact_text(thr),', 'ev = {"thr_exact": exact_text(lit["value"] if nb is None else thr),'),
      ('                     f"never taken")\n',
       '                     f"never taken")\n    thr = lit["value"] if nb is None else thr\n')]),
    # ev_rebound_off: its anchor (`if where:`, _rebinds) was deleted by amendment 20261211T201116Z; re-pointed to the
    # allowlist's assignment-to-an-argument refusal (that entry, part 6(c))
    ("ev_rebound_off", "3: a body that rebinds an argument admitted",
     [("        if n in (x, y):\n            raise Refuse(f\"argument {n} is rebound",
       "        if False:\n            raise Refuse(f\"argument {n} is rebound")]),
    ("ev_opassign_off", "N4 (amendment 20261211T134848Z): the op-assignment scan of a name-bound threshold off",
     [('elif k == "opassign" and n in _ids(z.args[1]):', "elif False:")]),
]

MEANING = {}


def main():
    global OUT
    if sys.argv[1:2] == ["--al"]:       # amendment 20261211T201116Z part 6(c): the four A4 sets, to DIR
        OUT = Path(sys.argv[2])
        return run_main(("a4", "a4n", "a4v", "a4l"))
    if sys.argv[1:2] == ["--sv"]:       # amendment 20261211T220131Z part 4(b): the five A4 sets, to DIR
        OUT = Path(sys.argv[2])
        return run_main(("a4", "a4n", "a4v", "a4l", "a4s"))
    return run_main(SETS)


def run_main(sets):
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
    (OUT / "a4v_mutation.json").write_text(json.dumps(res, indent=1) + "\n")
    L = ["# A4 amendment mutation round (executed threshold value; no rebound argument; entry 20261211T165642Z)", "",
         f"{sum(r['killed'] for r in out)} of {len(out)} mutants killed by the {res['toys']} toys of the sets "
         f"{', '.join(res['sets'])} (killed: some toy's checks or counted verdict differ from the unmutated module's, "
         "or the run crashes). Survivors are gaps of the toy set, reported; no toy was added after this run.", "",
         f"Reporting rule (VERIFIED-UNDER, entry 20261211T134848Z part 5): {PHYSICAL}.", "",
         "| mutant | breaks | killed by | verdict changes |", "|---|---|---|---|"]
    for r in out:
        ch = "; ".join(f"{t}: {' -> '.join(v['verdict'])}" for t, v in (r.get("changes") or {}).items())
        L.append(f"| {r['id']} | {r['breaks']} | {', '.join(r['by']) if r['killed'] else 'SURVIVES'} | {ch} |")
    L += ["", "Survivors:"] + ([f"- {r['id']}: {r['meaning'] or 'no toy distinguishes it'}" for r in out
                                if not r["killed"]] or ["- none"])
    (OUT / "A4V_MUTATION.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
