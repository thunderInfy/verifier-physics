"""Reader v4, A6 [dispatch:unique]: a mutation round on dispatch_unique.py (entry 20261211T105456Z, part 10).

Each mutant is one or two textual changes of dispatch_unique.py (a condition removed, a yes / no / maybe rule
widened or narrowed, the frozen resolve's behaviour restored, the tag or reason rule changed). The mutated module is
written to a temporary directory and the 33 A6 toys (toys/a6, the expectations of the entry) are run through it in a
fresh process (run_toys_a6.py --one v4a6 a6 DIR) with the unchanged tripwire_v4, evalpoly_sum, svector_ctor, A1
pre-pass and v4 reader. A mutant is killed when some toy's checks (run_toys_a6.checks: verdicts, reason codes, tags,
absent tags, scope, A6 state) differ from those of the unmutated module, or the run crashes; otherwise it survives and
is reported with what it means. No toy is changed or added. MEANING (what a survivor would mean) was written before
the round ran; a survivor without an entry there was not predicted.

    uv run python benchmark/ec_s4/v4/mutate_a6.py      # writes out/a6/A6_MUTATION.md and out/a6/a6_mutation.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT6 = HERE / "out" / "a6"
SRC = HERE / "dispatch_unique.py"
sys.path.insert(0, str(HERE))
import run_toys_a6 as RT  # noqa: E402
import mutate_a3 as M3  # noqa: E402  (mutate, pin)

# (id, what it breaks, [(old, new), ...]); each old text occurs exactly once in dispatch_unique.py
MUTANTS = [
    ("c1_off", "(c1) an import / using of the name not seen",
     [('fails.append(("c1", f"{name} named in a using / import at {p}:{t.line}"))', "pass")]),
    ("c2_ext_off", "(c2) ext/ methods neither counted nor failing",
     [('ext_defs.append(where)\n                fails.append(("c2", f"a method of {name} in ext/ at {where} ({form})"))',
       "pass")]),
    ("c2_unindexed_off", "(c2) unindexed src/ definitions neither counted nor failing",
     [('unindexed.append(where)\n                fails.append(("c2", f"a definition of {name} the reader did not '
       'index at {where} ({form})"))', "pass")]),
    ("c2_qualified_off", "(c2) a qualified / parenthesised / alias definition at an indexed line accepted",
     [('fails.append(("c2", f"a {form} definition of {name} at {where}"))', "pass")]),
    ("c2_interpolated_off", "(c2) a definition with an interpolated or unreadable name accepted",
     [('fails.append(("c2", f"a definition the reader cannot name ({form}) at {where}"))', "pass")]),
    ("c3_off", "(c3) a macro definition in the source not seen",
     [('fails.append(("c3", f"a macro definition at {p}:{t.line}"))', "pass")]),
    ("c4_off", "(c4) eval / @eval not seen",
     [('fails.append(("c4", f"eval at {p}:{t.line}"))', "pass")]),
    ("c5_off", "(c5) a non-annotation macro call naming the function not seen",
     [('fails.append(("c5", f"@{t.text} names {name} at {p}:{t.line}"))', "pass")]),
    ("fails_ignored", "c1-c5 recorded but the call decided anyway",
     [('    if info["fails"]:\n        d.update(', '    if False:\n        d.update(')]),
    ("count_indexed_only", "scope: only indexed src/ methods counted (ext/ and unindexed ones do not bring a call "
                           "into scope)",
     [('"count": len(indexed) + len(unindexed) + len(ext_defs)', '"count": len(indexed)')]),
    ("single_method_in_scope", "scope: a function with one method also in scope",
     [('    if info["count"] < 2:', '    if info["count"] < 1:')]),
    ("bare_declaration_counted", "amendment 20261211T110315Z reverted: `function f end` counted as a method",
     [("            if not here and bare_declaration(src, p, text, line, name):\n                continue", "")]),
    ("macro_made_trusted", "a method made by a macro judged by its parsed signature",
     [("def macro_made(fd) -> str | None:\n", "def macro_made(fd) -> str | None:\n    return None\n")]),
    ("maybe_as_yes", "a position judged maybe read as yes",
     [('    if any(r == "maybe" for r, _ in rels):\n        return "maybe"', '    if False:\n        return "maybe"')]),
    ("maybe_as_no", "maybe methods ignored: one yes beside maybes is picked",
     [("    if len(yes) == 1 and not maybe:", "    if len(yes) == 1:")]),
    ("most_specific_restored", "several applicable: the frozen resolve's most specific pick read",
     [("    k = len(yes) + len(maybe)\n    if k:",
       "    k = len(yes) + len(maybe)\n    if k > 1 and frozen[0] is not None:\n"
       "        d.update(outcome=\"picked\", method=frozen[0].loc, def_line=frozen[0].def_line, file=frozen[0].file)\n"
       "        ctx.decisions.append(d)\n        return frozen\n    if k:")]),
    ("defaults_ignored", "a default-argument method applies only with every argument given (the frozen rule)",
     [("    required = sum(1 for p in fixed if p.default is None)", "    required = len(fixed)")]),
    ("vararg_ignored", "a vararg parameter read as one positional parameter (the frozen rule)",
     [("    va = pos[-1] if pos and pos[-1].vararg else None", "    va = None")]),
    ("not_read_check_off", "the one applicable method read even with keyword / default / vararg parameters",
     [("        if plain(fd, len(types)):", "        if True:")]),
    ("keywords_read", "a method with keyword parameters counted as plain",
     [("    return (not fd.kwparams and len(fd.params) == n", "    return (len(fd.params) == n")]),
    ("curly_bare", "a parameter type with {...} judged by its bare name (the frozen rule)",
     [('    if m.group(2) is None or rel == "no":', "    if True:")]),
    ("bounded_param_free", "a bounded type variable inside braces read as free",
     [("free = bounds is not None and all(x in bounds and bounds[x] is None and occ.get(x, 0) == 1 for x in inner)",
       "free = bounds is not None and all(x in bounds and occ.get(x, 0) == 1 for x in inner)")]),
    ("bounded_var_yes", "a parameter typed by a bounded type variable read as yes",
     [("        return type_rel(src, t, bounds[s], bounds, occ)", '        return "yes", "bounded"')]),
    ("diagonal_ignored", "a type variable used in two places read as unconstrained",
     [("        if occ.get(s, 0) > 1:", "        if False:")]),
    ("float_specific_yes", "a float-specific parameter type read as yes for a real scalar",
     [('    if t == "Float64" and bare in FLOAT_SPECIFIC:', "    if False:")]),
    ("int64_alias_dropped", "Int no longer matches Int64",
     [('"Int": ["Int64"] + _SIGNED, "Int64": ["Int"] + _SIGNED,', '"Int": _SIGNED, "Int64": _SIGNED,')]),
    ("unknown_arg_yes", "an argument of unknown type matches any parameter type",
     [('        return "maybe", f"argument type unknown, parameter {bare}"',
       '        return "yes", f"argument type unknown, parameter {bare}"')]),
    ("subtype_param_yes", "a parameter type below the argument's declared type read as yes",
     [('        return "maybe", f"{bare} is below {t}"', '        return "yes", f"{bare} is below {t}"')]),
    ("unknown_chain_disjoint", "an unknown supertype chain read as disjoint",
     [("    if okt and okp:\n        return \"no\"", "    if True:\n        return \"no\"")]),
    ("r2_deferral_off", "A6 also decides calls R2 refuses (Float-type-specialised dispatch)",
     [("    if R.type_specialised(src, name, len(types)):", "    if False:")]),
    ("no_method_frozen", "no applicable method: the frozen resolve's answer used",
     [('    d.update(outcome="refused", kind="none", detail="A6: no method applies", count=0)\n'
       '    ctx.decisions.append(d)\n    return None, 0', '    return frozen')]),
    ("tag_on_unknown", "the tag also on an UNKNOWN with a pick",
     [('    if r["verdict"] in ("VERIFIED", "REFUTED") and picked:', "    if picked:")]),
    ("tag_without_pick", "the tag on every decided verdict, with or without a pick",
     [('    if r["verdict"] in ("VERIFIED", "REFUTED") and picked:',
       '    if r["verdict"] in ("VERIFIED", "REFUTED"):')]),
    ("no_tag", "the tag never added",
     [('        cert["tags"] = sorted(set(cert["tags"]) | {TAG})', '        cert["tags"] = sorted(set(cert["tags"]))')]),
    ("reason_not_rewritten", "the reason text of an A6 refusal left as the frozen text",
     [("        if new:", "        if False:")]),
]

# what a survivor means, written before the round ran
MEANING = {
    "c2_qualified_off": "no toy has a qualified, parenthesised or alias definition of a several-method function in "
                        "src/ at a line the reader indexed (M9's qualified definition is in ext/).",
    "c2_interpolated_off": "no toy has an interpolated definition (`@eval $f(...) = ...`); M11 uses @eval with a "
                           "plain name, which c4 refuses anyway.",
    "c3_off": "M10's macro body also holds an unindexed definition (c2), and the frozen D7 refuses it first, so c3 "
              "alone is not exercised.",
    "c5_off": "M11 is also caught by c4 (eval); no toy calls a non-annotation macro naming the function without eval.",
    "fails_ignored": "if it survives: every toy with a failing condition is also refused by the frozen D7 or by an "
                     "ambiguous count; not expected.",
    "bare_declaration_counted": "no A6 toy has a forward declaration; the existing A5 toy T8 and A3' toy "
                                "decl_with_methods (first run, out/a6/run1/) are where it shows.",
    "diagonal_ignored": "no toy has a type variable used in two parameters.",
    "bounded_var_yes": "no toy has a parameter typed by a bare bounded type variable (`x::T where T <: Real`); M5 "
                       "has its bounded variable inside braces.",
    "unknown_chain_disjoint": "no toy has a parameter type whose supertype chain is unknown (an external type).",
    "no_method_frozen": "no toy has a call where every method is 'no' while the frozen resolve picks one.",
    "reason_not_rewritten": "the toys fix the reason code only ('external call'), not its text; the text is checked "
                            "by the record tests, not by the toys.",
    "subtype_param_yes": "M13 (velocity(u::SVector) beside velocity(u::AbstractVector)) has a yes beside it, so "
                         "turning the maybe into yes still leaves two applicable methods.",
}


def run_set(module_dir):
    rows = RT.sub("v4a6", "a6", module_dir)
    manifest = json.loads((RT.SETS["a6"] / "MANIFEST.json").read_text())["toys"]
    g = {x["id"]: x for x in rows}
    return {f"a6:{t['id']}": RT.checks(t, g[t["id"]]) for t in manifest}


def pin(src_path):
    text = src_path.read_text()
    pinned = text.replace("HERE = Path(__file__).resolve().parent", f"HERE = Path({str(HERE)!r})", 1)
    assert pinned != text
    return pinned


def main():
    res = []
    with tempfile.TemporaryDirectory(prefix="a6-mut-") as td:
        base_src = pin(SRC)
        d0 = Path(td) / "base"
        d0.mkdir()
        (d0 / SRC.name).write_text(base_src)
        base = run_set(d0)
        for mid, breaks, pairs in MUTANTS:
            d = Path(td) / mid
            d.mkdir()
            (d / SRC.name).write_text(M3.mutate(base_src, pairs))
            try:
                got = run_set(d)
                by = sorted(t for t in base if got[t] != base[t])
                res.append({"id": mid, "breaks": breaks, "killed": bool(by), "killed_by": by, "crash": None})
            except subprocess.CalledProcessError as e:
                res.append({"id": mid, "breaks": breaks, "killed": True, "killed_by": [],
                            "crash": (e.stderr or "")[-400:]})
            if not res[-1]["killed"]:
                res[-1]["meaning"] = MEANING.get(mid, "(not predicted before the run)")
            print(mid, "killed" if res[-1]["killed"] else "SURVIVED", res[-1]["killed_by"][:6], flush=True)
    base_fail = sorted(t for t, c in base.items() if not all(c.values()))
    OUT6.mkdir(parents=True, exist_ok=True)
    rec = {"toys": len(base), "base_failing_toys": base_fail, "mutants": res}
    (OUT6 / "a6_mutation.json").write_text(json.dumps(rec, indent=1) + "\n")
    L = ["# A6 mutation round: mutants of dispatch_unique.py on the A6 toys", "",
         "Killed = some toy's checks differ from those of the unmutated module, or the run crashed. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/mutate_a6.py`.", "",
         f"{len(base)} A6 toys; unmutated failing toys (the two misses): {', '.join(base_fail) or 'none'}.", "",
         "| mutant | breaks | killed | by toys |", "|---|---|---|---|"]
    for r in res:
        by = ", ".join(r["killed_by"][:8]) + (" ..." if len(r["killed_by"]) > 8 else "")
        L.append(f"| {r['id']} | {r['breaks']} | {'yes' if r['killed'] else 'NO'} | "
                 f"{by or ('crash' if r['crash'] else '')} |")
    L += ["", f"{sum(r['killed'] for r in res)} of {len(res)} killed.", "", "Survivors:"]
    L += [f"- {r['id']}: {r['meaning']}" for r in res if not r["killed"]] or ["- none."]
    (OUT6 / "A6_MUTATION.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
