"""Reader v4, A3 [base:evalpoly] [base:sum-static]: a mutation round on evalpoly_sum.py itself, and A2's mutants of
svector_ctor.py rerun with the A2 gap toys (entry 20261211T092454Z, part 9).

Each A3 mutant is one or two textual changes of evalpoly_sum.py (a condition removed, inverted or widened, the
meaning changed, the tag, touched or G0 rule changed). The mutated module is written to a temporary directory and the
51 A3 toys (toys/a3, the expectations of the entry) are run through it in a fresh process (run_toys_a3.py --one v4a3
a3 DIR) with the unchanged tripwire_v4, svector_ctor, A1 pre-pass and v4 reader. A mutant is killed when some toy's
checks (run_toys_a3.checks: verdicts, reason codes, tags, absent tags, scope, A2 state, A3 state, A3 touched) differ
from those of the unmutated module, or the run crashes; otherwise it survives and is reported with what it means.
Then mutate_a2.MUTANTS (unchanged) are rerun on the 43 A2 toys plus the 4 gap toys (toys/a2gap). No toy is changed
or added for either round.

    uv run python benchmark/ec_s4/v4/mutate_a3.py      # writes out/a3/A3_MUTATION.md and out/a3/a3_mutation.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT3 = HERE / "out" / "a3"
SRC = HERE / "evalpoly_sum.py"
SRC_A2 = HERE / "svector_ctor.py"
sys.path.insert(0, str(HERE))
import run_toys_a3 as RT  # noqa: E402
import mutate_a2 as MA2  # noqa: E402

# (id, what it breaks, [(old, new), ...]); each old text occurs exactly once in evalpoly_sum.py
MUTANTS = [
    ("method_check_off", "(i) a same-source method of evalpoly / sum not seen",
     [("for name, line, form in J.overload_definitions(text, set(NAMES)):", "for name, line, form in []:")]),
    ("other_use_off", "(ii) the name used other than as a callee not seen",
     [('fails.append({"cond": "ii", "where": where, "why": f"{t.text} used other than as a callee"})', "pass")]),
    ("import_use_off", "(ii) the name in a using / import not seen",
     [('fails.append({"cond": "ii", "where": where, "why": f"{t.text} named in a using / import"})', "pass")]),
    ("ext_not_scanned", "(i)-(ii) ext/ not scanned",
     [("for p, text in sorted((dict(src) | dict(ext)).items()):", "for p, text in sorted(dict(src).items()):")]),
    ("source_conditions_ignored", "a source-wide failure recorded but the rewrite done anyway",
     [('    if fails:\n        return {"state": "refused", "failures": fails}', "    if False:\n        pass")]),
    ("qualifier_any", "(a) any qualifier X.name admitted, not only Base",
     [('if q is not None and q.kind == "id" and q.text == "Base" and not _op(_at(toks, k - 3), "."):',
       'if q is not None and q.kind == "id":')]),
    ("splat_ok", "(b) a splat in the call admitted",
     [('if any(_op(t, "...") for t in toks[o:c]):', "if False:")]),
    ("semicolon_ok", "(b) top-level `;` (keyword arguments) admitted",
     [('if _top(toks, o + 1, c, lambda t: _op(t, ";")) is not None:\n        return app | {"why": "keyword arguments',
       'if False:\n        return app | {"why": "keyword arguments')]),
    ("keyword_eq_ok", "(b) a top-level `name = value` argument admitted",
     [('if any(_top(toks, x, y, lambda t: _op(t, "=")) is not None and', "if any(False and")]),
    ("evalpoly_any_coefficients", "(c) any second argument read as a one-coefficient tuple",
     [('if parts is None:\n            return app | {"why": f"coefficients: {why}"}',
       "if parts is None:\n            parts = [args[1]]")]),
    ("evalpoly_extra_args_ok", "(c) evalpoly with more than two arguments admitted",
     [("if len(args) != 2:", "if len(args) < 2:")]),
    ("empty_tuple_ok", "(c)/(d) the empty tuple admitted (read as `()`)",
     [('if b - a == 2:\n        return None, "the empty tuple"', "if b - a == 2:\n        return [], None")]),
    ("vector_literal_ok", "(c)/(d) a vector literal [a, b] read as a tuple",
     [('if b - a < 2 or not _op(toks[a], "(") or', 'if b - a < 2 or not _op(toks[a], "(", "[") or')]),
    ("coefficients_reversed", "meaning: evalpoly's coefficients taken in reverse order",
     [("for i, (pa, pb) in enumerate(parts):", "for i, (pa, pb) in enumerate(reversed(parts)):")]),
    ("power_off_by_one", "meaning: c_i multiplied by x^(i+1) for i >= 2",
     [('else f"{ci} * ({x})^{i}")', 'else f"{ci} * ({x})^{i + 1}")')]),
    ("sum_function_arg_ok", "(d) sum(f, itr) read as sum(itr), f dropped",
     [("if len(args) != 1:", "if len(args) not in (1, 2):"), ("    a, b = args[0]\n", "    a, b = args[-1]\n")]),
    ("nonliteral_bound_ok", "(d) a non-literal bound read as 1:2",
     [('if lo is None or hi is None:\n        return None, "a bound that is not an integer literal"',
       "if lo is None or hi is None:\n        lo, hi = 1, 2")]),
    ("negative_bound_sign_lost", "(d) a negative bound read without its minus",
     [("return -int(toks[a + 1].text)", "return int(toks[a + 1].text)")]),
    ("empty_range_ok", "(d) an empty range admitted (read as `()`)", [("if lo > hi:", "if False:")]),
    ("filter_ok", "(d) an `if` filter or a second `for` clause not refused by its own check",
     [('if _top(toks, *rest, lambda t: t.kind == "kw" and t.text in ("for", "if")) is not None:', "if False:")]),
    ("step_ok", "(d) the one-colon check dropped (a step range reaches the bound check)",
     [("if len(colons) != 1:", "if not colons:")]),
    ("in_only", "(d) only `for v in`, not `=` or `∈`",
     [('if not ((how.kind == "kw" and how.text == "in") or _op(how, "=", "∈")):',
       'if not (how.kind == "kw" and how.text == "in"):')]),
    ("cap_off", "(d) the 64-term cap dropped", [("if hi - lo + 1 > CAP:", "if False:")]),
    ("body_keywords_ok", "(d) keywords in the generator body admitted",
     [("if t.kind == \"kw\" and t.text in BODY_KW:", "if False:")]),
    ("body_lambda_ok", "(d) `->` and `=` in the generator body admitted", [('if _op(t, "->", "="):', "if False:")]),
    ("loopvar_call_ok", "(d) the loop variable followed by ( [ { . admitted",
     [('if nxt is not None and not nxt.ws and _op(nxt, "(", "[", "{", "."):', "if False:")]),
    ("juxtaposition_bare", "rewrite: a juxtaposed loop variable substituted bare (2i -> 21)",
     [('s = f"({n})" if n < 0 or juxt else str(n)', 's = f"({n})" if n < 0 else str(n)')]),
    ("field_substituted", "rewrite: a field name equal to the loop variable substituted too",
     [('if t.kind == "id" and t.text == v and not _op(_at(toks, j - 1), "."):', 'if t.kind == "id" and t.text == v:')]),
    ("single_pass", "rewrite: one pass only (an outer application around an inner one is not reached)",
     [("MAX_PASSES = 100", "MAX_PASSES = 1"),
      ('raise RuntimeError(f"{path}: more than {MAX_PASSES} rewrite passes")', "return text, rewritten, []")]),
    ("outermost_first", "rewrite: outermost in-scope applications first instead of innermost",
     [('inner = [x for x in ok if not any(y is not x and x["start"] <= y["start"] and y["close"] <= x["close"]',
       'inner = [x for x in ok if not any(y is not x and y["start"] <= x["start"] and x["close"] <= y["close"]')]),
    ("inactive_always", "A3 never active", [('if not active:\n        return {"state": "inactive"}',
                                             'if True:\n        return {"state": "inactive"}')]),
    ("touched_always", "tags whenever something was rewritten, read or not", [("out[kind] = hit", "out[kind] = bool(spans)")]),
    ("touched_never", "no A3 tag ever", [("out[kind] = hit", "out[kind] = False")]),
    ("tag_on_unknown", "A3 tags on a touched UNKNOWN too",
     [('        return _with(r, rec, tags=sorted(set(r["tags"]) | set(used)))\n    return _with(r, rec)\n',
       '        return _with(r, rec, tags=sorted(set(r["tags"]) | set(used)))\n'
       '    return _with(r, rec, tags=sorted(set(r["tags"]) | set(used)))\n')]),
    ("unknown_tag_strip_off", "a G0 UNKNOWN keeps the A2 / A3 tags it had",
     [('cert["tags"] = [t for t in cert["tags"] if not t.startswith(("ctor:SVector", "base:"))]', "pass")]),
    ("g0_off", "G0 never applied", [('        if claim == "float":\n            rec["g0"] = True',
                                     '        if False:\n            rec["g0"] = True')]),
    ("g0_untouched", "G0 (and the tags) also when A3 rewrote only functions the reading did not read",
     [('used = sorted(TAG[k] for k in NAMES if rec["touched"][k])',
       'used = sorted(TAG[k] for k in NAMES if rec["touched"][k] or (claim == "float" and rec["rewritten"]))')]),
]

MEANING = {
    "import_use_off": "no toy names evalpoly or sum in a using / import statement (e.g. `import Base: sum`); a "
                      "same-source method after such an import is still caught by (i).",
    "semicolon_ok": "the only `;` toy (M21) is also refused by the top-level `=` check (`init = 0.0`), so the `;` "
                    "check is not tested alone.",
    "keyword_eq_ok": "the only keyword toy (M21) is refused first by the `;` check; a keyword passed after a comma "
                     "(`sum(t, init = 0.0)`) is also refused as a two-argument sum.",
    "evalpoly_extra_args_ok": "no toy calls evalpoly with three or more arguments (Julia has no such method).",
    "negative_bound_sign_lost": "no toy has a negative generator bound.",
    "filter_ok": "with the filter check dropped, `1:2 if i > 0` still fails the bound check (`2 if i > 0` is not an "
                 "integer literal): two checks guard the same toy.",
    "step_ok": "with one colon not required, `1:1:2` still fails the bound check (`1:2` is not an integer literal).",
    "body_keywords_ok": "no toy has a keyword (let, if, begin, ...) in a generator body; the nested generator of T23 "
                        "is rewritten before its outer one, so its `for` is gone by then.",
    "loopvar_call_ok": "no toy follows the loop variable by `(`, `[`, `{` or `.`.",
    "field_substituted": "no toy has a field name equal to the loop variable (e.g. `eq.i`).",
    "outermost_first": "equivalent on these toys: an outer application whose body still holds an inner generator is "
                       "refused (its body has `for`), so the inner one is rewritten first either way; for a sum of "
                       "evalpolys (T14) both orders give the same text.",
    "tag_on_unknown": "no toy has an A3-touched reading that the reader refuses for a reason of its own (every touched "
                      "UNKNOWN here is a G0, which goes through the G0 branch).",
    "g0_untouched": "every float-claim toy (M10, M11, M25) has A3 touching the reading; none has a float claim with A3 "
                    "rewriting only an unread function.",
}


def mutate(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, (old, text.count(old))
        text = text.replace(old, new)
    return text


def pin(src_path):
    text = src_path.read_text()
    pinned = text.replace("HERE = Path(__file__).resolve().parent", f"HERE = Path({str(HERE)!r})", 1)
    assert pinned != text
    return pinned


def run_set(reader, which, module_dir):
    rows = RT.sub(reader, which, module_dir)
    manifest = json.loads((RT.SETS[which] / "MANIFEST.json").read_text())["toys"]
    g = {x["id"]: x for x in rows}
    # v4a2 (svector_ctor alone) reports no A3 state, so its rows are checked by run_toys_a2.checks (no a3 fields)
    chk = RT.checks if reader == "v4a3" else RT.RT.checks
    return {f"{which}:{t['id']}": chk(t, g[t["id"]]) for t in manifest}


def round_(td, name, src_path, mutants, reader, sets):
    base_src = pin(src_path)
    d0 = Path(td) / f"{name}-base"
    d0.mkdir()
    (d0 / src_path.name).write_text(base_src)
    base = {}
    for w in sets:
        base |= run_set(reader, w, d0)
    res = []
    for mid, breaks, pairs in mutants:
        d = Path(td) / f"{name}-{mid}"
        d.mkdir()
        (d / src_path.name).write_text(mutate(base_src, pairs))
        try:
            got = {}
            for w in sets:
                got |= run_set(reader, w, d)
            by = sorted(t for t in base if got[t] != base[t])
            res.append({"id": mid, "breaks": breaks, "killed": bool(by), "killed_by": by, "crash": None})
        except subprocess.CalledProcessError as e:
            res.append({"id": mid, "breaks": breaks, "killed": True, "killed_by": [], "crash": (e.stderr or "")[-400:]})
        if not res[-1]["killed"]:
            res[-1]["meaning"] = MEANING.get(mid, "")
        print(name, mid, "killed" if res[-1]["killed"] else "SURVIVED", res[-1]["killed_by"][:6], flush=True)
    base_fail = sorted(t for t, c in base.items() if not all(c.values()))
    return res, base_fail, len(base)


def main():
    with tempfile.TemporaryDirectory(prefix="a3-mut-") as td:
        a3, a3_fail, n3 = round_(td, "a3", SRC, MUTANTS, "v4a3", ("a3",))
        a2_mutants = [(m, b, [(o, n)]) for m, b, o, n in MA2.MUTANTS]
        a2, a2_fail, n2 = round_(td, "a2", SRC_A2, a2_mutants, "v4a2", ("a2", "a2gap"))
    OUT3.mkdir(parents=True, exist_ok=True)
    rec = {"a3_toys": n3, "a3_base_failing_toys": a3_fail, "a3_mutants": a3,
           "a2_toys": n2, "a2_base_failing_toys": a2_fail, "a2_mutants": a2}
    (OUT3 / "a3_mutation.json").write_text(json.dumps(rec, indent=1) + "\n")
    L = ["# A3 mutation round: mutants of evalpoly_sum.py on the A3 toys; A2's mutants rerun with the gap toys", "",
         f"Killed = some toy's checks differ from those of the unmutated module, or the run crashed. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/mutate_a3.py`.", "",
         f"## evalpoly_sum.py on the {n3} A3 toys (unmutated failing toys: {', '.join(a3_fail) or 'none'})", "",
         "| mutant | breaks | killed | by toys |", "|---|---|---|---|"]
    for r in a3:
        L.append(f"| {r['id']} | {r['breaks']} | {'yes' if r['killed'] else 'NO'} | "
                 f"{', '.join(r['killed_by'][:8]) + (' ...' if len(r['killed_by']) > 8 else '') or ('crash' if r['crash'] else '')} |")
    L += ["", f"{sum(r['killed'] for r in a3)} of {len(a3)} killed.", "", "Survivors:"]
    L += [f"- {r['id']}: {r['meaning']}" for r in a3 if not r["killed"]] or ["- none."]
    L += ["", f"## svector_ctor.py (mutate_a2.MUTANTS) on the {n2} A2 + gap toys (unmutated failing toys: "
          f"{', '.join(a2_fail) or 'none'})", "", "| mutant | breaks | killed | by toys |", "|---|---|---|---|"]
    for r in a2:
        L.append(f"| {r['id']} | {r['breaks']} | {'yes' if r['killed'] else 'NO'} | "
                 f"{', '.join(r['killed_by'][:8]) + (' ...' if len(r['killed_by']) > 8 else '') or ('crash' if r['crash'] else '')} |")
    L += ["", f"{sum(r['killed'] for r in a2)} of {len(a2)} killed.", ""]
    (OUT3 / "A3_MUTATION.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
