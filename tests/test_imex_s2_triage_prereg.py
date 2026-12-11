"""The IMEX stage 2 triage addendum prereg entry: every sha256 it writes equals the hash of the named file or folder on
disk (folders by the listing rule of benchmark/imex_s2/make_triage_inputs.py, as INPUT_HASHES.json states it), the
controls key's sha256 matches, no other hash appears, and the prereg index (benchmark/prereg/index.py) lists the entry."""
import hashlib
import json
import re
from pathlib import Path

from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "benchmark" / "prereg" / "20261209T125137Z-prereg-imex-s2-triage.md"
TRIAGE = ROOT / "benchmark" / "imex_s2" / "triage"
KEY = ROOT / "benchmark" / "imex_s2" / "triage_controls_key.json"
DOCS = ROOT / "benchmark" / "claims_r5" / "docs"
HEX = re.compile(r"\b[0-9a-f]{64}\b")

FILES = {
    "TRIAGE_BRIEF.md": TRIAGE / "TRIAGE_BRIEF.md",
    "TRIAGE_ITEMS_w1.json": TRIAGE / "TRIAGE_ITEMS_w1.json",
    "TRIAGE_ITEMS_w2.json": TRIAGE / "TRIAGE_ITEMS_w2.json",
}
FOLDERS = {   # the name the entry writes -> folder under benchmark/claims_r5/docs/
    "ClimaTimeSteppers.jl": "CliMA__ClimaTimeSteppers.jl",
    "pyGIMLi": "gimli-org__pyGIMLi",
    "XCALibre.jl": "mberto79__XCALibre.jl",
    "Jutul.jl": "sintefmath__Jutul.jl",
    "Kinetic.jl": "vavrines__Kinetic.jl",
    "VoronoiFVM.jl": "WIAS-PDELib__VoronoiFVM.jl",
}


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _folder_sha(d: Path) -> str:
    """make_triage_inputs.folder_hash: '<sha256>  <relative path>\\n' per regular file, sorted by path."""
    files = sorted((p for p in d.rglob("*") if p.is_file()), key=lambda p: p.relative_to(d).as_posix())
    return _sha("".join(f"{_sha(p.read_bytes())}  {p.relative_to(d).as_posix()}\n" for p in files).encode("utf-8"))


def _text() -> str:
    return ENTRY.read_text(encoding="utf-8")


def _written(name: str) -> str:
    m = re.search(re.escape(name) + r" ([0-9a-f]{64})\b", _text())
    assert m, f"the entry writes no sha256 after {name!r}"
    return m[1]


def test_file_hashes_match_disk_and_input_hashes():
    recorded = json.loads((TRIAGE / "INPUT_HASHES.json").read_text(encoding="utf-8"))["files"]
    for name, path in FILES.items():
        h = _written(name)
        assert h == _sha(path.read_bytes()), name
        assert h == recorded[path.relative_to(ROOT).as_posix()], name


def test_folder_hashes_match_disk_and_input_hashes():
    data = json.loads((TRIAGE / "INPUT_HASHES.json").read_text(encoding="utf-8"))
    rule = "'<sha256>  <relative path>\\n' per regular file, sorted by path"
    assert rule in data["rule"] and rule in _text()
    assert sorted(data["folders"]) == sorted(f"benchmark/claims_r5/docs/{d}" for d in FOLDERS.values())
    for name, d in FOLDERS.items():
        h = _written(name)
        assert h == _folder_sha(DOCS / d), name
        assert h == data["folders"][f"benchmark/claims_r5/docs/{d}"]["sha256"], name


def test_controls_key_hash():
    m = re.search(r"triage_controls_key\.json, sha256 ([0-9a-f]{64})\b", _text())
    assert m and m[1] == _sha(KEY.read_bytes())


def test_no_other_hash_in_the_entry():
    expected = {_sha(p.read_bytes()) for p in FILES.values()} | {_sha(KEY.read_bytes())}
    expected |= {_folder_sha(DOCS / d) for d in FOLDERS.values()}
    found = HEX.findall(_text())
    assert len(found) == len(expected) == 10
    assert set(found) == expected


def test_entry_is_indexed():
    first = _text().split("\n", 1)[0]
    assert first.startswith("- 2026-12-09 PREREG IMEX S2 TRIAGE ADDENDUM ")
    assert f"| `{ENTRY.name}` | {first} |" in prereg_index().render()
