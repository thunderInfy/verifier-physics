"""Amendment A7 (entry benchmark/prereg/20261212T035122Z-ec-s4-v4-a7-refuse-by-default.md, part 7(b)): a mutation round
on a7_allowlist.py, mutate_ix.py's pattern.

Each mutant is one textual change of a7_allowlist.py (m1-m26 of the entry), most opening one clause of an allowlist
(admitting what the rule does not list, or removing a check). The mutated module and a copy of svector_ctor.py (HERE
pinned to this directory) are written to a temporary directory put first on sys.path, and the f5 and a7 toys run
through both stacks in fresh processes (run_toys_a7.py --one s6|s4 SET new DIR). Killed = some toy's verdict, reason
code or A7 first-failure rule (also recorded on an UNKNOWN) differs from the unmutated module's. A crash is NOT a kill:
it is recorded as a crash and the round fails. A mutant no toy separates is argued in the equivalents table (EQUIVALENT
below) or reported as open.

    uv run python benchmark/ec_s4/v4/mutate_a7.py      # writes out/a7/A7_MUTATION.md and out/a7/a7_mutation.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "a7"
SV = "svector_ctor.py"
A7F = "a7_allowlist.py"
sys.path.insert(0, str(HERE))
import run_toys_a7 as RA  # noqa: E402

SETS = ("f5", "a7")
STACKS = ("s6", "s4")
FIELDS = ("counted", "counted_reason_code", "a7_rule")

# (id, plan label, what it breaks, old text, new text, the toy the entry expects to kill it); each old text occurs
# exactly once in a7_allowlist.py
MUTANTS = [
    ("call_hook_off", "m1", "the evaluation hook on call_function records nothing",
     '        rec["calls"].append((self.src, fd, [describe(a, rec["states"]) for a in args]))\n', "", "F19, F22"),
    ("helper_hook_off", "m2", "the helper hook records nothing",
     '            rec["helpers"].append((self.src, name, [describe(v, rec["states"]) for v in vals]))\n',
     "            pass\n", "F17, D4"),
    # m3 as first written (skipping the first record) changed nothing: the key is evaluated more than once and its
    # later records were still judged; rewritten so that no evaluation of the key is recorded
    ("key_not_judged", "m3", "the key's resolution not judged (no call of the key recorded)",
     '            rec["states"] |= {id(a) for a in args if isinstance(a, R.Vec)}\n        rec["calls"]',
     '            rec["states"] |= {id(a) for a in args if isinstance(a, R.Vec)}\n'
     '            return call_function(self, fd, args)\n        rec["calls"]', "F19, D10"),
    ("ctor_not_judged", "m4", "constructor resolutions not judged",
     "        why = dispatch(src, ext, fd.name, descs, fd)\n",
     "        why = None if fd.name in src.structs else dispatch(src, ext, fd.name, descs, fd)\n", "F22, D13"),
    ("read_no_admitted", "m5", "the method read admitted when no / unknown",
     '    if s != "yes":\n        return f"the method read is', '    if False:\n        return f"the method read is',
     "F17"),
    ("others_ignored", "m6", "other methods that may apply ignored",
     '    unknown = [(fd, w) for fd, s, w in st if s == "unknown" and fd is not read]\n', "    unknown = []\n", "F2"),
    ("diagonal_clause_off", "m7", "the diagonal specificity clause removed",
     "    if diag_a:\n        return not strict\n", "    if diag_a:\n        return False\n", "D2"),
    ("self_call_off", "m8", "the helper self-call check removed",
     '        if any(t.kind == "id" and t.text == name and', '        if False and any(t.kind == "id" and t.text == name and',
     "D5"),
    ("const_as_float64", "m9", "a constant scalar described as Float64",
     '        return ("const",) if is_const(v.rf.num) and not v.rf.den else ("Float64",)\n',
     '        return ("Float64",)\n', "D15"),
    ("vec_as_state", "m10", "a non-state vector admitted by AbstractVector and the other vector types",
     '    if k == "state":\n        return VEC_OK\n', '    if k in ("state", "vec"):\n        return VEC_OK\n', "D8"),
    ("param_any_x", "m11", "S{X} (and every fixed type parameter) admitted for any X",
     '        return "no", f"{x} is not Float64 (type parameters are invariant)"\n',
     '        return "yes", f"{x} admitted"\n', "D10"),
    ("bound_ignored", "m12", "a (diagonal) type variable's bound ignored",
     '            r, why = judge(src, ds[0], bounds[v], bounds, {}) if bounds[v] else ("yes", "unbounded")\n',
     '            r, why = ("yes", "bound ignored")\n', "D16"),
    ("rettype_off", "m13", "return types not checked", "        if fd.rettype is not None:\n",
     "        if False:\n", "F47"),
    ("body_annotation_off", "m14", "`::` in bodies not checked",
     '        t = next((t for t in fd.toks[a:b] if t.kind == "op" and t.text == "::"), None)\n',
     "        t = None\n", "F49, F50"),
    ("helper_bodies_off", "m15", "helper bodies not checked by A7b",
     '    for src, name, _ in rec["helpers"]:\n', '    for src, name, _ in rec["helpers"][:0]:\n', "F48"),
    ("eval_tokens_off", "m16", "the eval / @eval / Meta. token checks removed",
     '            if t.kind == "id" and t.text in ("eval", "include_string") and call:\n'
     '                out.append(fail("A7c", f"{t.text}(...)", f"{p}:{t.line}"))\n'
     '            elif t.kind == "macro" and t.text == "eval":\n'
     '                out.append(fail("A7c", "@eval", f"{p}:{t.line}"))\n'
     '            elif t.kind == "id" and t.text == "Meta" and nxt is not None and nxt.text == ".":\n'
     '                out.append(fail("A7c", "Meta.", f"{p}:{t.line}"))\n'
     '            elif t.kind == "id" and t.text == "include" and call:\n',
     '            if t.kind == "id" and t.text == "include" and call:\n', "F11"),
    ("include_off", "m17", "the include path check removed",
     '            elif t.kind == "id" and t.text == "include" and call:\n', "            elif False:\n", "F12"),
    ("qualified_admitted", "m18", "qualified definitions admitted",
     '            if form == "unqualified" and not is_op and name not in imported:\n',
     '            if form in ("unqualified", "qualified") and not is_op and name not in imported:\n', "F30, F36"),
    ("operators_admitted", "m19", "operator-named definitions admitted", "            is_op = not IDENT.match(name)\n",
     "            is_op = False\n", "P12"),
    ("imports_admitted", "m20", "definitions of imported names admitted", "        imported |= _imports(toks)\n",
     "        imported |= set()\n", "P9"),
    ("const_over_function", "m21", "const over a function name admitted",
     "                if name is None or name in defined or name in R.BUILTINS | PM.PM_NAMES | PM.HELPERS:\n",
     "                if name is None:\n", "F38"),
    ("top_level_admitted", "m22", "every top-level statement admitted",
     '            out.append(fail("A7c", f"top-level {word} statement", f"{p}:{line}"))\n', "            pass\n",
     "F39, P8"),
    ("macro_def_admitted", "m23", "macro definitions admitted",
     'TOP_OK = {"using", "import", "export", "function", "@static if"}\n',
     'TOP_OK = {"using", "import", "export", "function", "@static if", "macro"}\n', "P5"),
    ("parenthesised_admitted", "m24", "parenthesised definitions admitted",
     '            if form == "unqualified" and not is_op and name not in imported:\n',
     '            if form in ("unqualified", "parenthesised") and not is_op and name not in imported:\n', "P10"),
    ("refuted_kept", "m25", "only VERIFIED turned to UNKNOWN (REFUTED kept)",
     '    if r["verdict"] in ("VERIFIED", "REFUTED"):\n        f = fails[0]\n',
     '    if r["verdict"] in ("VERIFIED",):\n        f = fails[0]\n', "D17"),
    ("a7a_code_unparsed", "m26", "the A7a reason code 'unparsed'", 'CODE = {"A7a": "external call",',
     'CODE = {"A7a": "unparsed",', "F17"),
]
EQUIVALENT: dict = {}
# open survivors that are NOT equivalent: the input that separates them, which no toy has (a gap of the toy sets,
# covered by a unit case in tests/test_ec_s4_v4_a7.py, not by the round)
GAPS = {"eval_tokens_off": "not equivalent: on every toy an eval / @eval / Meta.parse also sits in a top-level "
                           "statement the top-level rule refuses (or in a read body); `const X = eval(Meta.parse("
                           "\"f(x) = x\"))` separates them (the const form is admitted, the token rule refuses it). "
                           "No f5 / a7 toy has that form; tests/test_ec_s4_v4_a7.py checks it as a unit case."}


def pinned(text, name):
    out = text.replace("HERE = Path(__file__).resolve().parent", f"HERE = Path({str(HERE)!r})", 1)
    assert out != text, name
    return out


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
        for st in STACKS:
            for x in RA.sub(st, w, "new", module_dir):
                out[f"{w}/{x['id']}/{st}"] = {f: x.get(f) for f in FIELDS} | {"crash": x.get("crash")}
    return out


def main():
    base_files = {SV: pinned((HERE / SV).read_text(), SV), A7F: pinned((HERE / A7F).read_text(), A7F)}
    with tempfile.TemporaryDirectory(prefix="a7-mut-") as td:
        d0 = Path(td) / "base"
        write(d0, base_files)
        base = run(d0)
        assert not any(v["crash"] for v in base.values()), "the unmutated module crashes"
        res = []
        for mid, label, breaks, old, new, want in MUTANTS:
            d = Path(td) / mid
            write(d, base_files | {A7F: mutate(base_files[A7F], old, new)})
            try:
                got = run(d)
                crash = sorted(t for t, v in got.items() if v["crash"])
                by = sorted(t for t in base if got[t] != base[t] and not got[t]["crash"])
                res.append({"id": mid, "plan": label, "breaks": breaks, "expected_by": want,
                            "killed": bool(by) and not crash, "killed_by": by, "crash": crash or None})
            except subprocess.CalledProcessError as e:
                res.append({"id": mid, "plan": label, "breaks": breaks, "expected_by": want, "killed": False,
                            "killed_by": [], "crash": (e.stderr or "")[-400:]})
            r = res[-1]
            print(mid, "CRASH" if r["crash"] else "killed" if r["killed"] else "SURVIVED", r["killed_by"][:6],
                  flush=True)
    surv = [r for r in res if not r["killed"] and not r["crash"]]
    open_surv = [r["id"] for r in surv if r["id"] not in EQUIVALENT]
    crashes = [r["id"] for r in res if r["crash"]]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "a7_mutation.json").write_text(json.dumps({"mutants": res, "equivalent": {
        r["id"]: EQUIVALENT[r["id"]] for r in surv if r["id"] in EQUIVALENT}, "open_survivors": open_surv,
        "gaps": {r["id"]: GAPS[r["id"]] for r in surv if r["id"] in GAPS}, "crashes": crashes}, indent=1) + "\n")
    L = ["# A7 mutation round: mutants of a7_allowlist.py", "",
         "Entry 20261212T035122Z part 7(b). On the 53 f5 toys and the 35 a7 toys, both stacks (s6 = tripwire_v4 + "
         "dispatch_unique, s4 = overload_a4), the mutated module and a pinned svector_ctor.py first on sys.path, a "
         "fresh process per set and stack. Killed = some toy's verdict, reason code or A7 first-failure rule differs "
         "from the unmutated module's. A crash is not a kill. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/mutate_a7.py`.", "",
         "| mutant | plan | breaks | expected kill | result | by toys |", "|---|---|---|---|---|---|"]
    for r in res:
        st = "CRASH" if r["crash"] else "killed" if r["killed"] else "survived"
        L.append(f"| {r['id']} | {r['plan']} | {r['breaks']} | {r['expected_by']} | {st} | "
                 f"{', '.join(r['killed_by'][:8]) + (' ...' if len(r['killed_by']) > 8 else '')} |")
    n = sum(r["killed"] for r in res)
    L += ["", f"{n} of {len(res)} killed by a check; {len(crashes)} crashed; {len(surv)} survived, of which "
          f"{len(surv) - len(open_surv)} argued equivalent below and {len(open_surv)} open"
          + (f" ({', '.join(open_surv)})" if open_surv else "") + ".", "", "## Equivalents table", ""]
    L += (["| mutant | why no input separates it |", "|---|---|"]
          + [f"| {r['id']} | {EQUIVALENT.get(r['id']) or GAPS.get(r['id'], '(open: not argued)')} |" for r in surv] if surv else ["None."])
    L.append("")
    (OUT / "A7_MUTATION.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if not [x for x in open_surv if x not in GAPS] and not crashes else 1


if __name__ == "__main__":
    sys.exit(main())
