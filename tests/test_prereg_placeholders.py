"""A signed preregistration carries no placeholder.

Drafts under research/ (e.g. research/next-paper/seeded-referee/PREREG.md) mark every value not known yet as a token
`TODO(NAME)` and carry the status line `Status: DRAFT (unsigned)`. Signing changes that line to one starting
`Status: SIGNED`. From then on no `TODO(` may remain. Files without such a line (the older preregistrations, whose
status lines read FINAL or AGREED) are not judged. Fast, no Lean."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIGNED = "Status: SIGNED"
TOKEN = "TODO("


def leftover_tokens(text: str) -> list[tuple[int, str]]:
    """(line number, line) of every line holding a TODO( token, if the text is signed; else []."""
    lines = text.splitlines()
    if not any(line.startswith(SIGNED) for line in lines):
        return []
    return [(i, line) for i, line in enumerate(lines, 1) if TOKEN in line]


def prereg_files() -> list[Path]:
    return sorted((ROOT / "research").rglob("PREREG*.md"))


def test_signed_preregistrations_have_no_placeholder():
    bad = []
    for path in prereg_files():
        for n, line in leftover_tokens(path.read_text(encoding="utf-8")):
            bad.append(f"{path.relative_to(ROOT)}:{n}: {line.strip()}")
    assert not bad, "signed preregistration still holds placeholders:\n" + "\n".join(bad)


def test_the_scan_finds_the_preregistrations():
    names = {p.relative_to(ROOT).as_posix() for p in prereg_files()}
    assert "research/next-paper/seeded-referee/PREREG.md" in names
    assert "research/next-paper/fresh-writer/PREREG-S.md" in names


def test_check_fires_on_a_signed_text_with_a_token():
    text = "# Prereg\n\nStatus: SIGNED by the team\n\nThe target is TODO(SUPPLY_N_TRUE) plants.\n"
    assert leftover_tokens(text) == [(5, "The target is TODO(SUPPLY_N_TRUE) plants.")]


def test_check_passes_on_an_unsigned_text_with_a_token():
    text = "# Prereg\n\nStatus: DRAFT (unsigned)\n\nThe target is TODO(SUPPLY_N_TRUE) plants.\n"
    assert leftover_tokens(text) == []


def test_check_passes_on_a_signed_text_without_a_token():
    assert leftover_tokens("Status: SIGNED\n\nThe target is 110 plants.\n") == []


def test_status_must_start_the_line():
    # a mention of the signed form inside prose (indented or quoted) does not sign the file
    text = "Status: DRAFT (unsigned)\nSigning sets `Status: SIGNED`.\n  Status: SIGNED\nTODO(X)\n"
    assert leftover_tokens(text) == []
