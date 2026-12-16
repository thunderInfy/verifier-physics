"""Tests of the seeded-referee referee brief (referee_prompt.py, referee-prompt.md; PREREG.md section 11).

Run: uv run pytest -q research/next-paper/seeded-referee/test_referee_prompt.py   (stdlib, no Lean, no referee)
"""

from __future__ import annotations

import difflib
import hashlib
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import referee_prompt as RP  # noqa: E402

PREREG = HERE / "PREREG.md"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def section(text: str, n: int) -> str:
    return text.split(f"\n## {n}. ", 1)[1].split("\n## ", 1)[0]


def fenced(text: str, lang: str) -> str:
    """The body of the first two-space-indented fenced block of that language, de-indented (a line `   ``` ` inside
    the diff, a context line, does not close it)."""
    block = text.split(f"\n  ```{lang}\n", 1)[1].split("\n  ```\n", 1)[0]
    assert all(x.startswith("  ") or x == "" for x in block.splitlines())
    return "\n".join(x[2:] for x in block.splitlines()) + "\n"


def test_diff_is_section_11s():
    assert fenced(section(PREREG.read_text(), 11), "diff") == RP.DIFF


def test_prompt_is_deterministic_and_committed():
    a, b = RP.referee_prompt(), RP.referee_prompt()
    assert a == b == RP.OUT.read_bytes()


def body(text: str) -> str:
    """The preregistration without its revision history (older entries keep the tokens they named)."""
    return text.split("\n## Revisions of the draft\n", 1)[0]


def test_prereg_pins_the_committed_prompt():
    text = PREREG.read_text()
    digest = sha(RP.OUT.read_bytes())
    assert "TODO(REFEREE_PROMPT_SHA)" not in body(text)
    assert "TODO(PLANT_PY_SHA)" not in body(text) and body(text).count("TODO(RULES_SHA)") == 0
    assert body(text).count("TODO(") == 0               # the final fill: no token left in the body
    assert sha((HERE / "probe" / "v4" / "RULES.SHA256SUMS").read_bytes()) in body(text)
    assert section(text, 3).count(digest) == 1          # the scope sentence
    assert section(text, 11).count(digest) == 1
    assert section(text, 17).count(digest) == 1


def test_prereg_quotes_the_slot_list_verbatim():
    text = PREREG.read_text()
    assert "TODO(SLOT_LIST)" not in body(text)
    assert fenced(section(text, 11), "text") == RP.SLOT_LIST


def test_the_change_is_only_the_two_hunks():
    old = RP.ARM_S.read_text().split("\n")
    new = RP.referee_prompt().decode().split("\n")
    ops = [op for op in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if op[0] != "equal"]
    # 0-based: line 143 replaced by two lines (the schema's `site`); a blank line and the paragraph inserted after
    # line 153, the closing fence (the aligner reports the same text as inserted after the blank line 154)
    assert [(tag, i1, i2) for tag, i1, i2, _, _ in ops] == [("replace", 143, 144), ("insert", 155, 155)]
    assert ops[0][3:] == (143, 145) and ops[1][3:] == (156, 166)
    added = [t for op, t in RP.parse_diff()[1][2] if op == "+"]
    assert old[153] == new[154] == "```" and new[155:165] == added and old[154:] == new[165:]
    assert new[143] == old[143] + ","                   # lean_quote kept, a comma added for the next field


def test_slot_list_is_four_kinds_without_index():
    items = [re.fullmatch(r"- `(\w+)`: (.+)[;.]", x) for x in RP.SLOT_LIST.splitlines()]
    assert all(items) and tuple(m.group(1) for m in items) == RP.SLOTS
    assert not any(re.search(r"\d", m.group(2)) for m in items)       # kind only: no index, no count
    schema = [x for x in RP.referee_prompt().decode().split("\n") if '"site":' in x]
    assert len(schema) == 1 and '"slot": "parameters | hypothesis | body | negation"' in schema[0]
    assert '"lean_term":' in schema[0]


def test_arm_s_text_kept():
    text = RP.referee_prompt().decode()
    for kept in ("Some bundles may contain errors, possibly none. Judge each unit on its own.",
                 "Compare each expression with the spec string node by node.",
                 "## The 29 units", "Give all 29 units, in the order of the table above."):
        assert text.count(kept) == 1, kept
    assert text.count("{N}") == 1
    assert "\nList at most 3 issues per unit.\n" in text
    assert "quote the smallest Lean subterm that contains everything you object to, copied verbatim from part 1." in text
    assert "subterm you object to" not in text          # the first wording (2026-12-16 revision), replaced


# the word list of referee-prompt-check.md (a): drawn from the atoms and the planting rules; none may occur in the lines
# the diff adds (case-insensitive, as substrings)
LEAK_WORDS = ("atom", "plant", "seed", "mutant", "mutat", "error", "mistake", "wrong", "fault", "subtle", "perturb",
              "swap", "shift", "stencil", "neighbour", "neighbor", "coefficient", "constant", "divisor", "halv",
              "scale", "endpoint", "open", "closed", "strict", "narrow", "shrink", "widen", "range", "domain",
              "region", "cfl", "lam", "quantif", "exists", "∃", "∀", "outermost", "scope", "flip", "direction",
              "invert", "revers", "polarity", "drop", "missing", "remove", "delete", "absent", "added", "extra",
              "inequal", "operator", "update", "flux", "order", "monoton", "superbee", "refut", "false", "true",
              "faithful", "rewrite", "equivalen", "match", "catch", "locat", "key")


def added_lines() -> list[str]:
    return [t for _, _, ops in RP.parse_diff() for op, t in ops if op == "+"]


@pytest.mark.parametrize("word", LEAK_WORDS)
def test_added_lines_name_no_rule_atom_or_family(word):
    hits = [x for x in added_lines() if word in x.lower()]
    assert not hits, hits


def test_apply_refuses_a_changed_input():
    text = RP.ARM_S.read_text().replace('"lean_quote": "the Lean text, with file:line"', '"lean_quote": "x"')
    with pytest.raises(RP.Refused):
        RP.apply_diff(text)
