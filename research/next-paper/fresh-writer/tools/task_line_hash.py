"""PREREG-S section 5: the task line of pilot unit u07 as the stager shows it, and its hash against population.txt.
Usage: uv run python research/next-paper/fresh-writer/tools/task_line_hash.py ."""
import hashlib
import json
import sys
from pathlib import Path

R = Path(sys.argv[1]).resolve() / "research/next-paper/fresh-writer"
sys.path.insert(0, str(R / "harness"))
import stage_writer as SW  # noqa: E402

uid = 'benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] :: positivity :: positivity :: VERIFIED'
mp = json.loads((R / "harness/controls-v3/population_map.json").read_text())["units"][uid]
refs = json.loads((R / "harness/data/references.json").read_text())["references"]
key = mp["key"]
spec = SW.B.sign_cover().unit_specs({SW.ref_uid(key)})[SW.ref_uid(key)]
fields = SW.task_fields(refs[key], spec)
line = " | ".join(fields)
print(repr(line))
print(repr(SW.task_line("<tag>", refs[key], spec)))
h = hashlib.sha256(SW.SP.staged_spec(spec) + b"\n" + line.encode()).hexdigest()
pop = [l for l in (R / "population.txt").read_text().splitlines() if l.startswith(uid + " |")][0].split(" | ")[-2]
print(h, pop, h == pop)
