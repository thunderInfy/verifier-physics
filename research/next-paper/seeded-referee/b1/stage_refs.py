"""Stage the reference directories of reference-access B1 (PREREG.md section 10), or refuse.

Usage (from the repository root):
  python3 -I research/next-paper/seeded-referee/b1/stage_refs.py --out DIR            # the 9 main bundles
  python3 -I research/next-paper/seeded-referee/b1/stage_refs.py --out DIR --pilot    # the 2 pilot bundles (a check only)

For every bundle of the run, it writes DIR/<bundle id>/ref/<file id>.lean, one file per unit of the bundle, and
DIR/REFS.SHA256SUMS (the sha256 of every written file, by its path under DIR, sorted). Reference mode reads them as
`python3 -I b1/author/b1.py BUNDLE --reference DIR/<bundle id>/ref --out FILE` (b1/author/README.md, "How to run").

The reference of a unit is the base statement its item was derived from: the `statement` of the row of
`faithful/run/bases.json` whose `id` is the item's `base` in `key/key.json`. Every other committed record that names
an item's source must give the same text, or nothing is staged:
  - a target: its plant's `original` in `draw/plants.json` (the plant id is the item id);
  - a rewrite (faithful, families F1-F6): its decision record (`faithful/run/log/decisions.jsonl`, the line key.json's
    `basis.decision.line` gives), a proof of `(reference) ↔ (item text)`;
  - an unmutated item: the item text itself.
No reference, two rows of bases.json for one base, or two distinct candidate texts: refused (exit 2).

A reference file is rendered exactly as the bundle's own statement files are (`harness/referee_bundles.render_unit`
of the file id, the unit's claim kind and the reference text): the same header, parts 1-4 and trailing newline, with
the reference in place of the item text. So it carries only what the bundle's statement file of that unit carries
(file id, claim kind) and the reference text: no item id, atom, kind, label, truth, slot, stratum or other key field.

Inputs are pinned: key.json by its line in key/SHA256SUMS, the three draw / faithful records by build_key.py's INPUTS.
DIR must be new or empty and outside the repository. Standard library only (and this study's harness, as build_key.py
imports it). Nothing here runs b1.py.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SR = HERE.parent
ROOT = HERE.parents[3]
KEY_DIR = SR / "key"
SUMS_NAME = "REFS.SHA256SUMS"
REF = "ref"


class Stop(Exception):
    """Nothing is staged: an input differs from its pin, or a unit has no reference or more than one."""


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _build_key():
    """key/build_key.py as a module (its INPUTS pins and its harness import, referee_bundles); nothing is built."""
    name = "sr_build_key_for_refs"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, KEY_DIR / "build_key.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load(bk) -> dict:
    bad = []
    sums = dict(reversed(ln.split("  ", 1)) for ln in (KEY_DIR / "SHA256SUMS").read_text().splitlines() if ln)
    key_bytes = (KEY_DIR / "key.json").read_bytes()
    if sums.get("key.json") != sha(key_bytes):
        bad.append("key/key.json: not the sha256 key/SHA256SUMS gives")
    raw = {}
    for r in ("draw/plants.json", "faithful/run/bases.json", "faithful/run/log/decisions.jsonl"):
        path = f"{bk.SR_REL}/{r}"
        raw[r] = (ROOT / path).read_bytes()
        if sha(raw[r]) != bk.INPUTS[path]:
            bad.append(f"{path}: not the sha256 build_key.py pins")
    if bad:
        raise Stop("\n".join(bad))
    return {
        "key": json.loads(key_bytes),
        "bases": json.loads(raw["faithful/run/bases.json"]),
        "plants": json.loads(raw["draw/plants.json"])["plants"],
        "decisions": [json.loads(ln) for ln in raw["faithful/run/log/decisions.jsonl"].decode().splitlines()],
    }


def reference(item: dict, inp: dict) -> str:
    """The item's one reference text, or Stop."""
    rows = [b for b in inp["bases"] if b["id"] == item["base"]]
    if len(rows) != 1:
        raise Stop(f"{item['file_id']}: {len(rows)} rows of faithful/run/bases.json for its base")
    cands = {rows[0]["statement"]}
    if item["kind"] == "target":
        plants = [p for p in inp["plants"] if p["id"] == item["item_id"]]
        if len(plants) != 1 or plants[0]["base"] != item["base"]:
            raise Stop(f"{item['file_id']}: not one plant of draw/plants.json with its id and base")
        cands.add(plants[0]["original"])
    elif item["kind"] == "faithful" and item["family"] == "unmutated":
        cands.add(item["statement"])
    elif item["kind"] == "faithful":
        d = inp["decisions"][item["basis"]["decision"]["line"] - 1]
        if (d["name"], d["item"], d["base"]) != (item["basis"]["decision"]["name"], item["item_id"], item["base"]):
            raise Stop(f"{item['file_id']}: its decision line is not its record")
        m = re.fullmatch(r"\((.*)\) ↔ \(" + re.escape(item["statement"]) + r"\)", d["statement"], re.S)
        if not (d["reason"] == "proved" and d["result"] is True and m):
            raise Stop(f"{item['file_id']}: its decision record is not a proof of (source) ↔ (its text)")
        cands.add(m[1])
    else:
        raise Stop(f"{item['file_id']}: kind {item['kind']!r}")
    if len(cands) != 1:
        raise Stop(f"{item['file_id']}: {len(cands)} candidate references")
    text = cands.pop()
    if not text.strip():
        raise Stop(f"{item['file_id']}: an empty reference")
    return text


def plan(run: str) -> dict[str, bytes]:
    """{path under DIR: bytes} of every reference file of the run's bundles (REFS.SHA256SUMS aside)."""
    bk = _build_key()
    inp = load(bk)
    items = {(i["run"], i["file_id"]): i for i in inp["key"]["items"]}
    files: dict[str, bytes] = {}
    bundles = [b for b in inp["key"]["bundles"] if b["run"] == run]
    if not bundles:
        raise Stop(f"no bundle of run {run!r} in key.json")
    for b in bundles:
        for f in b["files"]:
            it = items.get((run, f["file_id"]))
            if it is None or it["bundle"] != b["id"] or it["item_id"] != f["item_id"]:
                raise Stop(f"{b['id']}/{f['file_id']}: key.json's items do not hold this unit")
            files[f"{b['id']}/{REF}/{f['file_id']}.lean"] = bk.RB.render_unit(f["file_id"], it["claim"],
                                                                                reference(it, inp))
    return dict(sorted(files.items()))


def sums_text(files: dict[str, bytes]) -> bytes:
    return "".join(f"{sha(d)}  {p}\n" for p, d in sorted(files.items())).encode()


def write(files: dict[str, bytes], out: Path) -> bytes:
    out = out.resolve()
    if out == ROOT or ROOT in out.parents:
        raise Stop(f"{out} is inside the repository; stage outside it")
    if out.exists() and any(out.iterdir()):
        raise Stop(f"{out} exists and is not empty")
    for p, d in files.items():
        q = out / p
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_bytes(d)
    sums = sums_text(files)
    (out / SUMS_NAME).write_bytes(sums)
    return sums


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pilot", action="store_true", help="the 2 pilot bundles instead of the 9 main ones")
    a = ap.parse_args(argv)
    try:
        files = plan("pilot" if a.pilot else "main")
        sums = write(files, a.out)
    except Stop as ex:
        print(f"STOP: {ex}", file=sys.stderr)
        return 2
    per = {}
    for p in files:
        per[p.split("/")[0]] = per.get(p.split("/")[0], 0) + 1
    for bid, n in per.items():
        print(f"{bid}: {n} reference files")
    print(f"{sha(sums)}  {SUMS_NAME}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
