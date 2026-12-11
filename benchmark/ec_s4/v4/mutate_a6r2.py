"""Reader v4, A6 [dispatch:unique] mutation round 2 (entry 20261211T204516Z): the 35 mutants of mutate_a6.MUTANTS,
unchanged, run on the 33 A6 toys (toys/a6) and the 16 round-2 toys (toys/a6r2), each mutant in a fresh process per
set (run_toys_a6r2.py --one v4a6 SET DIR). A mutant is killed when some toy's checks (run_toys_a6r2.checks: the
round-1 checks plus the reader's reason text where a round-2 toy fixes it) differ from those of the unmutated module,
or the run crashes. Round 1 (out/a6/A6_MUTATION.md, a6_mutation.json) is kept as is.

Every round-1 survivor must be closed: killed (the report names the round-2 toy the entry planned for it, and every
toy that kills it), or listed in EQUIVALENT with a one-line argument. The entry claims no equivalent mutant.

    uv run python benchmark/ec_s4/v4/mutate_a6r2.py    # out/a6/A6_MUTATION_R2.md and out/a6/r2/a6_mutation_r2.json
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
import run_toys_a6r2 as RT  # noqa: E402  (adds the a6r2 set to run_toys_a6.SETS)
import mutate_a6 as M6  # noqa: E402  (MUTANTS, pin)
import mutate_a3 as M3  # noqa: E402  (mutate)

SETS = ("a6", RT.R2SET)
ROUND1 = json.loads((OUT6 / "a6_mutation.json").read_text())
SURVIVORS_R1 = [m["id"] for m in ROUND1["mutants"] if not m["killed"]]
# a mutant no input separates from the real code: id -> one-line argument (the entry claims none)
EQUIVALENT: dict[str, str] = {}


def planned():
    """Round-1 survivor -> the round-2 toys the entry aimed at it."""
    out = {}
    for t in RT.manifest(RT.R2SET):
        out.setdefault(t["kills"], []).append(f"{RT.R2SET}:{t['id']}")
    out.setdefault("reason_not_rewritten", [])
    out["reason_not_rewritten"] += [f"{RT.R2SET}:{t['id']}" for t in RT.manifest(RT.R2SET)
                                    if t["expected"].get("reader_reason_contains") and t["expected"]["a6"] == "refused"]
    return out


def run_set(module_dir):
    res = {}
    for w in SETS:
        rows = {x["id"]: x for x in RT.sub("v4a6", w, module_dir)}
        for t in RT.manifest(w):
            res[f"{w}:{t['id']}"] = RT.checks(t, rows[t["id"]])
    return res


def main():
    plan = planned()
    res = []
    with tempfile.TemporaryDirectory(prefix="a6r2-mut-") as td:
        base_src = M6.pin(SRC)
        d0 = Path(td) / "base"
        d0.mkdir()
        (d0 / SRC.name).write_text(base_src)
        base = run_set(d0)
        for mid, breaks, pairs in M6.MUTANTS:
            d = Path(td) / mid
            d.mkdir()
            (d / SRC.name).write_text(M3.mutate(base_src, pairs))
            r = {"id": mid, "breaks": breaks, "round1_survivor": mid in SURVIVORS_R1}
            try:
                got = run_set(d)
                by = sorted(t for t in base if got[t] != base[t])
                r |= {"killed": bool(by), "killed_by": by, "crash": None}
            except subprocess.CalledProcessError as e:
                r |= {"killed": True, "killed_by": [], "crash": (e.stderr or "")[-400:]}
            if r["round1_survivor"]:
                r["planned"] = plan.get(mid, [])
                r["killed_by_planned"] = sorted(set(r["planned"]) & set(r["killed_by"]))
            r["status"] = ("killed" if r["killed"] else "equivalent" if mid in EQUIVALENT else "OPEN")
            if mid in EQUIVALENT:
                r["argument"] = EQUIVALENT[mid]
            res.append(r)
            print(mid, r["status"], r["killed_by"][:6], flush=True)
    base_fail = sorted(t for t, c in base.items() if not all(c.values()))
    n_k = sum(r["status"] == "killed" for r in res)
    n_e = sum(r["status"] == "equivalent" for r in res)
    n_o = sum(r["status"] == "OPEN" for r in res)
    (OUT6 / "r2").mkdir(parents=True, exist_ok=True)
    rec = {"toys": {w: sum(1 for t in base if t.startswith(w + ":")) for w in SETS}, "base_failing_toys": base_fail,
           "killed": n_k, "equivalent": n_e, "open": n_o, "mutants": res}
    (OUT6 / "r2" / "a6_mutation_r2.json").write_text(json.dumps(rec, indent=1) + "\n")

    def short(xs, n=8):
        return ", ".join(xs[:n]) + (" ..." if len(xs) > n else "")

    L = ["# A6 mutation round 2: mutants of dispatch_unique.py on the A6 toys and the round-2 toys", "",
         "Entry 20261211T204516Z. The 35 mutants of round 1 (mutate_a6.MUTANTS, unchanged) on the "
         f"{rec['toys']['a6']} A6 toys and the {rec['toys'][RT.R2SET]} round-2 toys (R1-R16). Killed = some toy's "
         "checks differ from those of the unmutated module (round-1 checks, plus the reader's reason text where a "
         "round-2 toy fixes it), or the run crashed. Round 1 is out/a6/A6_MUTATION.md, unchanged. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/mutate_a6r2.py`.", "",
         f"Unmutated failing toys: {', '.join(base_fail) or 'none'} (the two round-1 misses are a6:macro_method and "
         "a6:sibling_abstract).", "",
         "| mutant | breaks | round 1 | round 2 | by round-1 toys | by round-2 toys |", "|---|---|---|---|---|---|"]
    for r in res:
        r1 = "survived" if r["round1_survivor"] else "killed"
        a = [t for t in r["killed_by"] if t.startswith("a6:")]
        b = [t for t in r["killed_by"] if t.startswith(RT.R2SET + ":")]
        st = r["status"] + (" (crash)" if r.get("crash") else "")
        L.append(f"| {r['id']} | {r['breaks']} | {r1} | {st} | {short(a)} | {short(b)} |")
    L += ["", f"**{n_k} of {len(res)} killed, {n_e} equivalent, {n_o} open.**", "",
          "## The 17 round-1 survivors", "",
          "| survivor | planned toy (entry) | status | killed by the planned toy | every round-2 toy that kills it |",
          "|---|---|---|---|---|"]
    for r in res:
        if not r["round1_survivor"]:
            continue
        b = [t for t in r["killed_by"] if t.startswith(RT.R2SET + ":")]
        L.append(f"| {r['id']} | {short(r['planned'], 4)} | {r['status']} | "
                 f"{'yes' if r['killed_by_planned'] else 'NO'} | {short(b)} |")
    L += ["", "Equivalent mutants (one line each on why no input separates them from the real code):"]
    L += [f"- {r['id']}: {r['argument']}" for r in res if r["status"] == "equivalent"] or ["- none."]
    L += ["", "Open:"] + ([f"- {r['id']}: {r['breaks']}" for r in res if r["status"] == "OPEN"] or ["- none."])
    (OUT6 / "A6_MUTATION_R2.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if n_o == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
