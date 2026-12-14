"""Emit the local-maximum-principle claim files of the two paired units, as the tree it runs in writes them.

Usage (run with cwd = the root of a checkout, and that checkout first on the import path):
  PYTHONPATH=<tree> python <this file> <tree> <out.json>

Used by extract_10ii.py twice: in a checkout of the parent of the fixing commit (the pre-fix text) and in this
repository (the fixed text). For each paired unit it writes {unit id: {"name", "sha", "src", "record"}}: the whole
Lean file `tools/sign_cover.py` emits for the unit (the function is `source` before the fix and `harten_source`
after it), its sha (the first 20 hex digits of sha256, as `sign_cover.sha`), and the Lean record that tree's
`benchmark/sign_cover/lean_harten_results.json` holds under that sha (None if it holds none).
"""

import importlib.util
import json
import sys
from pathlib import Path

UNITS = ('benchmark/outside ["lax-friedrichs-global-advection.json", {}]', "schemes/limiters/advection-minmod.json")


def main() -> int:
    tree, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    sys.path.insert(0, str(tree))
    spec = importlib.util.spec_from_file_location("sign_cover_tree", tree / "tools" / "sign_cover.py")
    sc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sc)
    import physverify
    assert Path(physverify.__file__).resolve().is_relative_to(tree), (physverify.__file__, tree)
    emit = getattr(sc, "harten_source", None) or sc.source
    _, store = sc.main_store()
    obs = sc.harten_obligations(store)
    results = json.loads(Path(sc.HARTEN_RESULTS).read_text())["theorems"]
    res = {}
    for uid in UNITS:
        ob = obs[uid]
        src = emit(ob)
        h = sc.sha(src)
        rec = results.get(h)
        res[uid] = {"name": ob[-1][0], "sha": h, "src": src,
                    "record": None if rec is None else {k: rec[k] for k in ("name", "status", "unit", "seconds")}}
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    for uid, r in res.items():
        print(uid, r["name"], r["sha"], r["record"] and r["record"]["status"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
