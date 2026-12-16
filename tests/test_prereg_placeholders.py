"""A signed preregistration carries no placeholder outside its revision history.

Drafts under research/ (e.g. research/next-paper/seeded-referee/PREREG.md) mark every value not known yet as a token
`TODO(NAME)` and carry the status line `Status: DRAFT (unsigned)`. Signing changes that line to one starting
`Status: SIGNED`. From then on no `TODO(` may remain, except inside the "Revisions of the draft" section (from that
heading to the next heading of the same or higher level, or the end of the file), which records which tokens were
filled and so still names them. Files without such a status line (the older preregistrations, whose status lines read
FINAL or AGREED) are not judged. Fast, no Lean."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIGNED = "Status: SIGNED"
TOKEN = "TODO("
REVISIONS = "Revisions of the draft"
HEADING = re.compile(r"(#{1,6})\s+(.*?)\s*#*\s*$")


def judged_lines(lines: list[str]) -> list[tuple[int, str]]:
    """(line number, line) of every line outside the revisions section(s). A `#` line inside a fenced code block is
    not a heading. A fence closes only at its opener's indentation, so a quoted fence line inside the block (the
    context line `   ``` ` of a diff in an indented block) does not close it."""
    out: list[tuple[int, str]] = []
    skip_level = 0                       # > 0 while inside a revisions section opened at that heading level
    fence: str | None = None             # the opener's indentation while inside a fenced block
    for i, line in enumerate(lines, 1):
        stripped = line.lstrip()
        indent = line[: len(line) - len(stripped)]
        if fence is None and stripped.startswith(("```", "~~~")):
            fence = indent
        elif fence is not None and stripped.rstrip() in ("```", "~~~") and indent == fence:
            fence = None
        m = None if fence is not None else HEADING.fullmatch(line)
        if m:
            level = len(m.group(1))
            if skip_level and level <= skip_level:
                skip_level = 0
            if not skip_level and m.group(2) == REVISIONS:
                skip_level = level
        if not skip_level:
            out.append((i, line))
    return out


def leftover_tokens(text: str) -> list[tuple[int, str]]:
    """(line number, line) of every judged line holding a TODO( token, if the text is signed; else []."""
    lines = text.splitlines()
    if not any(line.startswith(SIGNED) for line in lines):
        return []
    return [(i, line) for i, line in judged_lines(lines) if TOKEN in line]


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


def test_seeded_prereg_body_has_no_token():
    """The seeded-referee draft, signed or not, holds no token outside its revisions (all filled in the final fill)."""
    lines = (ROOT / "research/next-paper/seeded-referee/PREREG.md").read_text(encoding="utf-8").splitlines()
    left = [(n, line) for n, line in judged_lines(lines) if TOKEN in line]
    assert left == [], left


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


SIGNED_WITH_HISTORY = """\
# Prereg

Status: SIGNED by the team

## 1. Supply

The target is {body} plants.

## Revisions of the draft

- Skeleton: the target was TODO(SUPPLY_N_TRUE).

### Detail of one revision

- TODO(ATOM_QUOTA) filled.

## Amendments

{after}
"""


def test_signed_text_with_a_token_in_the_revisions_only_passes():
    text = SIGNED_WITH_HISTORY.format(body="110", after="None.")
    assert leftover_tokens(text) == []


def test_signed_text_with_a_token_outside_the_revisions_fails():
    text = SIGNED_WITH_HISTORY.format(body="TODO(SUPPLY_N_TRUE)", after="None.")
    assert leftover_tokens(text) == [(7, "The target is TODO(SUPPLY_N_TRUE) plants.")]


def test_the_revisions_section_ends_at_the_next_heading_of_its_level():
    # a token after the revisions section (here under the next level-2 heading) is judged again
    text = SIGNED_WITH_HISTORY.format(body="110", after="Amended: TODO(B1_SHA).")
    assert leftover_tokens(text) == [(19, "Amended: TODO(B1_SHA).")]


def test_a_hash_line_in_a_code_block_is_not_a_heading():
    text = "Status: SIGNED\n\n## Revisions of the draft\n\n```text\n# Revisions of the draft\n```\n\nTODO(X) was filled.\n"
    assert leftover_tokens(text) == []
    text = "Status: SIGNED\n\n## 1. Body\n\n```text\n## Revisions of the draft\n```\n\nTODO(X)\n"
    assert leftover_tokens(text) == [(9, "TODO(X)")]


def test_a_quoted_fence_inside_an_indented_block_does_not_close_it():
    # section 11 of the seeded PREREG: a diff in a two-space-indented block quotes a closing fence as a context line
    text = ("Status: SIGNED\n\n## 11. Prompt\n\n  ```diff\n  @@ x @@\n   ```\n  +a\n  ```\n\n"
            "## Revisions of the draft\n\n- TODO(X) filled.\n")
    assert leftover_tokens(text) == []
    # and the block stays open past the quoted fence: a heading line there is not a heading
    text = "Status: SIGNED\n\n  ```diff\n   ```\n## Revisions of the draft\n  ```\n\nTODO(X)\n"
    assert leftover_tokens(text) == [(8, "TODO(X)")]


def test_unsigned_text_with_tokens_in_and_outside_the_revisions_passes():
    text = SIGNED_WITH_HISTORY.format(body="TODO(SUPPLY_N_TRUE)", after="None.").replace(
        "Status: SIGNED by the team", "Status: DRAFT (unsigned)")
    assert leftover_tokens(text) == []
