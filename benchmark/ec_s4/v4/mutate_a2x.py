"""A2 amendment (entry benchmark/prereg/20261211T212426Z-ec-s4-v4-a2-cross-function-index.md, part 8, with
20261211T213146Z): a mutation round on condition (viii) of svector_ctor.py, the pattern of mutate_a2.py.

Each mutant is one textual change of svector_ctor.py. The mutated module is written to a temporary directory (HERE
pinned) and the 30 a2x toys, the 43 A2 toys and the 4 gap toys are run through it in a fresh process
(run_toys_a2x.py --one a2 SET DIR: tripwire_v4 + svector_ctor.check_key). Killed = some toy's checks
(run_toys_a2x.checks: verdicts, reason codes, tags, absent tags, scope, A2 state, (viii) present) differ from those of
the unmutated module, or the run crashes. Otherwise it survives; each survivor gets its own row in the equivalents
table (site, mutant, why no input separates it). No toy is changed for this round.

    uv run python benchmark/ec_s4/v4/mutate_a2x.py      # writes out/a2x/A2X_MUTATION.md and out/a2x/a2x_mutation.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "a2x"
SRC = HERE / "svector_ctor.py"
sys.path.insert(0, str(HERE))
import run_toys_a2x as RX  # noqa: E402

SETS = ("a2x", "a2", "a2gap")
CALL = "    fails += rebound_indexes(fd, nodes)\n"
COND = "            if n in index_names and n not in bound:\n"
INDEX_NAMES = ('    index_names = {ix.args[0] for nd in nodes if nd.kind == "index" for ix in nd.args[1] '
               'if ix.kind == "id"}\n')

# (id, plan label, what it breaks, old text, new text); each old text occurs exactly once in svector_ctor.py
MUTANTS = [
    ("viii_off", "m1", "(viii) removed", CALL, ""),
    ("key_only", "m2", "(viii) only in the key's own method (the toys' key is flux_toy)", CALL,
     '    fails += rebound_indexes(fd, nodes) if fd.name == "flux_toy" else []\n'),
    ("callees_only", "m3", "(viii) only in callees, not the key", CALL,
     '    fails += rebound_indexes(fd, nodes) if fd.name != "flux_toy" else []\n'),
    ("opassign_off", "m4", "op-assignment targets not counted",
     '        elif nd.kind == "opassign":\n            names = _targets(nd.args[1])\n', ""),
    ("tuple_off", "m5", "tuple targets not unwrapped",
     '    if lhs.kind == "tuple":\n        return [n for x in lhs.args[0] for n in _targets(x)]\n', ""),
    ("declaration_off", "m7", "bare local / global / const declarations not counted",
     '        elif nd.kind in ("local", "global", "const") and nd.args[0].kind == "id":\n'
     '            names = [nd.args[0].args[0]]\n', ""),
    ("any_param", "m8", "widened: any rebound parameter, not only index names", COND,
     "            if (n in index_names or n in {p.name for p in fd.params}) and n not in bound:\n"),
    ("vi_objects_only", "m9", "narrowed to (vi)'s objects: the index of an SVector application only", INDEX_NAMES,
     INDEX_NAMES.replace('if nd.kind == "index" for', 'if nd.kind == "index" and is_app(nd.args[0]) for')),
    ("code_external", "m10", "code 'external call' instead of 'unparsed'", 'REBOUND: "unparsed"}',
     'REBOUND: "external call"}'),
    ("before_only", "m11", "only bindings on a line before the first index use", COND,
     "            if n in index_names and n not in bound and nd.line <= min(\n"
     "                    x.line for x in nodes if x.kind == 'index'\n"
     "                    and any(i.kind == 'id' and i.args[0] == n for i in x.args[1])):\n"),
    ("orientation_only", "m12", "index names taken from the key's Integer parameter (orientation) only", INDEX_NAMES,
     INDEX_NAMES.rstrip("\n") + ' & {"orientation"}\n'),
    ("viii_first", "m13", "(viii) first in the failure order",
     "ORDER = [SHADOW, IMPORT, QUALIFIED, CURLY, ARGS, INDEX, VALUE, REBOUND]",
     "ORDER = [REBOUND, SHADOW, IMPORT, QUALIFIED, CURLY, ARGS, INDEX, VALUE]"),
    ("assign_off", "m14", "plain assignment targets not counted (let and local assignments included)",
     '        if nd.kind == "assign":\n            names = _targets(nd.args[0])\n        elif nd.kind == "opassign":',
     '        if nd.kind == "opassign":'),
    ("typeassert_off", "m15", "typeassert target not unwrapped", 'if lhs.kind in ("paren", "typeassert"):',
     'if lhs.kind == "paren":'),
    ("paren_off", "m16", "parenthesised target not unwrapped", 'if lhs.kind in ("paren", "typeassert"):',
     'if lhs.kind == "typeassert":'),
    ("ntuple_off", "m17", "named-tuple destructuring target not counted",
     '    if lhs.kind == "ntuple":\n        return [n for n, _ in lhs.args[0] if n is not None]\n', ""),
]


def mutate(text, old, new):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, new)


def run(module_dir):
    out = {}
    for w in SETS:
        rows = {x["id"]: x for x in RX.sub("a2", w, module_dir)}
        for t in json.loads((RX.ALL_SETS[w] / "MANIFEST.json").read_text())["toys"]:
            out[f"{w}/{t['id']}"] = RX.checks(t, rows[t["id"]], "new", "a2")
    return out


def main():
    pinned = RX.pinned(SRC.read_text())
    with tempfile.TemporaryDirectory(prefix="a2x-mut-") as td:
        d0 = Path(td) / "base"
        d0.mkdir()
        (d0 / "svector_ctor.py").write_text(pinned)
        base = run(d0)
        res = []
        for mid, label, breaks, old, new in MUTANTS:
            d = Path(td) / mid
            d.mkdir()
            (d / "svector_ctor.py").write_text(mutate(pinned, old, new))
            try:
                got = run(d)
                by = sorted(t for t in base if got[t] != base[t])
                res.append({"id": mid, "plan": label, "breaks": breaks, "killed": bool(by), "killed_by": by,
                            "crash": None})
            except subprocess.CalledProcessError as e:
                res.append({"id": mid, "plan": label, "breaks": breaks, "killed": True, "killed_by": [],
                            "crash": (e.stderr or "")[-400:]})
            print(mid, "killed" if res[-1]["killed"] else "SURVIVED", res[-1]["killed_by"][:6], flush=True)
    base_fail = sorted(t for t, c in base.items() if not all(c.values()))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "a2x_mutation.json").write_text(json.dumps({"base_failing_toys": base_fail, "mutants": res}, indent=1)
                                           + "\n")
    L = ["# A2 amendment mutation round: mutants of condition (viii) in svector_ctor.py", "",
         "On the 30 a2x toys, the 43 A2 toys and the 4 gap toys (tripwire_v4 + svector_ctor.check_key). Killed = some "
         "toy's checks differ from those of the unmutated module (whose failing toys are: "
         f"{', '.join(base_fail) or 'none'}), or the run crashed. Plan labels: entry 20261211T212426Z part 8 and "
         "20261211T213146Z (m6 is not a separate site: a let binding is an assignment node, covered by m14). "
         "Regenerate: `uv run python benchmark/ec_s4/v4/mutate_a2x.py`.", "",
         "| mutant | plan | breaks | killed | by toys |", "|---|---|---|---|---|"]
    for r in res:
        L.append(f"| {r['id']} | {r['plan']} | {r['breaks']} | {'yes' if r['killed'] else 'NO'} | "
                 f"{', '.join(r['killed_by'][:8]) + (' ...' if len(r['killed_by']) > 8 else '') or ('crash' if r['crash'] else '')} |")
    n = sum(r["killed"] for r in res)
    L += ["", f"{n} of {len(res)} killed.", ""]
    surv = [r for r in res if not r["killed"]]
    L += ["## Survivors: equivalents table", ""]
    L += (["| site | mutant | why no input separates it |", "|---|---|---|"]
          + [f"| {r['breaks']} | {r['id']} | (to be argued) |" for r in surv] if surv
          else ["None: every mutant was killed by a toy, so no equivalence is claimed."])
    L += ["", "Baseline failing toys are expectation misses recorded before this round: a2/swapped_cons2prim (T11, "
          "out/a2/TOYS_A2.md) and a2x/g4_passed_on_wrong (W5, correction 20261211T212939Z); both UNKNOWN 'ln of "
          "non-monomial', not false verdicts.", ""]
    (OUT / "A2X_MUTATION.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
