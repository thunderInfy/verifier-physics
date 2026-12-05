"""Run layer 2 (s13.4, physverify/stepmap/layer2.py) on the maps of one adapter, in plain doubles. Usage:
  python -I run_layer2.py ADAPTER.py SRC OUT.json [MAP_NAME ...]
ADAPTER.py is the same file run_maps.py uses (maps(src) -> {name: step}, CONTRACT): layer 2 calls the same public-API
map as layer 1. For each map and each problem of the suite: the errors for k = 3..12, the fit (order, spread) and the
13.4 verdict against every p = 1..5 (p >= 5: 'inconclusive in doubles'). Only numpy and the standard library are
needed, so it runs in a repository's venv. The physverify package is imported from this worktree."""
import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from physverify.stepmap import layer2  # noqa: E402


def run(step, contract):
    out = {}
    for name in layer2.SUITE:
        errs = layer2.errors(step, name, contract)
        base = layer2.fit(errs)
        base["verdict_by_p"] = {p: layer2.fit(errs, p)["verdict"] for p in range(1, 6)}
        out[name] = base
    return out


def main(argv):
    adapter, src, outp = argv[:3]
    only = set(argv[3:])
    spec = importlib.util.spec_from_file_location("adapter", adapter)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res = {}
    for name, step in mod.maps(src).items():
        if only and name not in only:
            continue
        res[name] = {"adapter": os.path.relpath(os.path.abspath(adapter), ROOT), "contract": mod.CONTRACT,
                     "suite": run(step, mod.CONTRACT)}
    with open(outp, "w") as fh:
        json.dump(res, fh, indent=1, default=str)
        fh.write("\n")


if __name__ == "__main__":
    main(sys.argv[1:])
