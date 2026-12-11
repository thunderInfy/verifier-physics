"""The preregistration layout (benchmark/ARTIFACT_PREREG.md, 2026-12-06 PREREG LAYOUT line; benchmark/prereg/README.md):
the old file is frozen with that line last, later dated entries are files of benchmark/prereg/ named
<YYYYMMDDTHHMMSSZ>-<slug>.md, the generated table (benchmark/prereg/index.py) has one row per entry in file-name order
and is not tracked, and no entry file is edited, renamed or deleted once committed (read from the git history; skipped
in a shallow clone)."""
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


def test_directory_holds_only_entries_readme_and_index_py():
    """Every tracked file of benchmark/prereg/ is an entry, README.md or index.py; INDEX.md may exist in a working
    tree (generated locally) but is never tracked."""
    ix = prereg_index()
    tracked = _git("ls-files", "--", "benchmark/prereg/").stdout.split()
    assert tracked, "git ls-files found nothing under benchmark/prereg/"
    for rel in tracked:
        name = Path(rel).name
        assert Path(rel).parent == Path("benchmark/prereg"), rel
        assert name in ("README.md", "index.py") or ix.NAME.match(name), f"{rel}: not an entry, README.md or index.py"
    on_disk = {p.name for p in DIR.iterdir() if p.name != "__pycache__"}
    assert on_disk - {Path(r).name for r in tracked} <= {"INDEX.md"} | {p.name for p in ix.entry_files()}


def test_index_md_is_not_tracked():
    assert _git("ls-files", "--", "benchmark/prereg/INDEX.md").stdout == ""
    assert _git("check-ignore", "-q", "benchmark/prereg/INDEX.md").returncode == 0, "INDEX.md must be in .gitignore"
    assert not (ROOT / ".gitattributes").exists() or "INDEX.md" not in (ROOT / ".gitattributes").read_text()


def test_generated_table_one_row_per_entry_in_file_name_order():
    ix = prereg_index()
    names = [p.name for p in ix.entry_files()]
    assert names == sorted(names, key=lambda n: (ix.NAME.match(n)[1], ix.NAME.match(n)[2]))
    out = ix.render().splitlines()
    rows = out[out.index("|---|---|") + 1:]
    got = [r.split("`")[1] for r in rows]
    assert got == names and len(set(got)) == len(got)
    for row, p in zip(rows, ix.entry_files()):
        assert row.startswith(f"| `{p.name}` | ") and row.endswith(" |")


def test_stdout_prints_the_table():
    import sys
    r = subprocess.run([sys.executable, str(DIR / "index.py"), "--stdout"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert r.stdout == prereg_index().render()
    assert subprocess.run([sys.executable, str(DIR / "index.py"), "--check"], capture_output=True).returncode != 0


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


def _git_in(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def _history_problems(root, entry_files, name_re, directory="benchmark/prereg/"):
    """What is wrong with the history of the entry files under `directory` of the git repo at `root`.

    The history of each entry is that of its exact path with rename and copy detection off (`--no-renames`, no
    `--follow`): an entry written as a copy of a similar draft is a plain add, not the draft's history. A rename or a
    deletion of an entry shows as that entry's path being added once and no longer existing (the last check)."""
    out = []
    for p in entry_files:
        rel = str(Path(p).relative_to(root))
        commits = _git_in(root, "log", "--no-renames", "--format=%H", "--", rel).stdout.split()
        if not commits:
            continue              # not committed yet (the branch that adds it)
        if len(commits) != 1:
            out.append(f"{rel} was changed after it landed ({len(commits)} commits); add a new entry")
            continue
        added = _git_in(root, "log", "--no-renames", "--diff-filter=A", "--format=%H", "--", rel).stdout.split()
        if added != commits:
            out.append(f"{rel}: its one commit does not add it")
        head = _git_in(root, "show", f"HEAD:{rel}")
        if head.returncode != 0 or head.stdout != Path(p).read_text(encoding="utf-8"):
            out.append(f"{rel} edited in the tree")
    ever = _git_in(root, "log", "--no-renames", "--diff-filter=A", "--name-only", "--format=", "--",
                   directory).stdout.split()
    for rel in ever:
        if name_re.match(Path(rel).name) and not (Path(root) / rel).is_file():
            out.append(f"{rel} was added and then removed or renamed; entries are permanent")
    return out


def test_entries_are_never_edited_renamed_or_deleted():
    """Each committed entry file has exactly one commit touching its exact path (the one that adds it) and matches
    HEAD in the working tree; every entry path ever added under benchmark/prereg/ still exists."""
    _require_history()
    ix = prereg_index()
    assert _history_problems(ROOT, ix.entry_files(), ix.NAME) == []


def _tmp_repo(tmp_path):
    root = tmp_path / "repo"
    (root / "benchmark" / "prereg").mkdir(parents=True)
    (root / "drafts").mkdir()
    for args in (("init", "-q"), ("config", "user.name", "t"), ("config", "user.email", "t@example.invalid"),
                 ("config", "commit.gpgsign", "false"), ("config", "core.hooksPath", "/dev/null")):
        assert _git_in(root, *args).returncode == 0

    def commit(msg):
        assert _git_in(root, "add", "-A").returncode == 0
        r = _git_in(root, "commit", "-q", "-m", msg)
        assert r.returncode == 0, r.stderr
    return root, commit


def test_history_check_on_a_tmp_repo(tmp_path):
    """An entry copied from a similar draft passes; a later edit of an entry fails; a rename of an entry fails."""
    ix = prereg_index()
    root, commit = _tmp_repo(tmp_path)
    body = "- 2026-12-08 PIN x: " + " ".join(f"line {i} of a long pinned body" for i in range(60)) + "\n"
    draft = root / "drafts" / "DRAFT.md"
    draft.write_text("DRAFT\n" + body)
    commit("draft")
    draft.write_text("DRAFT v2\n" + body)
    commit("draft edited")
    entry = root / "benchmark" / "prereg" / "20261208T000000Z-x.md"
    entry.write_text(body)
    commit("entry copied from the draft")
    copies = _git_in(root, "log", "--follow", "--format=%H", "--", str(entry.relative_to(root))).stdout.split()
    assert len(copies) > 1        # what --follow would have called the entry's history
    entries = lambda: sorted((root / "benchmark" / "prereg").glob("*.md"))
    assert _history_problems(root, entries(), ix.NAME) == []

    entry.write_text(body + "  amended\n")
    commit("entry edited")
    assert any("changed after it landed" in m for m in _history_problems(root, entries(), ix.NAME))
    assert _git_in(root, "reset", "-q", "--hard", "HEAD~1").returncode == 0
    assert _history_problems(root, entries(), ix.NAME) == []

    assert _git_in(root, "mv", str(entry), str(entry.with_name("20261208T000000Z-y.md"))).returncode == 0
    commit("entry renamed")
    assert any("removed or renamed" in m for m in _history_problems(root, entries(), ix.NAME))
