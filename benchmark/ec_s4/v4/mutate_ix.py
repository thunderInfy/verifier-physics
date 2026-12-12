"""Reader-wide index allowlist (entry benchmark/prereg/20261212T012511Z-ec-s4-v4-index-allowlist.md, part 7(c), with
the correction 20261212T013601Z): a mutation round on the rule IX, the pattern of mutate_a2x.py.

Each mutant is one textual change of index_allowlist.py or svector_ctor.py, most of them opening one clause of the
allowlist (admitting a position the rule does not list as a read, or removing a check), two closing a read position.
The mutated pair of modules is written to a temporary directory (svector_ctor.py with HERE pinned) and the ix, a2x,
a2 and a2gap toys run through it in a fresh process (run_toys_ix.py --one a2 SET DIR: tripwire_v4 +
svector_ctor.check_key). Killed = some toy's checks (run_toys_ix.checks: verdicts, reason codes, tags, absent tags,
scope, A2 state, the rule's failure class on the ix toys, (viii) present on the a2x toys) differ from the unmutated
modules'. A crash is NOT a kill: it is recorded as a crash and the round fails. A mutant no toy separates is argued in
the equivalents table (EQUIVALENT below: site, mutant, why no input separates it).

    uv run python benchmark/ec_s4/v4/mutate_ix.py      # writes out/ix/IX_MUTATION.md and out/ix/ix_mutation.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "ix"
SV = "svector_ctor.py"
IXF = "index_allowlist.py"
sys.path.insert(0, str(HERE))
import run_toys_a2x as RX  # noqa: E402  (pinned)
import run_toys_ix as RI  # noqa: E402

SETS = ("ix", "a2x", "a2", "a2gap")
BIND_LINE = "    if k in BINDING_KINDS:\n"
MACRO_IF = "        if name in ANNOT_MACROS and len(args) == 1:\n"


def before_binding(text):
    return text + BIND_LINE


# (id, plan label, file, what it breaks, old text, new text); each old text occurs exactly once in its file
MUTANTS = [
    ("ix_reader_wide_off", "m1", SV, "the rule not applied where A2 is inactive",
     '        return index_rule(r | {"a2": {"state": "inactive"}}, read, decided)\n',
     '        return r | {"a2": {"state": "inactive"}}\n'),
    ("viii_off", "m2", SV, "A2's (viii) no longer the rule", "    fails += rebound_indexes(fd, body)\n", ""),
    ("assign_target_read", "m3", IXF, "assignment targets read",
     '        return [a[1]], [(a[0], BIND, "assign target")]\n', "        return [a[0], a[1]], []\n"),
    ("opassign_target_read", "m4", IXF, "op-assignment targets read",
     '        return [a[2]], [(a[1], BIND, f"{a[0]} target")]\n', "        return [a[1], a[2]], []\n"),
    ("declarations_read", "m5", IXF, "local / global / const read through",
     "        return [], [(x, BIND, k) for x in a if _node(x)]\n", "        return [x for x in a if _node(x)], []\n"),
    ("let_read", "m6", IXF, "let read through (bindings and body)", BIND_LINE,
     before_binding('    if k == "let":\n        return list(a[0]) + [a[1]], []\n')),
    ("loops_read", "m7", IXF, "for / while read through (head and body)", BIND_LINE,
     before_binding('    if k in ("for", "while"):\n        return [a[0], a[1]], []\n')),
    ("comprehension_read", "m8", IXF, "comprehensions and generators read through", BIND_LINE,
     before_binding('    if k == "comprehension":\n        return [a[0], a[1]], []\n')),
    ("lambda_read", "m9", IXF, "anonymous functions read through", BIND_LINE,
     before_binding('    if k == "lambda":\n        return [a[0], a[1]], []\n')),
    ("every_macro_read", "m10", IXF, "every macro read through", MACRO_IF + "            return [args[0]], []\n",
     "        return list(args), []\n"),
    ("unlisted_read", "m11", IXF, "any unlisted node kind read through (its children walked)",
     "    return [], [(nd, UNMOD, k)]\n",
     "    return [x for x in a if _node(x)] + [y for x in a if isinstance(x, list) for y in x if _node(y)], []\n"),
    ("token_check_off", "m12", IXF, "token check removed", "        if len(spelled) > n_reads:\n",
     "        if False:\n"),
    ("dropped_off", "m13", IXF, "nested-function / try rule removed", "        if nd.kind in DROPPED:\n",
     "        if False:\n"),
    ("parse_admitted", "m14", IXF, "a body that does not parse admitted",
     '            return [{"cls": PARSE, "why": f"the function does not parse ({e})", "where": where0}]\n',
     "            return []\n"),
    ("key_only", "m15", SV, "reader-wide: the key's function only (the toys' key is flux_toy)",
     "        fails += IX.failures(J, fd)\n", '        fails += IX.failures(J, fd) if fd.name == "flux_toy" else []\n'),
    ("code_external", "m16", SV, "code 'external call' instead of 'unparsed'",
     '        cert["reason"], cert["reason_code"] = reason, "unparsed"\n',
     '        cert["reason"], cert["reason_code"] = reason, "external call"\n'),
    ("verified_only", "m17", SV, "only VERIFIED turned to UNKNOWN (REFUTED kept)",
     "    if decided:\n        f = fails[0]\n", '    if decided and r["verdict"] == "VERIFIED":\n        f = fails[0]\n'),
    ("annot_macro_opaque", "m18", IXF, "closing: annotation macros not read through", MACRO_IF,
     "        if False:\n"),
    ("call_args_opaque", "m19", IXF, "closing: call arguments not reads",
     '        return list(a[1]), [(a[0], UNMOD, "callee")]',
     '        return [], [(x, UNMOD, "argument") for x in a[1]] + [(a[0], UNMOD, "callee")]'),
    ("rhs_opaque", "m20", IXF, "closing: an assignment's right-hand side not a read",
     '        return [a[1]], [(a[0], BIND, "assign target")]\n',
     '        return [], [(a[1], UNMOD, "right-hand side"), (a[0], BIND, "assign target")]\n'),
]

EQUIVALENT = {
    "parse_admitted": "index_allowlist.failures is reached through svector_ctor only with a parsed body (analyse "
                      "parses and returns with (vii) before (viii) on a parse error) or, reader-wide, only when A2 is "
                      "inactive, which a read function that does not parse rules out (analyse lists it as an "
                      "application and fails it with (vii), so A2 is active); correction 20261212T013601Z, 2.",
}


def mutate(text, old, new):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, new)


def write(d: Path, files: dict):
    d.mkdir()
    for name, text in files.items():
        (d / name).write_text(text)


def run(module_dir):
    out = {}
    for w in SETS:
        rows = {x["id"]: x for x in RI.sub("a2", w, module_dir)}
        for t in json.loads((RI.ALL_SETS[w] / "MANIFEST.json").read_text())["toys"]:
            out[f"{w}/{t['id']}"] = RI.checks(t, rows[t["id"]], "new", "a2")
    return out


def main():
    base_files = {SV: RX.pinned((HERE / SV).read_text()), IXF: (HERE / IXF).read_text()}
    with tempfile.TemporaryDirectory(prefix="ix-mut-") as td:
        d0 = Path(td) / "base"
        write(d0, base_files)
        base = run(d0)
        res = []
        for mid, label, f, breaks, old, new in MUTANTS:
            d = Path(td) / mid
            write(d, base_files | {f: mutate(base_files[f], old, new)})
            try:
                got = run(d)
                by = sorted(t for t in base if got[t] != base[t])
                res.append({"id": mid, "plan": label, "file": f, "breaks": breaks, "killed": bool(by),
                            "killed_by": by, "crash": None})
            except subprocess.CalledProcessError as e:
                res.append({"id": mid, "plan": label, "file": f, "breaks": breaks, "killed": False, "killed_by": [],
                            "crash": (e.stderr or "")[-400:]})
            r = res[-1]
            print(mid, "CRASH" if r["crash"] else "killed" if r["killed"] else "SURVIVED", r["killed_by"][:6],
                  flush=True)
    base_fail = sorted(t for t, c in base.items() if not all(c.values()))
    surv = [r for r in res if not r["killed"] and not r["crash"]]
    open_surv = [r["id"] for r in surv if r["id"] not in EQUIVALENT]
    crashes = [r["id"] for r in res if r["crash"]]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ix_mutation.json").write_text(json.dumps({"base_failing_toys": base_fail, "mutants": res,
                                                      "equivalent": {r["id"]: EQUIVALENT[r["id"]] for r in surv
                                                                     if r["id"] in EQUIVALENT},
                                                      "open_survivors": open_surv, "crashes": crashes}, indent=1)
                                       + "\n")
    L = ["# Index allowlist mutation round: mutants of the rule IX (index_allowlist.py, svector_ctor.py)", "",
         "Entry 20261212T012511Z part 7(c), correction 20261212T013601Z. On the 40 ix toys, the 30 a2x toys, the 43 A2 "
         "toys and the 4 gap toys (tripwire_v4 + svector_ctor.check_key, the mutated modules first on sys.path, a "
         "fresh process per set). Killed = some toy's checks differ from those of the unmutated modules (whose "
         f"failing toys are: {', '.join(base_fail) or 'none'}). A crash is not a kill. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/mutate_ix.py`.", "",
         "| mutant | plan | file | breaks | result | by toys |", "|---|---|---|---|---|---|"]
    for r in res:
        st = "CRASH" if r["crash"] else "killed" if r["killed"] else "survived"
        L.append(f"| {r['id']} | {r['plan']} | {r['file']} | {r['breaks']} | {st} | "
                 f"{', '.join(r['killed_by'][:8]) + (' ...' if len(r['killed_by']) > 8 else '')} |")
    n = sum(r["killed"] for r in res)
    L += ["", f"{n} of {len(res)} killed by a check; {len(crashes)} crashed; {len(surv)} survived, of which "
          f"{len(surv) - len(open_surv)} argued equivalent below and {len(open_surv)} open"
          + (f" ({', '.join(open_surv)})" if open_surv else "") + ".", "", "## Equivalents table", ""]
    L += (["| site | mutant | why no input separates it |", "|---|---|---|"]
          + [f"| {r['file']}: {r['breaks']} | {r['id']} | {EQUIVALENT.get(r['id'], '(open: not argued)')} |"
             for r in surv] if surv else ["None."])
    L += ["", "Baseline failing toys are expectation misses recorded before this round: a2/swapped_cons2prim (T11), "
          "a2x/g4_passed_on_wrong (W5), ix/ix_for_eq (F2) and ix/ix_do_block (F8) (correction 20261212T013601Z); "
          "none is a false verdict.", ""]
    (OUT / "IX_MUTATION.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if not open_surv and not crashes else 1


if __name__ == "__main__":
    sys.exit(main())
