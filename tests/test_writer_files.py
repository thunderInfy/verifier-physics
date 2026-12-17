"""The files handed to a spec writer name no item, no source and no spec file of an outside set.

A writer who sees no code gets the two format documents, four more pages under docs/ and the example specs
under schemes/ (`WRITER_FILES`), and writes specs from sentences of the literature. None of those files may tell
the writer which sentences are benchmark items: no id of an item or of a source, no name of a spec file of a
set, no path into the benchmark directory. The names are read by script from the four outside sets and are
never printed: a failure shows the file and the line of a hit, not the name.

The two format documents also link to nothing outside the list, unless the text marks the link as
"not part of the writer's files".
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from conftest import scheme_rows

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmark"
FORMAT_DOCS = ("docs/spec-format.md", "docs/reconstruction-spec-format.md")
# what the writer is given: files, and one directory (every file under it)
WRITER_FILES = (*FORMAT_DOCS, "docs/claim-kinds.md", "docs/systems.md", "schemes/")
# on the writer's list as planned, taken off it by this test: (path, why, without quoting a name)
EXCLUDED = (
    ("docs/class-theorems.md", "one of the names stands on its line 30, a path into the benchmark directory on 43"),
    ("docs/limiters.md", "one of the names stands on its line 67"),
)
OUTSIDE = "not part of the writer's files"


# ---------------------------------------------------------------- the names (never printed)

def _source_ids(doc: Path) -> set:
    """The first column of the tables whose first header is `source_id` or `id`."""
    out, inside = set(), False
    for line in doc.read_text().splitlines() if doc.is_file() else []:
        if not line.startswith("|"):
            inside = False
        elif re.match(r"^\| (source_id|id) \|", line):
            inside = True
        elif inside and (m := re.match(r"^\| `([^`]+)` \|", line)):
            out.add(m[1])
    return out


def names_of_the_outside_sets() -> set:
    """Every source id, item id and spec file name of the four outside sets. Sets 1 to 3: the first column of the
    tables of SOURCES.md and FROZEN.md, the ids of the item files, the files under `specs`. Set 4: the table of
    its freeze record only; its items are not opened."""
    names = set()
    for d in ("outside", "outside_v2", "outside_v3", "outside_v4"):
        for doc in ("FROZEN.md",) if d == "outside_v4" else ("FROZEN.md", "SOURCES.md"):
            names |= _source_ids(BENCH / d / doc)
        if d != "outside_v4":
            for line in (BENCH / d / "items.jsonl").read_text().splitlines():
                item = json.loads(line)
                names |= {item["id"], item["source_id"]}
            for p in (BENCH / d).glob("*specs*/**/*"):
                if p.is_file():
                    names |= {p.name, p.stem}
    return names


def ids_of_the_outside_sets() -> set:
    """The part of `names_of_the_outside_sets` that is an id of a source or of an item (read the same way)."""
    ids = set()
    for d in ("outside", "outside_v2", "outside_v3", "outside_v4"):
        for doc in ("FROZEN.md",) if d == "outside_v4" else ("FROZEN.md", "SOURCES.md"):
            ids |= _source_ids(BENCH / d / doc)
        if d != "outside_v4":
            for line in (BENCH / d / "items.jsonl").read_text().splitlines():
                item = json.loads(line)
                ids |= {item["id"], item["source_id"]}
    return ids


def scheme_file_names() -> set:
    """The name and the stem of every file under schemes/: the names of textbook schemes."""
    return ({n for p in (ROOT / "schemes").rglob("*") if p.is_file() for n in (p.name, p.stem)}
            | {n for u, _ in scheme_rows() for n in (Path(u).name, Path(u).stem)})


def matched_names() -> tuple[set, int]:
    """(the names looked for, how many were dropped). An id of an item or a source is always looked for. The name
    of a spec file of a set is looked for unless it is also the name or the stem of a file under schemes/: the
    name of a textbook scheme tells a writer nothing about the sets."""
    names = names_of_the_outside_sets()
    dropped = (names - ids_of_the_outside_sets()) & scheme_file_names()
    return names - dropped, len(dropped)


# ---------------------------------------------------------------- the files

def files_of(entries) -> list[Path]:
    out = []
    for entry in entries:
        path = ROOT / entry
        out += sorted(p for p in path.rglob("*") if p.is_file()) if entry.endswith("/") else [path]
    return out


def hits(paths, names, root: Path = ROOT) -> list[tuple[str, int]]:
    """(file, line number) of every line that holds one of the names as a whole word, or the benchmark path."""
    words = [re.compile(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"(?![A-Za-z0-9_])") for n in sorted(names)]
    out = []
    for path in paths:
        for number, line in enumerate(path.read_text().splitlines(), 1):
            if "benchmark/" in line or any(w.search(line) for w in words):
                out.append((str(path.relative_to(root)), number))
    return out


def relative_links(text: str) -> list[tuple[str, bool]]:
    """(target without its anchor, is the link marked as outside the writer's files) for every markdown link of
    the text that is not a web address and not an anchor of the page itself. The mark is the phrase `OUTSIDE`
    in parentheses right after the link."""
    flat = re.sub(r"\s+", " ", text)
    out = []
    for m in re.finditer(r"\[[^\]]*\]\(([^)\s]+)\)", flat):
        target = m[1].split("#")[0]
        if target and not re.match(r"[a-z]+:", target):
            out.append((target, flat[m.end():].startswith(f" ({OUTSIDE})")))
    return out


# ---------------------------------------------------------------- the tests

def test_the_names_are_read_and_the_list_is_what_the_writer_gets():
    names, dropped = matched_names()
    assert len(names_of_the_outside_sets()) > 400 and len(names) > 400
    assert len(_source_ids(BENCH / "outside_v4" / "FROZEN.md")) == 10            # the ten sources of set 4
    assert 0 <= dropped < 40
    paths = files_of(WRITER_FILES)
    assert all(p.is_file() for p in paths) and len(paths) >= 45   # four pages and the example specs (47 since the Burgers rows are generated)
    assert all((ROOT / path).is_file() for path, _ in EXCLUDED)
    assert not {path for path, _ in EXCLUDED} & set(WRITER_FILES)
    assert "docs/schemes.md" not in WRITER_FILES                                 # it names an item with its verdict


def test_no_file_given_to_the_writer_names_an_item_a_source_or_a_spec_file_of_an_outside_set():
    names, _ = matched_names()
    found = hits(files_of(WRITER_FILES), names)
    assert not found, found                                                      # file and line; never the name


def test_the_helper_finds_a_name_and_the_benchmark_path(tmp_path):
    """The search itself, on text made here: a whole word is found, a part of a longer word is not."""
    page = tmp_path / "page.md"
    page.write_text("nothing here\nthe item abc_2001:07 is named\nabc_2001:070 and xabc_2001:07 are other words\n"
                    "see benchmark/file\n")
    assert hits([page], {"abc_2001:07"}, tmp_path) == [("page.md", 2), ("page.md", 4)]


def test_an_excluded_file_is_excluded_for_a_reason_that_still_holds(tmp_path):
    """A file comes back onto the list when it no longer has a hit; the reason quotes no name."""
    names, _ = matched_names()
    reasons = tmp_path / "reasons.txt"
    reasons.write_text("\n".join(why for _, why in EXCLUDED))
    assert hits([reasons], names, tmp_path) == []
    for path, _ in EXCLUDED:
        assert hits([ROOT / path], names), path


def test_a_format_document_links_only_to_files_on_the_list():
    listed = {(ROOT / f).resolve() for f in WRITER_FILES if not f.endswith("/")}
    seen = 0
    for doc in FORMAT_DOCS:
        bad = []
        for target, marked in relative_links((ROOT / doc).read_text()):
            seen += 1
            path = (ROOT / doc).parent.joinpath(target).resolve()
            assert path.is_file(), (doc, target)
            on_list = path in listed or path.is_relative_to(ROOT / "schemes")
            if on_list == marked:                        # an unlisted link without the mark, or a mark on a listed one
                bad.append(target)
        assert bad == [], doc
    assert seen >= 6
