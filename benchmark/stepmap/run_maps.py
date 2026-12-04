"""Run layer 1 on the maps of one adapter. Usage:
  python -I run_maps.py ADAPTER.py SRC OUT.json [--no-verdicts]
ADAPTER.py defines maps(src) -> {name: step}, CONTRACT, SHAPE, GLUE. With --no-verdicts (for a repository venv
without physverify's dependencies) only the probe and recogniser run; judge.py attaches the rk_round2 verdicts later
from the JSON. The physverify package is imported from this worktree."""
import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from physverify.stepmap.recognise import recognise  # noqa: E402


def main(argv):
    adapter, src, out = argv[:3]
    spec = importlib.util.spec_from_file_location("adapter", adapter)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    glue = tuple(mod.GLUE) + (os.path.abspath(__file__),)
    res = {}
    for name, step in mod.maps(src).items():
        res[name] = recognise(step, mod.CONTRACT, mod.SHAPE, glue, verdicts="--no-verdicts" not in argv)
        res[name]["adapter"] = os.path.relpath(os.path.abspath(adapter), ROOT)
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, default=str)
        fh.write("\n")


if __name__ == "__main__":
    main(sys.argv[1:])
