"""Round 5 stage B inputs: the PRIMARY writer slots, read in place from the files SLOTS.json names.

primary(root) reads <root>/SLOTS.json (written by slots.py), takes the PRIMARY reading of every repository slot and
returns [(repo, slot, path)] in SLOTS.json repository order (REPOS.md order), then w1 before w2. path is the absolute
path of the slot's claims.json under <root> (out/, out_void/ or out_pending/, as SLOTS.json names it; nothing is
moved). It refuses (SlotInputError, naming the slot) when:
- any PRIMARY slot is 'pending' (stage A is not closed);
- a filled slot lacks source/path/sha256, names a source other than out, out_void, out_pending, or a path outside
  that source directory;
- the file is missing, or its sha256 differs from the one SLOTS.json records.
A void PRIMARY slot has no claims and is left out of the list (the report counts it from SLOTS.json).

CLI: slot_inputs.py [--root benchmark/claims_r5]   (prints one 'repo<TAB>slot<TAB>path' line per slot)
"""
import argparse
import hashlib
import json
import os
import sys

SOURCES = ("out", "out_void", "out_pending")
SLOTS = ("w1", "w2")


class SlotInputError(ValueError):
    pass


def _sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def primary(root=None):
    root = os.path.abspath(root or os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "SLOTS.json")) as f:
        table = json.load(f)
    out = []
    for row in table["repos"]:
        repo = row["repo"]
        for slot in SLOTS:
            name = f"{repo} {slot}"
            if slot not in row["slots"]:
                raise SlotInputError(f"{name}: slot missing from SLOTS.json")
            rd = row["slots"][slot]["readings"]["PRIMARY"]
            state = rd.get("state")
            if state == "pending":
                raise SlotInputError(f"{name}: PRIMARY slot is pending")
            if state == "void":
                continue
            if state != "filled":
                raise SlotInputError(f"{name}: unknown PRIMARY state {state!r}")
            src, rel, want = rd.get("source"), rd.get("path"), rd.get("sha256")
            if src not in SOURCES or not rel or not want:
                raise SlotInputError(f"{name}: SLOTS.json lacks a valid source/path/sha256 ({src!r}, {rel!r})")
            parts = rel.split("/")
            if parts[0] != src or ".." in parts or parts[-1] != "claims.json" or os.path.isabs(rel):
                raise SlotInputError(f"{name}: path {rel!r} is not a claims.json under {src}/")
            path = os.path.join(root, *parts)
            if not os.path.isfile(path):
                raise SlotInputError(f"{name}: claims file missing: {rel}")
            got = _sha256(path)
            if got != want:
                raise SlotInputError(f"{name}: sha256 mismatch for {rel}: SLOTS.json {want}, file {got}")
            out.append((repo, slot, path))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=None)
    a = ap.parse_args(argv)
    for repo, slot, path in primary(a.root):
        print(f"{repo}\t{slot}\t{path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
