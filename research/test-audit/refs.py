"""Where each test file is named outside tests/: counts of mentions of `tests/<file>.py` (or its bare stem) in
papers/, docs/, benchmark/, research/, README.md and tests/SKIPS.md. Writes research/test-audit/refs.csv.

A mention is a hint, not proof, that a test guards something: a paper's reproducibility marker names its target
test, and FAULTS.md names the test that pins a fix. Run: uv run python research/test-audit/refs.py
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "refs.csv"
AREAS = {
    "papers": ["papers"],
    "faults": ["docs/FAULTS.md"],
    "trust": ["docs/TRUST.md"],
    "docs_other": ["docs"],
    "benchmark": ["benchmark"],
    "research": ["research"],
    "readme": ["README.md"],
    "skips": ["tests/SKIPS.md"],
}
SUFFIXES = {".md", ".tex", ".py", ".json", ".jsonl", ".txt", ".sh", ".toml", ".yml", ".csv"}


def _files(spec: str) -> list[Path]:
    p = ROOT / spec
    if p.is_file():
        return [p]
    return [f for f in p.rglob("*") if f.is_file() and f.suffix in SUFFIXES and "test-audit" not in f.parts]


def main() -> None:
    texts: dict[str, list[tuple[Path, str]]] = {}
    for area, specs in AREAS.items():
        files = [f for s in specs for f in _files(s)]
        if area == "docs_other":
            files = [f for f in files if f.name not in ("FAULTS.md", "TRUST.md")]
        texts[area] = []
        for f in files:
            try:
                texts[area].append((f, f.read_text(errors="replace")))
            except OSError:
                pass
    stems = sorted(p.stem for p in (ROOT / "tests").glob("test_*.py"))
    known = set(stems)
    word = re.compile(r"(?<![\w])(test_\w+?)(?:\.py(?:::(\w+))?)?(?![\w])")
    counts = {s: {a: 0 for a in texts} for s in stems}
    where = {s: set() for s in stems}
    targets = {s: set() for s in stems}
    for area, items in texts.items():
        for f, t in items:
            for m in word.finditer(t):
                stem = m.group(1)
                if stem not in known:
                    continue
                counts[stem][area] += 1
                where[stem].add(str(f.relative_to(ROOT)))
                if area == "papers" and m.group(2):
                    targets[stem].add(m.group(2))
    rows = []
    for stem in stems:
        row = {"file": f"{stem}.py", **counts[stem], "paper_targets": len(targets[stem]),
               "example_paths": ";".join(sorted(where[stem])[:4])}
        rows.append(row)
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} files")


if __name__ == "__main__":
    main()
