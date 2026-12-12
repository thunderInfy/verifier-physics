"""Reader-wide index allowlist (entry benchmark/prereg/20261212T012511Z-ec-s4-v4-index-allowlist.md): the ix toys,
and (after the code) the a2x and a2gap toys, each run through two stacks, each in its own subprocess:

  a2 = tripwire_v4 (source as written) + svector_ctor.check_key (A1 pre-pass, v4 reader, A2, the rule IX)
  a6 = tripwire_v4 + dispatch_unique.check_key (A6 around evalpoly_sum, which runs svector_ctor inside: the full v4)

with this directory's svector_ctor.py and index_allowlist.py ("new") or main's svector_ctor.py (--label main:
svector_ctor.py at main 85ed2f5e, written to a temporary directory). Checks (new): run_toys_a3.checks (verdicts,
reason codes, tags, absent tags, scope, A2 state) plus the class of the rule's first failure ("ix", ix toys) or the
presence of A2 failure (viii) (a2x toys, as run_toys_a2x.checks); with --label main the counted verdict against the
entry's prediction for main. Every counted VERIFIED / REFUTED is also judged against the Julia record
(out/ix/julia_ix.json): a toy whose flux throws or does not load in Julia, for either input kind, is a false verdict;
a VERIFIED where Julia differs from the reference too.

    uv run python benchmark/ec_s4/v4/run_toys_ix.py [--label new|main] [--out DIR]
        # DIR/ix/TOYS_IX[_MAIN].md and DIR/ix/toys_ix[_main].json
    uv run python benchmark/ec_s4/v4/run_toys_ix.py --one STACK SET [MODULE_DIR]   (internal: JSON rows)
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
import run_toys_a3 as R3  # noqa: E402  (run_one, checks; nothing runs on import)
import run_toys_a2x as RX  # noqa: E402  (pinned, viii, checks)

MAIN_COMMIT = "85ed2f5e7a0f90c2c6057fc6bc38ef2afe680020"     # the entry's main
SETS = {"ix": HERE / "toys" / "ix", "a2x": HERE / "toys" / "a2x", "a2gap": HERE / "toys" / "a2gap"}
ALL_SETS = SETS | {"a2": HERE / "toys" / "a2"}     # the mutation round also runs the 43 A2 toys
STACKS = ("a2", "a6")


def ix_failures(r) -> list:
    """The rule's failures in a result: certificate["ix"] (A2 inactive) or A2's (viii) failures (A2 active)."""
    cert = r.get("certificate") or {}
    if cert.get("ix"):
        return cert["ix"]["failures"]
    return [f for f in (cert.get("a2") or {}).get("failures") or [] if f["cond"] == "viii"]


def run_one(TW, check, d: Path, t: dict) -> dict:
    box = {}

    def chk(*a, **k):
        box["r"] = check(*a, **k)
        return box["r"]

    g = R3.run_one(TW, chk, d, t, True)
    f = ix_failures(box["r"])
    g["ix_failures"] = [f"[{x.get('cls')}] {x['why']}" for x in f]
    g["ix"] = f[0].get("cls") if f else None
    g["ix_record"] = bool((box["r"].get("certificate") or {}).get("ix"))
    return g


def one(stack: str, which: str, module_dir: str | None = None):
    if module_dir:
        sys.path.insert(0, module_dir)
    import tripwire_v4 as TW  # noqa: PLC0415
    import svector_ctor as A2  # noqa: PLC0415
    want = Path(module_dir).resolve() if module_dir else HERE
    assert Path(A2.__file__).resolve().parent == want, A2.__file__
    check = A2.check_key
    if stack == "a6":
        import dispatch_unique as A6  # noqa: PLC0415
        assert A6.A3.A2 is A2
        check = A6.check_key
    manifest = json.loads((ALL_SETS[which] / "MANIFEST.json").read_text())["toys"]
    print(json.dumps([run_one(TW, check, ALL_SETS[which], t) for t in manifest]))


def sub(stack, which, module_dir=None):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", stack, which]
                        + ([str(module_dir)] if module_dir else []), capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def main_module(td: Path) -> Path:
    text = subprocess.run(["git", "-C", str(REPO), "show", f"{MAIN_COMMIT}:benchmark/ec_s4/v4/svector_ctor.py"],
                          capture_output=True, text=True, check=True).stdout
    d = td / "main"
    d.mkdir()
    (d / "svector_ctor.py").write_text(RX.pinned(text))
    return d


def checks(t, g, label="new", stack="a6"):
    e = t["expected"]
    if label == "main":
        allowed = e["main"] if isinstance(e["main"], list) else [e["main"]]
        return {"counted_vs_main_prediction": g["counted"] in allowed}
    c = RX.checks(t, g, "new", stack)
    if "ix" in e:
        c["ix"] = g["ix"] == e["ix"]
    return c


def julia_record():
    p = OUT / "ix" / "julia_ix.json"
    if not p.exists():
        return {}
    return {r["id"]: r for r in json.loads(p.read_text())["toys"]}


def false_verdict(g, jl) -> str | None:
    """'false VERIFIED' / 'false REFUTED' if the counted verdict is decided and Julia does not compute that flux."""
    if jl is None or g["counted"] not in ("VERIFIED", "REFUTED"):
        return None
    gots = [jl[k]["got"] for k in ("svector", "vector")]
    for x in gots:      # correction 20261212T083000Z: an unknown label raises (it returned None: silently not scored)
        if not (x.startswith(("throws", "load error")) or x in ("driver failed", "reference",
                                                                  "differs from the reference")):
            raise ValueError(f"Julia label {x!r} is not one the rule knows")
    if any(x.startswith("throws") or x.startswith("load error") or x == "driver failed" for x in gots):
        return f"false {g['counted']}"
    if g["counted"] == "VERIFIED" and any(x == "differs from the reference" for x in gots):
        return "false VERIFIED"
    return None


def main(out: Path, label: str) -> int:
    sets = ("ix",) if label == "main" else tuple(SETS)
    with tempfile.TemporaryDirectory(prefix="ix-") as td:
        md = main_module(Path(td)) if label == "main" else None
        res = {(s, w): sub(s, w, md) for s in STACKS for w in sets}
    jl = julia_record()
    rows, L = {}, ["# Index allowlist toys (entry 20261212T012511Z): expected vs got"
                   + (" on MAIN's svector_ctor.py" if label == "main" else ""), "",
                   "a2 = tripwire_v4.py + svector_ctor.py (A1 pre-pass, v4 reader, A2, the rule IX); a6 = "
                   "tripwire_v4.py + dispatch_unique.py (A6 around evalpoly_sum.py around svector_ctor.py: the full "
                   "v4). " + (f"svector_ctor.py from main {MAIN_COMMIT} (before this entry's code); each toy's "
                              "counted verdict is checked against the entry's prediction for main. " if label == "main"
                              else "svector_ctor.py and index_allowlist.py of this tree. ")
                   + "ix = class of the rule's first failure (A2 inactive: certificate['ix']; A2 active: its (viii) "
                   "failures). false = a decided verdict where Julia (out/ix/julia_ix.json, SVector or Vector "
                   f"states) throws, does not load, or (VERIFIED) differs. Regenerate: "
                   f"`uv run python benchmark/ec_s4/v4/run_toys_ix.py --label {label}`.", ""]
    ok = True
    n_false = []
    for w in sets:
        manifest = json.loads((ALL_SETS[w] / "MANIFEST.json").read_text())["toys"]
        by = {s: {x["id"]: x for x in res[(s, w)]} for s in STACKS}
        out_rows = []
        for t in manifest:
            r = {"id": t["id"], "entry": t.get("entry"), "expected": t["expected"]}
            for s in STACKS:
                g = by[s][t["id"]]
                r[s] = g
                r[f"checks_{s}"] = checks(t, g, label, s)
                r[f"false_{s}"] = false_verdict(g, jl.get(t["id"])) if w == "ix" else None
            r["pass"] = all(all(r[f"checks_{s}"].values()) for s in STACKS)
            out_rows.append(r)
            if any(r[f"false_{s}"] for s in STACKS):
                n_false.append(t["entry"] + " " + t["id"] + ": " + ", ".join(
                    f"{s} {r[f'false_{s}']}" for s in STACKS if r[f"false_{s}"]))
        rows[w] = out_rows
        ok &= all(x["pass"] for x in out_rows)
        L += [f"## {w}", "", "| toy | entry | expected | a2 stack | a6 stack | ix (a2 / a6) | false | pass |",
              "|---|---|---|---|---|---|---|---|"]
        for x in out_rows:
            e = x["expected"]
            ex = (str(e["main"]) if label == "main" else
                  e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
                  + (f", ix {e['ix']}" if e.get("ix") else ""))
            cells = []
            for s in STACKS:
                g = x[s]
                cells.append(g["counted"] + (f" ({g['counted_reason']})" if g["counted_reason"] else "")
                             + (f" [{' '.join(g['counted_tags'])}]" if g["counted_tags"] else ""))
            bad = [f"{s}:{k}" for s in STACKS for k, v in x[f"checks_{s}"].items() if not v]
            fl = "; ".join(f"{s}: {x[f'false_{s}']}" for s in STACKS if x[f"false_{s}"])
            L.append(f"| {x['id']} | {x['entry'] or ''} | {ex} | {cells[0]} | {cells[1]} | "
                     f"{x['a2']['ix'] or ''} / {x['a6']['ix'] or ''} | {fl} | "
                     f"{'yes' if x['pass'] else 'NO: ' + ', '.join(bad)} |")
        n = sum(x["pass"] for x in out_rows)
        L += ["", f"{n} / {len(out_rows)} as expected.", ""]
    L += ["## False verdicts (against the Julia record)", ""]
    L += [f"- {x}" for x in n_false] or ["None."]
    L += ["", f"{len(n_false)} toys with a false verdict on some stack.", ""]
    sfx = "_main" if label == "main" else ""
    d = out / "ix"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"toys_ix{sfx}.json").write_text(json.dumps({"rows": rows, "false": n_false}, indent=1, default=str) + "\n")
    (d / f"TOYS_IX{sfx.upper()}.md").write_text("\n".join(L) + "\n")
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
