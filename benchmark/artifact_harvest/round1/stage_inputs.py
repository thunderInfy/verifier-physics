"""Build the extraction_agreement.py input dir and the run_round1.py records dir from the landed records (copies).

usage: python3 -I /tmp/w0643-stage.py <repo root> <agree dir> <records dir>
"""
import json
import random
import shutil
import sys
from pathlib import Path

root, agree, recs = (Path(x) for x in sys.argv[1:4])
H = root / "benchmark" / "artifact_harvest"
EX, COL = H / "extracted", H / "collected"
STAGED = Path("/tmp/harvest/adj")
chunks = sorted(d.name for d in EX.iterdir() if d.is_dir())
readj = set(json.loads((H / "readj_chunks.json").read_text())["chunks"])
assert len(chunks) == 31, len(chunks)
agree.mkdir(parents=True)
recs.mkdir(parents=True)
bad = []
for c in chunks:
    e1_label = random.Random(f"20261203:pq:{c}").choice(["P", "Q"])
    e2_label = "Q" if e1_label == "P" else "P"
    d = agree / c
    d.mkdir()
    src = {f"record_{e1_label}.json": EX / c / "e1.json", f"record_{e2_label}.json": EX / c / "e2.json",
           "adjudicated.json": EX / c / "adjudicated.json", "record_L.json": COL / f"{c}.json"}
    if c in readj:
        src["readj.json"] = EX / c / "readj.json"
    elif (EX / c / "readj.json").exists():
        bad.append(f"{c}: readj.json present but not drawn")
    for name, s in src.items():
        shutil.copyfile(s, d / name)
    (recs / c).mkdir()
    shutil.copyfile(EX / c / "adjudicated.json", recs / c / "adjudicated.json")
    how = []
    for name in ("record_P.json", "record_Q.json", "record_L.json"):
        mine, staged = (d / name).read_bytes(), (STAGED / c / name)
        if not staged.exists():
            bad.append(f"{c}/{name}: no staged copy")
            continue
        if mine == staged.read_bytes():
            how.append(f"{name}=bytes")
        elif json.loads(mine) == json.loads(staged.read_bytes()):
            how.append(f"{name}=parsed")
        else:
            bad.append(f"{c}/{name}: differs from staged (bytes and parsed)")
    print(c, "e1->" + e1_label, "readj" if c in readj else "", " ".join(how))
print("MISMATCHES:", bad if bad else "none")
sys.exit(1 if bad else 0)
