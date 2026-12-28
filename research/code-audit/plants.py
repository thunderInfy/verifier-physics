"""Planted faults: change a copy of a C file by text replacement, audit it, and say which property catches the fault.

    uv run --with pycparser python research/code-audit/plants.py LIST.json [--out TABLE.json]

LIST.json holds [{"name", "kind", "file", "mapping", "replace": [[old, new, count], ...], "after"?}]. `count` is how
often `old` has to occur, so a plant that no longer fits its file is an error. With "after", only the text after
that marker is changed. File names are relative to the list. The original file is never written.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def plant(text: str, item: dict) -> str:
    for old, new, count in item["replace"]:
        head, tail = "", text
        if "after" in item:
            at = text.index(item["after"])
            head, tail = text[:at], text[at:]
        if tail.count(old) != count:
            raise ValueError(f"{item['name']}: {old!r} occurs {tail.count(old)} times, expected {count}")
        text = head + tail.replace(old, new)
    return text


def run(job) -> dict:
    import audit
    base, item = job
    with open(os.path.join(base, item["file"])) as f:
        text = plant(f.read(), item)
    with open(os.path.join(base, item["mapping"])) as f:
        mapping = json.load(f)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "planted.c")
        with open(path, "w") as f:
            f.write(text)
        r = audit.audit(path, mapping, samples=200)
    verdict = {k: v["verdict"] for k, v in r["properties"].items() if k != "a"}
    by = [k for k, v in verdict.items() if v == "REFUTED"]
    open_ = [k for k, v in verdict.items() if v == "UNKNOWN"]
    return {"name": item["name"], "kind": item["kind"], "verdicts": verdict, "caught by": by, "not decided": open_,
            "result": "caught" if by else "not verified" if open_ else
            "no alarm" if item["kind"].startswith("harmless") else "missed",
            "extraction agrees": r["extraction test"]["agrees"], "properties": r["properties"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("list")
    ap.add_argument("--out")
    a = ap.parse_args()
    with open(a.list) as f:
        items = json.load(f)
    base = os.path.dirname(os.path.abspath(a.list))
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(run, [(base, i) for i in items]))
    for r in rows:
        print(f"{r['name']:<44} {r['kind']:<20} " + " ".join(f"{k}:{v[:3]}" for k, v in r["verdicts"].items())
              + f"  {r['result']}" + ("" if r["extraction agrees"] else "  EXTRACTION DIFFERS"))
    if a.out:
        with open(a.out, "w") as f:
            json.dump(rows, f, indent=1)
            f.write("\n")


if __name__ == "__main__":
    main()
