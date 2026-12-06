"""The preregistration layout (benchmark/ARTIFACT_PREREG.md, 2026-12-06 PREREG LAYOUT line; benchmark/prereg/README.md):
the old file is frozen with that line last, later dated entries are files of benchmark/prereg/ named
<YYYYMMDDTHHMMSSZ>-<slug>.md, INDEX.md is what benchmark/prereg/index.py writes, and no entry file is edited, renamed
or deleted once committed (read from the git history; skipped in a shallow clone)."""
import hashlib
import subprocess
from pathlib import Path

import pytest

from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "benchmark" / "ARTIFACT_PREREG.md"
DIR = ROOT / "benchmark" / "prereg"
LAYOUT_LINE = (
    "- 2026-12-06 PREREG LAYOUT (changes no prediction, threshold, verdict rule or earlier entry): from this line on, "
    "dated entries are files in benchmark/prereg/, one entry per file, named <UTC timestamp YYYYMMDDTHHMMSSZ>-<slug>.md; "
    "their order is the order of the file names (ties broken by slug); benchmark/prereg/INDEX.md is generated from "
    "them by benchmark/prereg/index.py and checked by a test; this file is frozen.")
# sha256 of the old file before the layout line (main 73d1c90's file, the last state written to as a log), and of
# the whole frozen file
BEFORE_LAYOUT_SHA256 = "b68efd44f99a75aae7cbc3845cbb210f81ec94863e8883e0f744901770ce5f1a"
FROZEN_SHA256 = "30f7fdd12345a96118065b3681981ce8d301cea78156aa517ffd9451e6203058"


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)


def test_legacy_file_is_frozen_after_the_layout_line():
    data = LEGACY.read_bytes()
    last = (LAYOUT_LINE + "\n").encode()
    assert data.endswith(last) and data.count(b"PREREG LAYOUT") == 1, "nothing may follow the PREREG LAYOUT line"
    assert hashlib.sha256(data[:-len(last)]).hexdigest() == BEFORE_LAYOUT_SHA256
    assert hashlib.sha256(data).hexdigest() == FROZEN_SHA256, (
        "benchmark/ARTIFACT_PREREG.md is frozen: add an entry file under benchmark/prereg/ instead")


def test_entry_names_match_the_pattern():
    ix = prereg_index()
    files = ix.entry_files()          # raises on any file that is not an entry, README.md, INDEX.md or index.py
    for p in files:
        assert ix.NAME.match(p.name), p.name
        ix.entry_text(p)              # first line '- YYYY-MM-DD ', the date of the timestamp


def test_index_is_current():
    ix = prereg_index()
    assert (DIR / "INDEX.md").read_text(encoding="utf-8") == ix.render(), \
        "benchmark/prereg/INDEX.md is stale: run uv run python benchmark/prereg/index.py"


def test_entries_order_legacy_lines_then_files(tmp_path):
    ix = prereg_index()
    legacy = list(ix.entries(directory=tmp_path))
    assert legacy[0][1].startswith("- 2026-12-03 Reporting only")
    assert legacy[-1] == (f"ARTIFACT_PREREG.md:{len(LEGACY.read_text().splitlines())}", LAYOUT_LINE)
    assert sum(text.startswith("- STAGE A INPUTS (2026-12-06):") for _, text in legacy) == 1
    design = [t for _, t in legacy if t.startswith("- 2026-12-04 DESIGN round 2")]
    assert len(design) == 1 and design[0].count("\n") == 8       # its eight indented continuation lines
    (tmp_path / "20261207T100000Z-b.md").write_text("- 2026-12-07 PIN b: second by slug\n")
    (tmp_path / "20261207T100000Z-a.md").write_text("- 2026-12-07 PIN a: first by slug\n  more\n")
    (tmp_path / "20261206T235959Z-z.md").write_text("- 2026-12-06 RECORD z: earliest\n")
    got = list(ix.entries(directory=tmp_path))
    assert got[:len(legacy)] == legacy
    assert [n for n, _ in got[len(legacy):]] == ["20261206T235959Z-z.md", "20261207T100000Z-a.md",
                                                 "20261207T100000Z-b.md"]
    assert ix.lines(directory=tmp_path)[-3:] == ["- 2026-12-07 PIN a: first by slug", "  more",
                                                 "- 2026-12-07 PIN b: second by slug"]
    assert "| `20261207T100000Z-a.md` | - 2026-12-07 PIN a: first by slug |" in ix.render(tmp_path)


@pytest.mark.parametrize("name,body", [
    ("2026-12-07-x.md", "- 2026-12-07 X\n"),            # not the timestamp form
    ("20261207T100000Z-Bad_Slug.md", "- 2026-12-07 X\n"),
    ("20261207T100000Z-x.txt", "- 2026-12-07 X\n"),
    ("20261207T100000Z-x.md", "- 2026-12-08 X\n"),      # date is not the timestamp's
    ("20261207T100000Z-x.md", "PIN x\n"),               # not a dated line
])
def test_bad_entries_are_refused(tmp_path, name, body):
    ix = prereg_index()
    (tmp_path / name).write_text(body)
    with pytest.raises(ValueError):
        list(ix.entries(directory=tmp_path))


def _require_history():
    if _git("rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        pytest.skip("shallow clone: the history of benchmark/prereg/ entries cannot be checked here")


def test_entries_are_never_edited_renamed_or_deleted():
    """Each committed entry file has exactly one commit in `git log --follow` (the one that adds it) and matches
    HEAD in the working tree; every entry path ever added under benchmark/prereg/ still exists."""
    _require_history()
    ix = prereg_index()
    for p in ix.entry_files():
        rel = str(p.relative_to(ROOT))
        commits = _git("log", "--follow", "--format=%H", "--", rel).stdout.split()
        if not commits:
            continue              # not committed yet (the branch that adds it)
        assert len(commits) == 1, f"{rel} was changed after it landed ({len(commits)} commits); add a new entry"
        added = _git("log", "--follow", "--diff-filter=A", "--format=%H", "--", rel).stdout.split()
        assert added == commits, f"{rel}: its one commit does not add it (renamed from another entry?)"
        head = _git("show", f"HEAD:{rel}")
        assert head.returncode == 0 and head.stdout == p.read_text(encoding="utf-8"), f"{rel} edited in the tree"
    ever = _git("log", "--no-renames", "--diff-filter=A", "--name-only", "--format=", "--",
                "benchmark/prereg/").stdout.split()
    for rel in ever:
        if ix.NAME.match(Path(rel).name):
            assert (ROOT / rel).is_file(), f"{rel} was added and then removed or renamed; entries are permanent"
