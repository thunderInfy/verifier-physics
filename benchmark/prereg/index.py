"""The dated entries of the preregistration, in order, and a table of them (INDEX.md, generated on demand).

benchmark/ARTIFACT_PREREG.md is frozen after its PREREG LAYOUT line (2026-12-06). Every later dated entry is one file
in this directory, named <UTC timestamp YYYYMMDDTHHMMSSZ>-<slug>.md, written once and never edited (README.md).

`entries()` yields (name, text) for every dated entry: first the dated lines of the frozen file (a top-level bullet
'- YYYY-MM-DD ...' or '- STAGE A INPUTS (YYYY-MM-DD): ...', with any indented continuation lines, named
'ARTIFACT_PREREG.md:<line number>'), then the files of this directory by (timestamp, slug). Readers that look for a
dated line read it through here, so an entry is found whichever of the two places holds it.

    uv run python benchmark/prereg/index.py --stdout   # print the table
    uv run python benchmark/prereg/index.py            # write it to benchmark/prereg/INDEX.md (local, untracked)

The entry files are the record and their names are the order: the directory listing sorted by name is the index.
INDEX.md is therefore not tracked (.gitignore). It used to be committed and merged with git's union driver, but a
derived file that many branches regenerate kept producing repeated union-merge duplicates (both sides' rows kept, or
a row re-sorted by one branch and appended by another), which failed the staleness test after a rebase; the merge
gate rebases and runs tests but cannot rerun a generator, so each such merge needed a manual reland. Generating the
table on demand removes the derived file from the merge entirely.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGACY = HERE.parent / "ARTIFACT_PREREG.md"
INDEX = HERE / "INDEX.md"
NAME = re.compile(r"^(\d{8}T\d{6}Z)-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
NOT_ENTRIES = {"README.md", "INDEX.md"}
LEGACY_DATED = re.compile(r"^- (?:\d{4}-\d{2}-\d{2} |STAGE A INPUTS \(\d{4}-\d{2}-\d{2}\):)")
# the first line of an entry file: the dated-line form of the frozen file, its date the UTC date of the file name
FIRST_LINE = re.compile(r"^- (\d{4})-(\d{2})-(\d{2}) \S")


def legacy_entries(text: str | None = None) -> list[tuple[str, str]]:
    """The dated lines of the frozen file (or of `text`), each with its indented continuation lines."""
    lines = (LEGACY.read_text(encoding="utf-8") if text is None else text).split("\n")
    out, cur = [], None
    for i, line in enumerate(lines, 1):
        if LEGACY_DATED.match(line):
            cur = [f"{LEGACY.name}:{i}", [line]]
            out.append(cur)
        elif cur is not None and line.startswith("  ") and line.strip():
            cur[1].append(line)
        else:
            cur = None
    return [(name, "\n".join(body)) for name, body in out]


def entry_files(directory: Path | None = None) -> list[Path]:
    """The entry files of the directory in entry order: by timestamp, ties broken by slug. Every other file but
    README.md, INDEX.md and index.py (and caches) is an error."""
    d = HERE if directory is None else Path(directory)
    if not d.is_dir():
        return []
    found = []
    for p in d.iterdir():
        if p.name in NOT_ENTRIES or p.name == "index.py" or p.name == "__pycache__":
            continue
        m = NAME.match(p.name)
        if not m or not p.is_file():
            raise ValueError(f"{p.name}: not an entry name <YYYYMMDDTHHMMSSZ>-<slug>.md (slug: a-z, 0-9, '-')")
        found.append(((m[1], m[2]), p))
    return [p for _, p in sorted(found)]


def entry_text(path: Path) -> str:
    """An entry file's text without its final newline; its first line must be '- YYYY-MM-DD <text>' with the date
    of the file name's timestamp."""
    text = path.read_text(encoding="utf-8").rstrip("\n")
    m, ts = FIRST_LINE.match(text), NAME.match(path.name)[1]
    if not m or "".join(m.groups()) != ts[:8]:
        raise ValueError(f"{path.name}: the first line must start '- {ts[:4]}-{ts[4:6]}-{ts[6:8]} '")
    return text


def entries(legacy_text: str | None = None, directory: Path | None = None):
    """(name, text) of every dated entry in order: the frozen file's dated lines, then this directory's files.
    `legacy_text` and `directory` replace the real ones (tests use synthetic ones)."""
    yield from legacy_entries(legacy_text)
    for p in entry_files(directory):
        yield p.name, entry_text(p)


def lines(legacy_text: str | None = None, directory: Path | None = None) -> list[str]:
    """Every line of every entry, in entry order (an entry of several lines gives several)."""
    return [ln for _, t in entries(legacy_text, directory) for ln in t.split("\n")]


def text(legacy_text: str | None = None, directory: Path | None = None) -> str:
    """The entries as one text, each line ending in a newline: for readers that match lines with re.M."""
    return "".join(ln + "\n" for ln in lines(legacy_text, directory))


def render(directory: Path | None = None) -> str:
    rows = [f"| `{p.name}` | {entry_text(p).split(chr(10), 1)[0].replace('|', chr(92) + '|')} |"
            for p in entry_files(directory)]
    return "\n".join([
        "# Preregistration entries (generated by benchmark/prereg/index.py; do not edit)",
        "",
        "Entries up to the 2026-12-06 PREREG LAYOUT line are the dated lines of benchmark/ARTIFACT_PREREG.md "
        "(frozen). Later entries, in order:",
        "",
        "| file | first line |",
        "|---|---|",
        *rows,
    ]) + "\n"


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--stdout"]:
        sys.stdout.write(render())
    elif not args:
        INDEX.write_text(render(), encoding="utf-8")
    else:
        sys.exit("usage: index.py [--stdout]   (no option: write benchmark/prereg/INDEX.md, which is not tracked)")
