"""PREREG-S section 10 (g): the referee bundles harness/referee_bundles.py makes for all 108 population units, with C1's
statements (the store texts, controls-v3c) as fresh text, in the full run's 5 writer runs of section 4 (order
sha256("P2 arm S tags, 2026-12-14" + "\n" + unit id), sizes 22, 22, 22, 21, 21, named f1 .. f5). The builder scans
every bundle and refuses on any hit. Prints the bundle count and the units and bytes of each bundle.
Usage: uv run python research/next-paper/fresh-writer/tools/bundle_sizes.py . <empty work dir outside the repository>"""
import hashlib
import json
import sys
from pathlib import Path

R = Path(sys.argv[1]).resolve() / "research/next-paper/fresh-writer"
WORK = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(R / "harness"))
import referee_bundles as RB  # noqa: E402
import stage_writer as SW  # noqa: E402

CTRL = R / "harness" / "controls-v3c"
WRITER_OK = {"engine": "codex", "model": "gpt-6.3-astra", "effort": "high", "codex_version": "not a writer run"}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


ids = json.loads((CTRL / "c1_ids.json").read_text())                 # population row id -> unit key
st = json.loads((CTRL / "c1_statements.json").read_text())           # row id -> {"statement": ...}
eq = json.loads((CTRL / "c1_equiv.json").read_text())["units"]       # row id -> equiv record
rows = sorted(ids, key=lambda r: sha(("P2 arm S tags, 2026-12-14" + "\n" + r).encode()))
sizes = [22, 22, 22, 21, 21]
assert len(rows) == sum(sizes) == 108, len(rows)
run = WORK / "run"
stages = {}
i = 0
for n, size in enumerate(sizes, 1):
    name = f"f{n}"
    part = rows[i:i + size]
    i += size
    keys = [ids[r] for r in part]
    stage = WORK / "stage" / name
    man, bad = SW.stage(keys, stage)
    assert bad == [], bad
    stages[name] = stage
    id_of = {k: wid for wid, ks in man["duplicates"].items() for k in ks}
    row_of = {ids[r]: r for r in part}
    stm = {id_of[k]: {"statement": st[row_of[k]]["statement"], "notes": ""} for k in keys}
    d = run / "writer" / name
    d.mkdir(parents=True)
    (d / "stage-manifest.json").write_text(json.dumps(man))
    sb = json.dumps(stm, ensure_ascii=False).encode()
    (d / "statements.json").write_bytes(sb)
    recs = {k: {**eq[row_of[k]], "ref": k, "id": id_of[k]} for k in keys}
    refs_sha = sha((R / "harness" / "data" / "references.json").read_bytes())
    (d / "equiv.json").write_text(json.dumps(
        {"scoring": "per-direction v3c", "heartbeats": 4000000, "units": recs,
         "inputs": {"statements_sha256": sha(sb), "refs_sha256": refs_sha, "skipped": []}}, ensure_ascii=False))
    (d / "statements.clean.json").write_text(json.dumps(WRITER_OK))

res = RB.build(run, stages)
print("bundles:", len(res["bundles"]))
for b in res["bundles"]:
    print(" ", len(b["members"]), "units,", b["bytes"], "bytes")
print("units bundled:", sum(len(b["members"]) for b in res["bundles"]),
      "not bundled:", len(json.loads(res["manifest"])["not_bundled"]))
