"""The preregistration layout (benchmark/ARTIFACT_PREREG.md, 2026-12-06 PREREG LAYOUT line; benchmark/prereg/README.md):
the old file is frozen with that line last, later dated entries are files of benchmark/prereg/ named
<YYYYMMDDTHHMMSSZ>-<slug>.md, INDEX.md is what benchmark/prereg/index.py writes, and no entry file is edited, renamed
or deleted once committed (read from the git history; skipped in a shallow clone)."""
import hashlib
import os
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
    """INDEX.md is merged with git's union driver (.gitattributes), so its rows are checked as a multiset: the
    header exact, row order free, no row missing, extra, duplicated or different from the generated one."""
    ix = prereg_index()
    assert ix.stale((DIR / "INDEX.md").read_text(encoding="utf-8")) == [], \
        "benchmark/prereg/INDEX.md is stale: run uv run python benchmark/prereg/index.py"


def test_index_is_union_merged():
    attrs = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert "benchmark/prereg/INDEX.md merge=union" in attrs
    r = _git("check-attr", "merge", "--", "benchmark/prereg/INDEX.md")
    assert r.stdout.strip().endswith("merge: union"), r.stdout + r.stderr


def test_stale_rows_as_a_multiset():
    ix = prereg_index()
    want = ix.render().splitlines(keepends=True)
    cut = want.index("|---|---|\n") + 1
    head, rows = want[:cut], want[cut:]
    assert len(rows) >= 2
    assert ix.stale("".join(head + rows[::-1])) == []                         # order is free
    assert ix.stale("".join(head + rows[1:])) != []                           # a missing row
    assert ix.stale("".join(head + rows + rows[:1])) != []                    # a duplicate row
    assert ix.stale("".join(head + rows + ["| `x.md` | - x |\n"])) != []      # an extra row
    changed = rows[0].replace(" | - ", " | - CHANGED ", 1)
    assert changed != rows[0] and ix.stale("".join(head + [changed] + rows[1:])) != []
    assert ix.stale("".join(head[1:] + rows)) != []                           # a header line missing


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


# --- INDEX.md under the union merge driver, in a temporary git repo with the repository's own .gitattributes ----

def _union_repo(tmp_path, attributes=True):
    """A tmp repo on branch main with one entry, its INDEX.md and (if `attributes`) this repository's .gitattributes,
    all committed. Returns (root, commit, regen, check) where regen rewrites INDEX.md and check gives ix.stale()."""
    ix = prereg_index()
    root, commit = _tmp_repo(tmp_path)
    assert _git_in(root, "checkout", "-q", "-b", "main").returncode == 0
    d = root / "benchmark" / "prereg"
    index = d / "INDEX.md"
    if attributes:
        (root / ".gitattributes").write_bytes((ROOT / ".gitattributes").read_bytes())

    def regen():
        index.write_text(ix.render(d), encoding="utf-8")

    def check():
        return ix.stale(index.read_text(encoding="utf-8"), ix.render(d))
    (d / "20261210T000000Z-base.md").write_text("- 2026-12-10 PIN base: the first entry\n")
    regen()
    commit("base")
    return root, commit, regen, check, d


def _branch_adding(root, commit, regen, d, branch, name, first_line, from_="main"):
    assert _git_in(root, "checkout", "-q", "-b", branch, from_).returncode == 0
    (d / name).write_text(first_line + "\n")
    regen()
    commit(f"{branch}: add {name}")


def _rebase(root, onto, branch):
    return subprocess.run(["git", "-C", str(root), "-c", "core.editor=true", "rebase", onto, branch],
                          capture_output=True, text=True, env={**os.environ, "GIT_EDITOR": "true"})


def test_union_two_branches_adding_entries_rebase_cleanly(tmp_path):
    """(1) Two branches each add an entry and regenerate INDEX.md; rebasing one onto the other has no conflict and
    the check passes, although the union leaves the rows out of sorted order. Without the attribute the same
    rebase conflicts (the failure this guards against)."""
    for attributes in (True, False):
        root, commit, regen, check, d = _union_repo(tmp_path / str(attributes), attributes)
        if attributes:
            r = _git_in(root, "check-attr", "merge", "--", "benchmark/prereg/INDEX.md")
            assert r.stdout.strip().endswith("merge: union"), r.stdout
        # b2's entry is older than b1's, so after b2 is rebased onto b1 the union puts its row after b1's
        _branch_adding(root, commit, regen, d, "b1", "20261211T120000Z-one.md", "- 2026-12-11 PIN one: from b1")
        _branch_adding(root, commit, regen, d, "b2", "20261211T110000Z-two.md", "- 2026-12-11 PIN two: from b2")
        r = _rebase(root, "b1", "b2")
        if not attributes:
            assert r.returncode != 0 and "CONFLICT" in r.stdout + r.stderr, r.stdout + r.stderr
            continue
        assert r.returncode == 0, r.stdout + r.stderr
        text = (d / "INDEX.md").read_text(encoding="utf-8")
        assert "<<<<<<<" not in text and text.count("PIN one") == 1 and text.count("PIN two") == 1
        assert text != prereg_index().render(d)        # rows out of order ...
        assert check() == []                            # ... and still current as a multiset
        regen()
        assert check() == []


def test_union_entry_added_without_regenerating_fails(tmp_path):
    """(2) An entry added without regenerating INDEX.md fails the check."""
    root, commit, regen, check, d = _union_repo(tmp_path)
    (d / "20261211T120000Z-new.md").write_text("- 2026-12-11 PIN new: not indexed\n")
    commit("entry without its row")
    problems = check()
    assert problems and all(p.startswith("missing") for p in problems), problems
    regen()
    assert check() == []


def test_union_same_row_changed_on_both_branches_fails_until_regenerated(tmp_path):
    """(3) Two branches change the same entry's first line differently, each regenerating INDEX.md. The rebase
    conflicts on the entry file itself (no union there) but union-merges INDEX.md into both rows, old b1 and new b2.
    With the entry resolved to b2's text the check fails (b1's row is stale); regenerating fixes it."""
    root, commit, regen, check, d = _union_repo(tmp_path)
    base = d / "20261210T000000Z-base.md"
    for branch, title in (("b1", "TITLE ONE"), ("b2", "TITLE TWO")):
        assert _git_in(root, "checkout", "-q", "-b", branch, "main").returncode == 0
        base.write_text(f"- 2026-12-10 PIN base: {title}\n")
        regen()
        commit(f"{branch}: retitle")
    r = _rebase(root, "b1", "b2")
    assert r.returncode != 0, "the entry file itself must conflict"
    unmerged = _git_in(root, "diff", "--name-only", "--diff-filter=U").stdout.split()
    assert unmerged == ["benchmark/prereg/20261210T000000Z-base.md"], unmerged   # INDEX.md merged by union
    text = (d / "INDEX.md").read_text(encoding="utf-8")
    assert "<<<<<<<" not in text and "TITLE ONE" in text and "TITLE TWO" in text
    # resolve the entry to b2's side (during a rebase, --theirs is the commit being replayed) and finish
    assert _git_in(root, "checkout", "--theirs", "--", str(base)).returncode == 0
    assert _git_in(root, "add", "-A").returncode == 0
    r = subprocess.run(["git", "-C", str(root), "-c", "core.editor=true", "rebase", "--continue"],
                       capture_output=True, text=True, env={**os.environ, "GIT_EDITOR": "true"})
    assert r.returncode == 0, r.stdout + r.stderr
    assert "TITLE TWO" in base.read_text()
    problems = check()
    assert any("TITLE ONE" in p and p.startswith("extra or stale") for p in problems), problems
    # the case where neither surviving row is the generated one: both stale, the generated row missing
    (d / "INDEX.md").write_text((d / "INDEX.md").read_text().replace("TITLE TWO", "TITLE THREE"), encoding="utf-8")
    problems = check()
    assert any(p.startswith("missing") for p in problems) and sum(p.startswith("extra") for p in problems) == 2
    regen()
    assert check() == []
