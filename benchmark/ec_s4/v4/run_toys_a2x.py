"""A2 amendment (entry benchmark/prereg/20261211T212426Z-ec-s4-v4-a2-cross-function-index.md): the a2x toys and the
A2 gap toys G1-G4, each run through two stacks, each in its own subprocess:

  a2 = tripwire_v4 (source as written) + svector_ctor.check_key (A1 pre-pass, v4 reader, A2)
  a6 = tripwire_v4 + dispatch_unique.check_key (A6 around evalpoly_sum, which runs svector_ctor inside: main's full v4)

with this directory's svector_ctor.py ("new") or main's (--label main: svector_ctor.py at the entry's main commit,
written to a temporary directory). Checks: run_toys_a3.checks (verdicts, reason codes, tags, absent tags, scope, A2
and A3 state) and, on the a2x toys, whether A2 failure (viii) is present as expected; with --label main the counted
verdict is checked against the entry's prediction for main instead ("main").

    uv run python benchmark/ec_s4/v4/run_toys_a2x.py [--label new|main] [--out DIR]
        # DIR/a2x/TOYS_A2X[_MAIN].md and DIR/a2x/toys_a2x[_main].json
    uv run python benchmark/ec_s4/v4/run_toys_a2x.py --one STACK SET [MODULE_DIR]   (internal: JSON rows)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import run_toys_a3 as R3  # noqa: E402  (load, checks; nothing runs on import)

MAIN_COMMIT = "ac4dd8e3acddc98d9f59cf9b32044b2276016832"     # the entry's main
SETS = {"a2x": HERE / "toys" / "a2x", "a2gap": HERE / "toys" / "a2gap"}
ALL_SETS = SETS | {"a2": HERE / "toys" / "a2"}     # the mutation round also runs the 43 A2 toys
STACKS = ("a2", "a6")


def one(stack: str, which: str, module_dir: str | None = None, sets=None):
    sets = sets or ALL_SETS
    if module_dir:
        sys.path.insert(0, module_dir)
    import tripwire_v4 as TW  # noqa: PLC0415
    import svector_ctor as A2  # noqa: PLC0415
    if module_dir:
        assert Path(A2.__file__).resolve().parent == Path(module_dir).resolve(), A2.__file__
    else:
        assert Path(A2.__file__).resolve().parent == HERE, A2.__file__
    check = A2.check_key
    if stack == "a6":
        import dispatch_unique as A6  # noqa: PLC0415
        assert A6.A3.A2 is A2
        check = A6.check_key
    manifest = json.loads((sets[which] / "MANIFEST.json").read_text())["toys"]
    print(json.dumps([R3.run_one(TW, check, sets[which], t, True) for t in manifest]))


def sub(stack, which, module_dir=None, script=None):
    cp = subprocess.run([sys.executable, "-I", str(script or Path(__file__).resolve()), "--one", stack, which]
                        + ([str(module_dir)] if module_dir else []), capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def pinned(text: str) -> str:
    """A copy of svector_ctor.py that runs from another directory (HERE pinned to this directory)."""
    out = text.replace("HERE = Path(__file__).resolve().parent", f"HERE = Path({str(HERE)!r})", 1)
    assert out != text
    return out


def main_module(td: Path) -> Path:
    text = subprocess.run(["git", "-C", str(REPO), "show", f"{MAIN_COMMIT}:benchmark/ec_s4/v4/svector_ctor.py"],
                          capture_output=True, text=True, check=True).stdout
    d = td / "main"
    d.mkdir()
    (d / "svector_ctor.py").write_text(pinned(text))
    return d


def viii(g) -> bool:
    return any(f.startswith("(viii)") for f in g.get("a2_failures") or [])


def checks(t, g, label="new", stack="a6"):
    e = t["expected"]
    if label == "main" and "main" in e:
        allowed = e["main"] if isinstance(e["main"], list) else [e["main"]]
        return {"counted_vs_main_prediction": g["counted"] in allowed}
    c = R3.checks(t, g)
    if stack == "a2":          # no A3 in this stack: its state is not recorded
        c.pop("a3", None)
        c.pop("a3_touched", None)
    if "a2_viii" in e:
        c["a2_viii"] = viii(g) == e["a2_viii"]
    return c


def run_all(module_dir=None, stacks=STACKS, sets=tuple(SETS)):
    return {(s, w): sub(s, w, module_dir) for s in stacks for w in sets}


def main(out: Path, label: str) -> int:
    with tempfile.TemporaryDirectory(prefix="a2x-") as td:
        md = main_module(Path(td)) if label == "main" else None
        res = run_all(md)
    rows, L = {}, ["# A2 amendment toys (entry 20261211T212426Z): expected vs got" + (" on MAIN's svector_ctor.py"
                                                                                     if label == "main" else ""), "",
                   "a2 = tripwire_v4.py + svector_ctor.py (A1 pre-pass, v4 reader, A2); a6 = tripwire_v4.py + "
                   "dispatch_unique.py (A6 around evalpoly_sum.py around svector_ctor.py: the full v4). "
                   + (f"svector_ctor.py from {MAIN_COMMIT} (main when the entry was written); the a2x toys are "
                      "checked against the entry's prediction for main, the gap toys against their own "
                      "expectations. " if label == "main" else "svector_ctor.py of this tree. ")
                   + "viii = A2 failure (viii) (rebound index name) present. Regenerate: "
                   f"`uv run python benchmark/ec_s4/v4/run_toys_a2x.py --label {label}`.", ""]
    ok = True
    for w in SETS:
        manifest = json.loads((SETS[w] / "MANIFEST.json").read_text())["toys"]
        by = {s: {x["id"]: x for x in res[(s, w)]} for s in STACKS}
        out_rows = []
        for t in manifest:
            r = {"id": t["id"], "entry": t.get("entry"), "expected": t["expected"]}
            for s in STACKS:
                g = by[s][t["id"]]
                c = checks(t, g, label, s)
                r[s] = g
                r[f"checks_{s}"] = c
            r["pass"] = all(all(r[f"checks_{s}"].values()) for s in STACKS)
            out_rows.append(r)
        rows[w] = out_rows
        ok &= all(x["pass"] for x in out_rows)
        L += [f"## {w}", "", "| toy | entry | expected | a2 stack | a6 stack | a2 state | viii | pass |",
              "|---|---|---|---|---|---|---|---|"]
        for x in out_rows:
            e = x["expected"]
            ex = (e["main"] if label == "main" and "main" in e else
                  e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else ""))
            cells = []
            for s in STACKS:
                g = x[s]
                cells.append(g["counted"] + (f" ({g['counted_reason']})" if g["counted_reason"] else "")
                             + (f" [{' '.join(g['counted_tags'])}]" if g["counted_tags"] else ""))
            bad = [f"{s}:{k}" for s in STACKS for k, v in x[f"checks_{s}"].items() if not v]
            L.append(f"| {x['id']} | {x['entry'] or ''} | {ex} | {cells[0]} | {cells[1]} | {x['a2'].get('a2')} | "
                     f"{'yes' if viii(x['a2']) else ''} | {'yes' if x['pass'] else 'NO: ' + ', '.join(bad)} |")
        n = sum(x["pass"] for x in out_rows)
        L += ["", f"{n} / {len(out_rows)} as expected.", ""]
    sfx = "_main" if label == "main" else ""
    d = out / "a2x"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"toys_a2x{sfx}.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (d / f"TOYS_A2X{sfx.upper()}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--label", choices=["new", "main"], default="new")
    ap.add_argument("--one", nargs="+", metavar="STACK SET [MODULE_DIR]")
    a = ap.parse_args()
    if a.one:
        one(*a.one)
    else:
        sys.exit(main(Path(a.out), a.label))
