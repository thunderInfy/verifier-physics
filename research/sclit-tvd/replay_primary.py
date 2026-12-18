"""Reconstruct and check the frozen TVD run without invoking solvers."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import study
from cohort import HERE, digest, prepare, pretty, require

MANIFEST = "27206e47aac3f0cfbfdd529719d1993a9f15da6fb5c41641cc202e1347e36312"


def replay(primary):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ("manifest.json", "manifest.sha256", "attempts.jsonl"):
            source = primary / name
            require(source.is_file(), f"missing {name}")
            study.write(folder / name, source.read_bytes())

        data = (folder / "manifest.json").read_bytes()
        require(digest(data) == MANIFEST, "primary manifest mismatch")
        require((folder / "manifest.sha256").read_bytes() == (MANIFEST + "\n").encode(),
                "manifest digest mismatch")
        manifest = json.loads(data)
        raw = (folder / "attempts.jsonl").read_bytes()
        require(digest(raw) == manifest["attempts_sha256"], "attempt digest mismatch")
        rows = [json.loads(line) for line in raw.splitlines()]

        inputs, queries = prepare({})
        study.write(folder / "input.json", inputs)
        study.write(folder / "queries.json", queries)
        study.write(folder / "report.json", pretty(study.analyze({}, inputs, queries, rows)))
        return study.replay(folder), manifest, rows


def seconds(wall_ns, cpu_ns):
    return f"{wall_ns / 1e9:.3f} | {cpu_ns / 1e9:.3f}"


def display(summary, manifest, rows):
    both, direct = summary["both"], summary["exact_only"]
    holds = both["holds"] + direct["holds"]
    fails = both["fails"] + direct["fails"]
    print(f"{summary['cohort']} cases, {len(rows)} attempts, {holds} hold, {fails} fail")
    print("Disagreements", summary["disagreement_ids"], "Invalid", summary["invalid_ids"])
    print()
    print("| Evidence | Checked | Holds | Fails | Wall s | CPU s | Max child RSS KiB |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for key in ("z3", "cvc5", "both", "exact_only"):
        s = summary[key]
        costs = "– | – | –"
        if "wall_ns" in s:
            peak = max(r["rss_kib"] for r in rows if r["solver"] == key)
            costs = f"{seconds(s['wall_ns'], s['cpu_ns'])} | {peak}"
        print(f"| {key} | {s['checked']}/{s['denominator']} | "
              f"{s['holds']} | {s['fails']} | {costs} |")
    print("\n| Phase | Wall s | CPU s |")
    print("|---|---:|---:|")
    for name, times in manifest["phases"].items():
        print(f"| {name} | {seconds(**times)} |")
    print(f"| Entire run | {seconds(manifest['total_wall_ns'], manifest['total_cpu_ns'])} |")


if __name__ == "__main__":
    try:
        display(*replay(HERE / "primary"))
    except (OSError, ValueError) as exc:
        sys.exit(str(exc) if type(exc) is ValueError else f"replay failed ({type(exc).__name__})")
