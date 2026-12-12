import json, sys, tempfile, subprocess
from pathlib import Path
sys.path.insert(0, "benchmark/differential")
import p1
ids = ("g157-local_max_principle_under_cfl", "g168-local_max_principle_under_cfl")
revs = subprocess.run(["git", "log", "--format=%h", "--reverse", "8cb0129a^..HEAD", "--", "physverify/schemes/linear.py",
                       "physverify/schemes/checks.py", "physverify/schemes/__init__.py"], capture_output=True, text=True).stdout.split()
refs = ["1d0690a2^:physverify", "1d0690a2:physverify"] + [f"{r}:physverify" for r in revs]
cs = {c["id"]: c for c in p1.cases("full")}
with tempfile.TemporaryDirectory() as tmp:
    prev = {}
    for ref in refs:
        root = p1._tree(ref, Path(tmp))
        for i in ids:
            d = p1.checker(root, cs[i])["detail"]
            key = d.split("max_principle_linear ")[1][:90] if "max_principle_linear " in d else d[:90]
            if prev.get(i) != key:
                print(ref, i, key, flush=True)
                prev[i] = key
