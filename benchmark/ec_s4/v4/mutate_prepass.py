"""Reader v4, A1: a mutation round on the pre-pass itself (entry 20261211T054301Z, part 10).

Each mutant is one textual change of muladd_prepass.py (a condition removed or inverted, the rewrite's operator, sign
or argument order changed, the tag or G0 rule weakened). The mutated module is written to a temporary directory and
the A1 toys (toys/a1, the expectations of the entry) are run through it in a fresh process, with the unchanged
tripwire_v4 and v4 reader. A mutant is killed when some toy fails one of its checks (run_toys_v4.checks: verdicts,
reason codes, tags, absent tags, the pre-pass state) or the run crashes; otherwise it survives, and the survivor is
reported with what it means. The toys are not changed for this round.

    uv run python benchmark/ec_s4/v4/mutate_prepass.py      # writes out/PREPASS_MUTATION.md and out/prepass_mutation.json
    uv run python benchmark/ec_s4/v4/mutate_prepass.py --round2   # entry 20261211T073233Z: the same mutants on the
        38 toys, plus the toys table (v4 and frozen); writes out/PREPASS_MUTATION_R2.md and out/prepass_mutation_r2.json
    uv run python benchmark/ec_s4/v4/mutate_prepass.py --round3   # entry 20261211T083105Z: the 27 plus four r3_*
        mutants on the 53 toys; writes out/PREPASS_MUTATION_R3.md and out/prepass_mutation_r3.json
    uv run python benchmark/ec_s4/v4/mutate_prepass.py --one DIR   (internal: run the toys with DIR/muladd_prepass.py)
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SRC = HERE / "muladd_prepass.py"

# (id, what it breaks, old text, new text); each old text occurs exactly once in muladd_prepass.py
MUTANTS = [
    ("shadow_macro_off", "(i) a same-source `macro muladd` not seen",
     'if t.kind == "kw" and t.text == "macro" and nxt is not None',
     'if False and t.kind == "kw" and t.text == "macro" and nxt is not None'),
    ("shadow_binding_off", "(i) a binding `muladd = ...` not seen",
     'if t.kind == "id" and t.text == "muladd" and nxt is not None and _is_op(nxt, "=")',
     'if False and t.kind == "id" and t.text == "muladd" and nxt is not None and _is_op(nxt, "=")'),
    ("shadow_method_off", "(i) a same-source method of muladd not seen",
     'if name.split(".")[-1] == "muladd":', 'if False:'),
    ("shadow_src_only", "(i) ext/ not checked for shadowing",
     'for p, text in sorted((dict(src) | dict(ext)).items()):', 'for p, text in sorted(dict(src).items()):'),
    ("import_always", "(ii) the import condition always holds",
     'if not any(imported(p, text) for p, text in src.items()):', 'if False:'),
    ("import_module_counts", "(ii) plain `import MuladdMacro` accepted",
     'elif t.text == "using":', 'elif t.text in ("using", "import"):'),
    ("nested_any_ok", "(iii) any nested macro admitted",
     'if t.kind == "macro" and t.text not in ALLOWED_NESTED:', 'if False:'),
    ("nested_annotations_refused", "(iii) the annotations refused too (over-strict)",
     'ALLOWED_NESTED = set(R.ANNOT_MACROS) | {"muladd"}', 'ALLOWED_NESTED = {"muladd"}'),
    ("qualified_ok", "a qualified X.@muladd not refused",
     'if i > 0 and _is_op(toks[i - 1], "."):', 'if False:'),
    ("arg_count_any", "explicit muladd with any argument count rewritten",
     'if bad is None and (args != 3 or commas[-1] == c - 1):', 'if False:'),
    ("splat_ok", "a splat or keyword in muladd's arguments not refused",
     'elif d == 0 and _is_op(x, ";", "..."):', 'elif False:'),
    ("op_swap", "muladd(a, b, c) rewritten as (a) + (b) * (c)",
     'edits[off[commas[0]]] = (1, ") * (")\n            edits[off[commas[1]]] = (1, ") + (")',
     'edits[off[commas[0]]] = (1, ") + (")\n            edits[off[commas[1]]] = (1, ") * (")'),
    ("sign_flip", "muladd(a, b, c) rewritten as a*b - c",
     'edits[off[commas[1]]] = (1, ") + (")', 'edits[off[commas[1]]] = (1, ") - (")'),
    ("first_arg_negated", "muladd(a, b, c) rewritten as (-a)*b + c",
     'edits[off[j + 1]] = (1, "((")', 'edits[off[j + 1]] = (1, "(-(")'),
    ("call_not_rewritten", "explicit muladd calls in a scope left as written",
     'edits[off[j]] = (len("muladd"), " " * len("muladd"))\n            edits[off[j + 1]] = (1, "((")\n'
     '            edits[off[commas[0]]] = (1, ") * (")\n            edits[off[commas[1]]] = (1, ") + (")\n'
     '            edits[off[c]] = (1, "))")\n', ''),
    ("begin_kept", "`begin` / `end` of a statement-level @muladd begin kept",
     '                blank(k)\n                blank(e - 1)\n', ''),
    ("macro_kept", "the @muladd token itself not deleted",
     '        blank(i)\n        if nxt.kind == "kw" and nxt.text == "begin":',
     '        if nxt.kind == "kw" and nxt.text == "begin":'),
    ("refusal_ignored", "a refusal recorded but the rewrite used anyway",
     'if refused:\n        return {"state": "refused"', 'if False:\n        return {"state": "refused"'),
    ("never_active", "the pre-pass never active",
     'if not active:\n        return {"state": "inactive"}', 'if True:\n        return {"state": "inactive"}'),
    ("tag_never", "[macro:muladd] never added",
     'rec["touched"] = touched(pp, r["certificate"])', 'rec["touched"] = False'),
    ("tag_always", "[macro:muladd] on every rewritten source's verdict",
     'rec["touched"] = touched(pp, r["certificate"])', 'rec["touched"] = True'),
    ("tag_key_only", "only the key's method counted as read (helpers, reached methods not)",
     'locs = [x["loc"] for x in st.get("reachable") or []]\n    for h in st.get("helpers") or []:\n'
     '        locs += [s["loc"] for s in (h.get("source") or [])]\n'
     '    locs += list((st.get("constructors") or {}).values())\n',
     'locs = []\n'),
    ("tag_first_line_only", "a function counted only by its first line (not its body)",
     'out.setdefault(fd.loc, (fd.file, fd.line, max(last, fd.line)))', 'out.setdefault(fd.loc, (fd.file, fd.line, fd.line))'),
    ("g0_off", "G0 not applied",
     'if claim == "float" and rec["touched"]:', 'if False:'),
    ("g0_untouched_too", "G0 applied whether or not the reading touches a scope",
     'if claim == "float" and rec["touched"]:', 'if claim == "float":'),
    ("scope_one_token", "an expression-level scope cut to its first token",
     '            e = J.stmt_end(toks, k)\n            form = "function" if',
     '            e = k + 1\n            form = "function" if'),
    ("calls_everywhere", "explicit muladd calls rewritten in every active file, inside a scope or not",
     'for j in sorted(inside):', 'for j in range(len(toks)):'),
]

# round 3 (entry 20261211T083105Z, 9): the 27 above plus these four
MUTANTS_R3 = MUTANTS + [
    ("r3_scope_first_line", "a statement-end scope cut at its first newline",
     '            e = J.stmt_end(toks, k)\n',
     '            e = next(j for j in range(k, len(toks)) if toks[j].kind in ("nl", "eof"))\n'),
    ("r3_scope_first_end", "a statement-end scope cut just past the first `end` keyword",
     '            e = J.stmt_end(toks, k)\n',
     '            e = next(j + 1 for j in range(k, len(toks)) if toks[j].kind == "kw" and toks[j].text == "end")\n'),
    ("r3_continuation_off", "rule (b) removed: a trailing operator does not continue past a blank or comment line",
     '            e = continued(toks, e)\n', ''),
    ("r3_guard_off", "rule (a)'s check removed (annotation-prefixed function scope not checked against its `end`)",
     '    if e < J.match_end(toks, f):', '    if False:'),
]


def one(d: str):
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, d)
    import tripwire_v4 as TW  # noqa: PLC0415
    import muladd_prepass as P  # noqa: PLC0415
    import run_toys_v4 as RT  # noqa: PLC0415
    assert Path(P.__file__).resolve().parent == Path(d).resolve(), P.__file__
    manifest = json.loads((RT.SETS["a1"] / "MANIFEST.json").read_text())["toys"]
    fails = {}
    for t in manifest:
        try:
            g = RT.run_one(TW, P, RT.SETS["a1"], t)
            c = RT.checks(t, g)
            if "frozen" in t["expected"]:
                c.pop("frozen", None)
            bad = sorted(k for k, ok in c.items() if not ok)
            if bad:
                fails[t["entry"]] = [bad, g["counted"]]
        except Exception as e:  # noqa: BLE001  (a crash kills the mutant)
            fails[t["entry"]] = [["crash"], f"{type(e).__name__}: {e}"]
    print(json.dumps(fails))


def run(mutated_text: str) -> dict:
    with tempfile.TemporaryDirectory(prefix="a1-mut-") as d:
        (Path(d) / "muladd_prepass.py").write_text(mutated_text)
        cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", d],
                            capture_output=True, text=True)
        if cp.returncode != 0:
            return {"*": [["crash"], cp.stderr[-400:]]}
        return json.loads(cp.stdout.splitlines()[-1])


def mutated(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, old
    t = text.replace(old, new)
    # the copy lives in a temporary directory: point it at the real v4 reader
    return t.replace('HERE = Path(__file__).resolve().parent', f'HERE = Path({str(HERE)!r})', 1)


def toys_table() -> tuple[list, list]:
    """Round 2: the A1 toys with the unmutated pre-pass (v4) and the frozen reader, against the manifest."""
    sys.path.insert(0, str(HERE))
    import run_toys_v4 as RT  # noqa: PLC0415
    manifest = json.loads((RT.SETS["a1"] / "MANIFEST.json").read_text())["toys"]
    v4 = {x["id"]: x for x in RT.sub("v4", "a1")}
    fr = {x["id"]: x for x in RT.sub("frozen", "a1")}
    rows = []
    L = ["| toy | entry | expected | v4 counted | v4 tags | a1 | frozen reader | pass |",
         "|---|---|---|---|---|---|---|---|"]
    for t in manifest:
        g, f, e = v4[t["id"]], fr[t["id"]], t["expected"]
        c = RT.checks(t, g)
        c["frozen"] = f["reader"] == e["frozen"]
        rows.append({"id": t["id"], "entry": t["entry"], "v4": g, "frozen": f["reader"], "checks": c,
                     "pass": all(c.values())})
        ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
        gc = g["counted"] + (f" ({g['counted_reason_code']})" if g["counted_reason_code"] else "")
        a1 = (g.get("a1") or "") + (": " + "; ".join(g["a1_refused"]) if g.get("a1_refused") else "")
        ok = "yes" if rows[-1]["pass"] else "NO: " + ", ".join(k for k, v in c.items() if not v)
        L.append(f"| {t['id']} | {t['entry']} | {ex} | {gc} | {' '.join(g['counted_tags'])} | {a1} | "
                 f"{f['reader']} | {ok} |".replace("\n", " "))
    return rows, L


def main(round2: bool = False, round3: bool = False) -> int:
    text = SRC.read_text()
    base = run(mutated(text, "TAG = ", "TAG = "))
    toy_rows, toy_lines = toys_table() if (round2 or round3) else ([], [])
    rows = []
    for mid, what, old, new in (MUTANTS_R3 if round3 else MUTANTS):
        f = run(mutated(text, old, new))
        rows.append({"id": mid, "breaks": what, "killed": bool(f), "failing_toys": f})
        print(mid, "killed" if f else "SURVIVED", sorted(f)[:8])
    res = {"baseline_failures": base, "mutants": rows} | ({"toys": toy_rows} if (round2 or round3) else {})
    OUT.mkdir(parents=True, exist_ok=True)
    stem = "prepass_mutation_r3" if round3 else "prepass_mutation_r2" if round2 else "prepass_mutation"
    (OUT / f"{stem}.json").write_text(json.dumps(res, indent=1) + "\n")
    n = sum(r["killed"] for r in rows)
    ntoys = len(json.loads((HERE / "toys" / "a1" / "MANIFEST.json").read_text())["toys"])
    if round3:
        L = ["# A1 pre-pass mutation round 3 (entry 20261211T083105Z)", "",
             "The 27 mutants of rounds 1 and 2 plus four for round 3 (r3_*), on muladd_prepass.py after rules (a) "
             f"and (b) of the round-3 entry, run on the {ntoys} A1 toys (rounds 1-2's 38 plus T19-T29 and M21-M24, "
             "written with their expectations in entry 20261211T083105Z before the code change). Killed = some toy "
             "fails a check of run_toys_v4.checks (verdict, reason code, tags, absent tags, pre-pass state) or the "
             "run crashes. Rounds 1 and 2 are in PREPASS_MUTATION.md and PREPASS_MUTATION_R2.md. Regenerate: `uv run "
             "python benchmark/ec_s4/v4/mutate_prepass.py --round3`.", "",
             f"## The {ntoys} A1 toys, unmutated pre-pass (v4) and frozen reader", "", *toy_lines, "",
             f"{sum(x['pass'] for x in toy_rows)} / {len(toy_rows)} as expected (the frozen reader's expected "
             "verdict included).", "", "## Mutants", ""]
    elif round2:
        L = ["# A1 pre-pass mutation round 2 (entry 20261211T073233Z)", "",
             "The same 27 mutants of muladd_prepass.py as round 1 (out/PREPASS_MUTATION.md: 23 of 27 killed on 31 "
             f"toys), the pre-pass unchanged, now on the {ntoys} A1 toys (round 1's 31 plus T16-T18 and M17-M20, "
             "written with their expectations in entry 20261211T073233Z before anything ran on them). Killed = some "
             "toy fails a check of run_toys_v4.checks (verdict, reason code, tags, absent tags, pre-pass state) or "
             "the run crashes. Regenerate: `uv run python benchmark/ec_s4/v4/mutate_prepass.py --round2`.", "",
             f"## The {ntoys} A1 toys, unmutated pre-pass (v4) and frozen reader", "", *toy_lines, "",
             f"{sum(x['pass'] for x in toy_rows)} / {len(toy_rows)} as expected (the frozen reader's expected "
             "verdict included).", "", "## Mutants", ""]
    else:
        L = ["# A1 pre-pass mutation round (entry 20261211T054301Z, part 10)", "",
             f"Each mutant changes one thing in muladd_prepass.py; the {ntoys} A1 toys run through the mutated copy "
             "(tripwire_v4 and the v4 reader unchanged). Killed = some toy fails a check of run_toys_v4.checks "
             "(verdict, reason code, tags, absent tags, pre-pass state) or the run crashes. Regenerate: `uv run "
             "python benchmark/ec_s4/v4/mutate_prepass.py`.", ""]
    L += [f"Unmutated baseline: {len(base)} failing toys.", "",
          "| mutant | what it breaks | killed | by (entry ids) |", "|---|---|---|---|"]
    for r in rows:
        by = ", ".join(sorted(r["failing_toys"], key=lambda s: (s[0], int(s[1:]) if s[1:].isdigit() else 0)))
        L.append(f"| {r['id']} | {r['breaks']} | {'yes' if r['killed'] else '**no**'} | {by} |")
    L += ["", f"{n} of {len(rows)} killed."]
    if round3:
        L += ["", "r3_guard_off is predicted to survive (entry 20261211T083105Z, 9): the check it removes fires only "
              "if the statement-end scope of an annotation-prefixed function stops before the function's matching "
              "`end`, which the statement-end parse never does (entry, 2). A survivor here means no toy makes "
              "them disagree, not a wrong scope."]
    name = "PREPASS_MUTATION_R3.md" if round3 else "PREPASS_MUTATION_R2.md" if round2 else "PREPASS_MUTATION.md"
    (OUT / name).write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if not base and all(x["pass"] for x in toy_rows) else 1


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--one":
        one(sys.argv[2])
    else:
        sys.exit(main(round2="--round2" in sys.argv[1:], round3="--round3" in sys.argv[1:]))
