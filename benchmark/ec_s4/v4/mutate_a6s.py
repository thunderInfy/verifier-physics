"""Reader v4, A6 single-method applicability (entry 20261211T223154Z, part 5): a mutation round on dispatch_unique.py
with the 35 mutants of mutate_a6.MUTANTS (unchanged) and the new mutants N1-N5 below, each run on the 33 A6 toys
(toys/a6), the 16 round-2 toys (toys/a6r2) and the 12 S toys (toys/a6s), each mutant in a fresh process per set
(run_toys_a6s.py --one v4a6 SET DIR). A mutant is killed when some toy's checks (run_toys_a6r2.checks: verdicts,
reason codes, tags, absent tags, scope, A6 state, the reader's reason text where a toy fixes it) differ from those of
the unmutated module. A run that crashes is reported as a crash, apart from the kills (the step asks for 0). Rounds 1
and 2 (out/a6/A6_MUTATION.md, out/a6/A6_MUTATION_R2.md) are kept as they are.

    uv run python benchmark/ec_s4/v4/mutate_a6s.py    # out/a6/s/A6_MUTATION_S.md and out/a6/s/a6_mutation_s.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTS = HERE / "out" / "a6" / "s"
SRC = HERE / "dispatch_unique.py"
sys.path.insert(0, str(HERE))
import run_toys_a6s as RT  # noqa: E402  (adds a6r2 and a6s to run_toys_a6.SETS)
import mutate_a6 as M6  # noqa: E402  (MUTANTS, pin)
import mutate_a3 as M3  # noqa: E402  (mutate)

SETS = ("a6", "a6r2", RT.SSET)
SINGLE_CALL = "        return single_method(ctx, src, name, info, list(arg_types), frozen, _phase())"
OLD_PATTERN = ('    lines = text.splitlines()\n    s = lines[line - 1] if 0 < line <= len(lines) else ""\n'
               '    return re.fullmatch(r"\\s*(?:@[\\w.]+\\s+)*function\\s+" + re.escape(name) + r"\\s+end\\s*(?:#.*)?", s) '
               "is not None\n")
NEW_PATTERN = ("    if line not in J.bare_declaration_lines(text, name):\n        return False\n"
               '    return all(form == "unqualified" for nm, ln, form in J.overload_definitions(text, {name})\n'
               "               if nm == name and ln == line)\n")
NEW = [
    ("single_check_dropped", "N1: a function's only method read whatever A6's rule says (the code before the entry)",
     [(SINGLE_CALL, "        return frozen")]),
    ("single_maybe_as_yes", "N2: a single method judged maybe read as yes",
     [('    if s == "yes":\n        ctx.single_yes', '    if s in ("yes", "maybe"):\n        ctx.single_yes')]),
    ("single_no_as_yes", "N3: a single method judged no read as yes",
     [('    if s == "yes":\n        ctx.single_yes', '    if s in ("yes", "no"):\n        ctx.single_yes')]),
    ("bare_declaration_pattern_restored", "N4: the one-line `function f end` pattern in place of the parser's record",
     [(NEW_PATTERN, OLD_PATTERN)]),
    ("single_frozen_pick_ignored", "N5: A6 judges a single method also where the frozen resolve found none",
     [('    if frozen[0] is None or info["count"] != 1 or fd is None or frozen[0] is not fd:',
       '    if info["count"] != 1 or fd is None:')]),
]
MUTANTS = [(m, b, p, "round 1") for m, b, p in M6.MUTANTS] + [(m, b, p, "new") for m, b, p in NEW]
# a mutant no input separates from the real code: id -> (site, one-line argument); filled only with an argument that
# holds for every input, never with "no toy has X"
EQUIVALENT: dict[str, tuple[str, str]] = {}


def run_set(module_dir):
    res = {}
    for w in SETS:
        rows = {x["id"]: x for x in RT.sub("v4a6", w, module_dir)}
        for t in RT.manifest(w):
            res[f"{w}:{t['id']}"] = RT.checks(t, rows[t["id"]])
    return res


def main():
    res = []
    with tempfile.TemporaryDirectory(prefix="a6s-mut-") as td:
        base_src = M6.pin(SRC)
        d0 = Path(td) / "base"
        d0.mkdir()
        (d0 / SRC.name).write_text(base_src)
        base = run_set(d0)
        for mid, breaks, pairs, origin in MUTANTS:
            d = Path(td) / mid
            d.mkdir()
            (d / SRC.name).write_text(M3.mutate(base_src, pairs))
            r = {"id": mid, "breaks": breaks, "origin": origin}
            try:
                got = run_set(d)
                by = sorted(t for t in base if got[t] != base[t])
                crashed = sorted(t for t in base if got[t] == {"crash": False} and base[t] != {"crash": False})
                r |= {"killed": bool(by), "killed_by": by, "crash": None, "crashed_toys": crashed,
                      "killed_by_check": sorted(set(by) - set(crashed))}
            except subprocess.CalledProcessError as e:
                r |= {"killed": True, "killed_by": [], "crash": (e.stderr or "")[-400:], "crashed_toys": [],
                      "killed_by_check": []}
            r["status"] = ("killed" if r["killed_by_check"] else "crash kill" if r["killed"]
                           else "equivalent" if mid in EQUIVALENT else "OPEN")
            if mid in EQUIVALENT:
                r["site"], r["argument"] = EQUIVALENT[mid]
            res.append(r)
            print(mid, r["status"], r["killed_by"][:6], flush=True)
    base_fail = sorted(t for t, c in base.items() if not all(c.values()))
    n = {s: sum(r["status"] == s for r in res) for s in ("killed", "crash kill", "equivalent", "OPEN")}
    OUTS.mkdir(parents=True, exist_ok=True)
    rec = {"toys": {w: sum(1 for t in base if t.startswith(w + ":")) for w in SETS}, "base_failing_toys": base_fail,
           "killed": n["killed"], "crash_kills": n["crash kill"], "equivalent": n["equivalent"], "open": n["OPEN"],
           "mutants": res}
    (OUTS / "a6_mutation_s.json").write_text(json.dumps(rec, indent=1) + "\n")

    def short(xs, k=6):
        return ", ".join(xs[:k]) + (" ..." if len(xs) > k else "")

    L = ["# A6 mutation round, single-method applicability: mutants of dispatch_unique.py on the A6, round-2 and S "
         "toys", "",
         f"Entry 20261211T223154Z. The 35 mutants of round 1 (mutate_a6.MUTANTS, unchanged) and the new N1-N5 on the "
         f"{rec['toys']['a6']} A6 toys, the {rec['toys']['a6r2']} round-2 toys and the {rec['toys'][RT.SSET]} S toys. "
         "Killed = some toy's checks differ from those of the unmutated module (verdicts, reason codes, tags, absent "
         "tags, scope, A6 state, the reader's reason text where a toy fixes it), counting only toys that did not crash "
         "under the mutant; a mutant whose only differences are crashes is a crash kill. Rounds 1 and 2 "
         "(out/a6/A6_MUTATION.md, out/a6/A6_MUTATION_R2.md) are unchanged. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/mutate_a6s.py`.", "",
         f"Unmutated failing toys (misses against their manifests): {', '.join(base_fail) or 'none'}.", "",
         "| mutant | origin | breaks | status | by A6 toys | by round-2 toys | by S toys |", "|---|---|---|---|---|---|---|"]
    for r in res:
        k = r["killed_by_check"]
        cols = [short([t for t in k if t.startswith(w + ":")]) for w in SETS]
        L.append(f"| {r['id']} | {r['origin']} | {r['breaks']} | {r['status']} | " + " | ".join(cols) + " |")
    L += ["", f"**{n['killed']} of {len(res)} killed by a toy check, {n['crash kill']} crash kills, "
              f"{n['equivalent']} equivalent, {n['OPEN']} open.**", "",
          "## Equivalent mutants", "", "| site | mutant | why no input separates it from the real code |",
          "|---|---|---|"]
    L += [f"| {r['site']} | {r['id']} | {r['argument']} |" for r in res if r["status"] == "equivalent"] or \
        ["| - | none | - |"]
    L += ["", "Open:"] + ([f"- {r['id']}: {r['breaks']}" for r in res if r["status"] == "OPEN"] or ["- none."])
    (OUTS / "A6_MUTATION_S.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if n["OPEN"] == 0 and n["crash kill"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
