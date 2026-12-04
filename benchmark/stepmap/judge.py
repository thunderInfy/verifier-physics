"""Attach rk_round2 verdicts to a run_maps.py --no-verdicts output. Usage: uv run python judge.py IN.json OUT.json"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from physverify.stepmap.recognise import RK_FORM, ABI, attach_verdicts  # noqa: E402

if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    for res in data.values():
        if res["verdict"] in (RK_FORM, ABI):
            attach_verdicts(res)
    with open(sys.argv[2], "w") as fh:
        json.dump(data, fh, indent=1, default=str)
        fh.write("\n")
