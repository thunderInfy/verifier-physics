"""Reader v4, A2 [ctor:SVector]: a mutation round on svector_ctor.py itself (entry 20261211T073958Z, part 9).

Each mutant is one textual change of svector_ctor.py (a condition removed, inverted or widened, the fragment rule
forced, the n or T check loosened, the index rule dropped or widened, G0 dropped or widened, the tag or used rule
changed). The mutated module is written to a temporary directory and the 43 A2 toys (toys/a2, the expectations of the
entry) are run through it in a fresh process (run_toys_a2.py --one v4a2 a2 DIR), with the unchanged tripwire_v4, A1
pre-pass and v4 reader. A mutant is killed when some toy's checks (run_toys_a2.checks: verdicts, reason codes, tags,
absent tags, scope line, the A2 state) differ from those of the unmutated module, or the run crashes; otherwise it
survives and is reported with what it means. The toys are not changed for this round.

    uv run python benchmark/ec_s4/v4/mutate_a2.py      # writes out/a2/A2_MUTATION.md and out/a2/a2_mutation.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT2 = HERE / "out" / "a2"
SRC = HERE / "svector_ctor.py"
sys.path.insert(0, str(HERE))
import run_toys_a2 as RT  # noqa: E402

# (id, what it breaks, old text, new text); each old text occurs exactly once in svector_ctor.py
MUTANTS = [
    ("shadow_method_off", "(i) a same-source method of SVector not seen",
     'for name, line, form in J.overload_definitions(text, {NAME}):',
     'for name, line, form in []:'),
    ("shadow_type_off", "(i) a same-source struct / type SVector not seen",
     'if prev is not None and prev.text in ("struct", "type"):', 'if False:'),
    ("shadow_binding_off", "(i) a binding `SVector = ...` not seen",
     'if nxt is not None and _op(nxt, "="):', 'if False:'),
    ("shadow_typector_off", "(i) a `(::Type{SVector})(...)` method not seen",
     'if (k >= 4 and _op(toks[k - 1], "{")', 'if (False and _op(toks[k - 1], "{")'),
    ("shadow_import_other_off", "(i) SVector imported from another module not seen",
     '        fails += s\n', '        pass\n'),
    ("shadow_src_only", "(i) ext/ not checked",
     'for p, text in sorted((dict(src) | dict(ext)).items()):', 'for p, text in sorted(dict(src).items()):'),
    ("import_always", "(ii) the import condition always holds",
     'if not ok and not fragment:', 'if False:'),
    ("import_module_counts", "(ii) plain `import StaticArrays` accepted",
     'if t.text == "using" and name == [PACKAGE] and alias is None:',
     'if name == [PACKAGE] and alias is None:'),
    ("import_alias_ignored", "(ii) `using StaticArrays: SVector as SV` accepted",
     'if mod == [PACKAGE] and orig == NAME and bound == NAME:', 'if mod == [PACKAGE] and orig == NAME:'),
    ("import_any_name", "(ii) `using StaticArrays: <any name>` accepted",
     'if mod == [PACKAGE] and orig == NAME and bound == NAME:', 'if mod == [PACKAGE]:'),
    ("fragment_always", "fragment rule always on (imports never checked, fragment tag everywhere)",
     'if any(t.kind == "kw" and t.text in ("module", "baremodule", "using", "import") for t in toks):',
     'if False:'),
    ("fragment_never", "fragment rule off (the plan's letter: import required in fragments too)",
     'fails, ok, fragment, tokens = [], [], True, {}', 'fails, ok, fragment, tokens = [], [], False, {}'),
    ("fragment_any_using", "a fragment with any using/import still counted a fragment",
     '("module", "baremodule", "using", "import")', '("module", "baremodule")'),
    ("n_check_off", "(iv) SVector{n} with n != argument count admitted",
     'if n != len(args):', 'if False:'),
    ("n_only_too_large", "(iv) only n larger than the argument count refused",
     'if n != len(args):', 'if n > len(args):'),
    ("n_literal_off", "(iv) a non-literal n admitted",
     'fails.append(_fail(CURLY, "SVector{...} with a size that is not an integer literal", where))', 'pass'),
    ("t_any", "(iv) any element type T admitted",
     'if T not in FLOAT_T:', 'if False:'),
    ("qualified_ok", "(iii) a qualified X.SVector(...) admitted",
     'fails.append(_fail(QUALIFIED, "a qualified X.SVector(...)", where))', 'pass'),
    ("args_check_off", "(v) splat / keyword arguments not refused by A2",
     'if any(a.kind == "splat" for a in args) or kws:', 'if False:'),
    ("index_off", "(vi) non-literal indexing of an SVector admitted",
     'if not all(_int_literal(ix) for ix in nd.args[1]):', 'if False:'),
    ("index_names_ok", "(vi) an index that is a name (the orientation) admitted",
     'if not all(_int_literal(ix) for ix in nd.args[1]):',
     'if not all(_int_literal(ix) or ix.kind == "id" for ix in nd.args[1]):'),
    ("index_locals_off", "(vi) only a direct SVector(...)[i] checked, not a local bound to one",
     'if nd.kind == "assign" and nd.args[0].kind == "id" and is_app(nd.args[1])}', 'if False}'),
    ("value_check_off", "(vii) SVector named other than as a callee admitted",
     'fails.append(_fail(VALUE, "SVector named other than as a constructor call", f"{fd.file}:{nd.line}"))',
     'pass'),
    ("g0_off", "G0 never applied",
     'if claim == "float" and any(a["T"] in G0_T for a in rec["applications"]):', 'if False:'),
    ("g0_float64", "G0 applied to T = Float64 too",
     'G0_T = {"Float32", "Float16", "BigFloat"}', 'G0_T = {"Float64", "Float32", "Float16", "BigFloat"}'),
    ("used_never", "A2 never used (always inactive)",
     'if not apps:\n        return {"state": "inactive"}', 'if True:\n        return {"state": "inactive"}'),
    ("used_key_only", "only the key's method counted as read (cons2prim, helpers not)",
     'locs = P.read_locs(cert)', 'locs = [((cert.get("key") or {}).get("method") or {}).get("loc")]'),
    ("refusal_ignored", "a refusal recorded but the verdict kept and tagged",
     'if rec["state"] == "refused":', 'if False:'),
    ("refusal_keeps_decided", "a refused decided verdict kept (untagged)",
     '        if decided:\n            f = rec["failures"][0]', '        if False:\n            f = rec["failures"][0]'),
    ("tag_on_unknown", "[ctor:SVector] on UNKNOWN verdicts too",
     '    if decided:\n        tags = {TAG}', '    if True:\n        tags = {TAG}'),
    ("fragment_tag_off", "[ctor:SVector:fragment] never added",
     '({FRAGMENT_TAG} if rec["fragment"] else set())', 'set()'),
    ("failure_order_off", "the reason code from the first failure found, not the first by (i)-(vii)",
     '    fails.sort(key=lambda x: ORDER.index(x["cond"]))\n', ''),
]


def mutate(text, old, new):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, new)


def run(module_dir):
    rows = RT.sub("v4a2", "a2", module_dir)
    manifest = json.loads((RT.SETS["a2"] / "MANIFEST.json").read_text())["toys"]
    g = {x["id"]: x for x in rows}
    return {t["id"]: RT.checks(t, g[t["id"]]) for t in manifest}, g


def main():
    base_src = SRC.read_text()
    pinned = base_src.replace("HERE = Path(__file__).resolve().parent", f"HERE = Path({str(HERE)!r})", 1)
    assert pinned != base_src
    with tempfile.TemporaryDirectory(prefix="a2-mut-") as td:
        d0 = Path(td) / "base"
        d0.mkdir()
        (d0 / "svector_ctor.py").write_text(pinned)
        base, _ = run(d0)
        res = []
        for mid, breaks, old, new in MUTANTS:
            d = Path(td) / mid
            d.mkdir()
            (d / "svector_ctor.py").write_text(mutate(pinned, old, new))
            try:
                got, rows = run(d)
                by = sorted(t for t in base if got[t] != base[t])
                res.append({"id": mid, "breaks": breaks, "killed": bool(by), "killed_by": by, "crash": None})
            except subprocess.CalledProcessError as e:
                res.append({"id": mid, "breaks": breaks, "killed": True, "killed_by": [],
                            "crash": (e.stderr or "")[-400:]})
            print(mid, "killed" if res[-1]["killed"] else "SURVIVED", res[-1]["killed_by"][:6], flush=True)
    base_fail = sorted(t for t, c in base.items() if not all(c.values()))
    OUT2.mkdir(parents=True, exist_ok=True)
    (OUT2 / "a2_mutation.json").write_text(json.dumps({"base_failing_toys": base_fail, "mutants": res}, indent=1)
                                           + "\n")
    L = ["# A2 mutation round: mutants of svector_ctor.py on the 43 A2 toys", "",
         "Killed = some toy's checks differ from those of the unmutated module (whose failing toys are: "
         f"{', '.join(base_fail) or 'none'}), or the run crashed. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/mutate_a2.py`.", "",
         "| mutant | breaks | killed | by toys |", "|---|---|---|---|"]
    for r in res:
        L.append(f"| {r['id']} | {r['breaks']} | {'yes' if r['killed'] else 'NO'} | "
                 f"{', '.join(r['killed_by']) or ('crash' if r['crash'] else '')} |")
    n = sum(r["killed"] for r in res)
    L += ["", f"{n} of {len(res)} killed.", ""]
    (OUT2 / "A2_MUTATION.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
