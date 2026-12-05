"""papers/artifact-harvest: the committed numbers.tex and generated tables equal a fresh run of
tools/harvest_numbers.py, every macro the paper uses is defined, and the guard table's cited lines hold."""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "artifact-harvest"


def _load():
    spec = importlib.util.spec_from_file_location("harvest_numbers", ROOT / "tools" / "harvest_numbers.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_generated_files_are_current(tmp_path):
    hn = _load()
    files = hn.build()   # raises if a guard site, a dated-line quote or a source key does not hold
    for path, text in files.items():
        fresh = tmp_path / path.name
        fresh.write_text(text)
        assert path.exists(), f"{path.name} is not committed"
        assert path.read_text() == fresh.read_text(), f"{path.name} is stale: run uv run python tools/harvest_numbers.py"


def test_every_macro_used_is_defined_and_sourced():
    defined = {}
    for line in (PAPER / "numbers.tex").read_text().splitlines():
        m = re.match(r"\\hnset\{(\w+)\}\{[^}]*\}% (\S.*)$", line)
        if m:
            defined[m.group(1)] = m.group(2)
    body = "\n".join(l for l in (PAPER / "main.tex").read_text().splitlines() if not l.lstrip().startswith("%"))
    used = set(re.findall(r"\\(?:hn|strip)\{(\w+)\}", body))
    assert used, "main.tex uses no generated number"
    assert not used - set(defined), f"undefined: {sorted(used - set(defined))}"
    assert all(src.strip() for src in defined.values())


def test_guard_sites_hold_their_anchor():
    hn = _load()
    assert hn.GUARDS
    for f, cause, _row, _gid, line, anchor, _what, designed in hn.GUARDS:
        text = (ROOT / f).read_text().splitlines()
        assert anchor in text[line - 1], f"{f}:{line} no longer holds {anchor!r} ({cause})"
        assert designed in {"A-r1", "A-rev", "B-r2", "A-r2"}


def test_dated_lines_cover_section_12():
    hn = _load()
    rows = hn.dated_lines()
    prereg = (ROOT / "benchmark" / "ARTIFACT_PREREG.md").read_text()
    s12 = prereg.split("\n## 12. Dated lines\n", 1)[1].split("\n## 13.", 1)[0]
    assert len(rows) == len(re.findall(r"^- \d{4}-\d{2}-\d{2} ", s12, re.M))
    assert all(r["cls"] in {"AFTER", "BEFORE", "NONE"} for r in rows)
