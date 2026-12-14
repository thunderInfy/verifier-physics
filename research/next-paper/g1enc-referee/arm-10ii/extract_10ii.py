"""Write sources/: the Lean file Lean accepted for every unit of arm 10.ii, so build_10ii.py can run without Lean.

Usage:
  uv run python research/next-paper/g1enc-referee/arm-10ii/extract_10ii.py --pre-tree <dir> [--check]

<dir> is a checkout of build_10ii.PRE_COMMIT (the parent of the fixing commit), e.g. made with
`git worktree add --detach /tmp/pre <PRE_COMMIT>`. Read-only with respect to the repository and to <dir>; it writes
only sources/ (with --check it writes nothing and exits 1 if sources/ differs from what it would write).

How each file is obtained (no Lean is run):
  store units (standing targets, decoys): the checker's own Lean path for the unit (papers/scheme-claims/
    measure_lean.py `units()`) runs under measure_lean.Replay on the store, which answers every Lean call from the
    store by the sha of the theorem file. The captured files must have exactly the shas the store recorded for the
    unit, in the same order, and the replayed verdicts must equal the stored ones. The files of the unit's verdict
    (build_10ii.theorem_names) are kept.
  paired units: lmp_sources.py, run once in <dir> (the pre-fix text) and once here (the fixed text): the whole file
    tools/sign_cover.py emits for the unit, its sha and the Lean record its tree holds under that sha.
  monotone units (revision 2): the gluing file tools/sign_cover.py emits here for the unit (`gluing_obligations` on
    the store, `gluing_source`), whose last theorem is `<tag>_monotone3`; its sha must have an accepted record of
    that unit and theorem in benchmark/sign_cover/lean_gluing_results.json.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_10ii as B  # noqa: E402

ROOT = B.ROOT


def store_sources(units: list[dict], st: dict) -> tuple[dict, dict[str, str]]:
    ml = B._load("measure_lean_ro", ROOT / "papers" / "scheme-claims" / "measure_lean.py")
    from physverify import lean_backend as lb
    units = [u for u in units if u["role"] != "paired" and not u.get("gluing")]
    want = {u["uid"] for u in units}
    thunks = {uid: go for uid, kind, go in ml.units() if uid in want}
    assert set(thunks) == want, want - set(thunks)
    index, files = {}, {}
    for uid in sorted(want):
        rec = st["specs"][uid]
        captured = []
        with ml.Replay(st) as rp:
            inner = lb._run

            def run(src, timeout, inner=inner):
                captured.append(src)
                return inner(src, timeout)
            lb._run = run
            decided = thunks[uid]()
        used = [list(x) for x in rp.used]
        assert not rp.pending, (uid, "theorems not in the store")
        assert used == [list(x) for x in rec["theorems"]], (uid, used, rec["theorems"])
        assert [ml.sha(s) for s in captured] == [h for _, h in used]
        assert [(c["claim"], c["verdict"], c["guarantee"]) for c in decided["claims"]] == \
            [(c["claim"], c["verdict"], c["guarantee"]) for c in rec["claims"]], (uid, decided["claims"])
        by_name = {n: (h, s) for (n, h), s in zip(used, captured)}
        for u in units:
            if u["uid"] == uid and u["role"] != "paired":
                index[B.key_of(u)] = {"theorems": [[n, by_name[n][0]] for n in u["theorems"]]}
                for n in u["theorems"]:
                    files[by_name[n][0]] = by_name[n][1]
        print(f"{uid}: {len(used)} theorems replayed, kept {sum(1 for u in units if u['uid'] == uid)} unit(s)")
    return index, files


def paired_sources(pre_tree: Path) -> tuple[dict, dict[str, str]]:
    out, files = {}, {}
    helper = HERE / "lmp_sources.py"
    with tempfile.TemporaryDirectory(prefix="w10ii-") as tmp:
        for version, tree in (("pre", pre_tree), ("fixed", ROOT)):
            dest = Path(tmp) / f"{version}.json"
            subprocess.run([sys.executable, str(helper), str(tree), str(dest)], check=True)
            for uid, e in json.loads(dest.read_text()).items():
                out.setdefault(uid, {})[version] = {k: e[k] for k in ("name", "sha", "record")}
                files[e["sha"]] = e["src"]
    return out, files


def gluing_sources(st: dict) -> tuple[dict, dict[str, str]]:
    sc = B.sign_cover()
    obs = sc.gluing_obligations(st)
    results = json.loads((ROOT / B.GLUE_RESULTS).read_text())["theorems"]
    out, files = {}, {}
    for uid in B.MONOTONE:
        ob = obs[uid]
        assert not isinstance(ob, str), (uid, ob)
        src = sc.gluing_source(ob)
        h, name = sc.sha(src), ob[-1][0]
        rec = results.get(h)
        assert rec is not None and rec["status"] == "accepted" and rec["name"] == name and rec["unit"] == uid, \
            (uid, h, rec and {k: rec[k] for k in ("name", "status", "unit")})
        out[uid] = {"name": name, "sha": h, "record": {k: rec[k] for k in ("name", "status", "unit", "seconds")}}
        files[h] = src
        print(f"{uid}: {name} {h} accepted ({len(src)} chars)")
    return out, files


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pre-tree", type=Path, required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=a.pre_tree, capture_output=True, text=True).stdout.strip()
    if head != B.PRE_COMMIT:
        print(f"REFUSED: {a.pre_tree} is at {head!r}, not {B.PRE_COMMIT}")
        return 1
    st = B.store()
    units = B.tagged(B.select(st))
    sidx, sfiles = store_sources(units, st)
    pidx, pfiles = paired_sources(a.pre_tree.resolve())
    gidx, gfiles = gluing_sources(st)
    index = {"store": B.STORE, "pre_commit": B.PRE_COMMIT, "fix_commit": B.FIX_COMMIT,
             "harten_results": B.HARTEN_RESULTS, "store_units": dict(sorted(sidx.items())), "paired": pidx,
             "gluing_results": B.GLUE_RESULTS, "gluing": dict(sorted(gidx.items()))}
    want = {B.SOURCES / f"{h}.lean": s.encode() for h, s in {**sfiles, **pfiles, **gfiles}.items()}
    want[B.SOURCES / "index.json"] = (json.dumps(index, indent=1, ensure_ascii=False) + "\n").encode()
    bad = []
    for p, data in sorted(want.items()):
        if a.check:
            if not p.is_file() or p.read_bytes() != data:
                bad.append(f"differs: {p.relative_to(ROOT)}")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
    stray = [p for p in B.SOURCES.glob("*") if p not in want]
    if a.check:
        bad += [f"stray: {p.relative_to(ROOT)}" for p in stray]
    else:
        for p in stray:
            p.unlink()
    print(f"{len(want) - 1} source files ({len(sfiles)} store, {len(pfiles)} paired, {len(gfiles)} gluing)")
    print("\n".join(bad) if bad else "ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
