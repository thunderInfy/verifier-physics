"""Writes CARRY_RULE.md, the carry rule for a human reader, from carry_rule.json.

Usage: python3 -I benchmark/later_readings/carry_rule_doc.py [--check]

The two tables are computed from the rows of the JSON file, so the page cannot drift from the data;
tests/test_carry_rule.py fails when the committed page is not what `render()` returns. This script holds no
rule: it groups rows and prints them. Standard library only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA, PAGE = HERE / "carry_rule.json", HERE / "CARRY_RULE.md"
RELATIONS = ("same", "narrowed", "widened", "incomparable")
SHORT = {"VERIFIED": "V", "REFUTED": "R"}
ORDER = ("universal", "existential", "existential_bound", "fixed", "neither")


def _cells(rows: list, polarity: str, slots: list) -> dict:
    """{class: {spec_cfl: (cell per relation)}}; a class has the same cells in every slot, or this raises."""
    out: dict = {}
    for slot in slots:
        here: dict = {}
        for r in rows:
            if r["polarity"] == polarity and r["slot"] == slot:
                cell = here.setdefault((r["class"], r["spec_cfl"]), {}).setdefault(r["relation"], [])
                cell.append("error" if r.get("error") else SHORT[r["verdict"]] if r["passes"] else "")
        for (cls, spec), by_relation in here.items():
            line = tuple("error" if "error" in by_relation[rel] else " and ".join(filter(None, by_relation[rel])) or "none"
                         for rel in RELATIONS)
            assert out.setdefault(cls, {}).setdefault(spec, line) == line, (polarity, slot, cls, spec)
    return out


def _table(rows: list, polarity: str, slots: list) -> list:
    lines = ["| class of the slot | " + " | ".join(f"`{rel}`" for rel in RELATIONS) + " |", "|---|---|---|---|---|"]
    cells = _cells(rows, polarity, slots)
    for cls, by_spec in sorted(cells.items(), key=lambda kv: ORDER.index(kv[0])):
        groups: dict = {}
        for spec, line in by_spec.items():
            groups.setdefault(line, []).append(spec)
        for line, specs in groups.items():
            name = cls if len(groups) == 1 else f"{cls}, spec_cfl {' or '.join(specs)}"
            lines.append(f"| {name} | " + " | ".join(line) + " |")
    return lines


def render() -> str:
    d = json.loads(DATA.read_text())
    rows, order = d["rows"], d["order"]
    every = order["before_flip"] + order["after_flip"]
    data = [[{k: v for k, v in r.items() if k not in ("polarity", "why")} for r in rows
             if r["polarity"] == p and r["slot"] in order["before_flip"]] for p in ("positive", "negative")]
    assert data[0] == data[1], "the slots applied before the exchange have the same rows under both polarities"
    out = [
        "# The carry rule of the later readings",
        "",
        "Written by `carry_rule_doc.py` from `carry_rule.json`, which is the rule and gives a reason for every row.",
        "**The principle.** The checker decides a specification, not the printed sentence. Its verdict passes to the",
        "claim read from the sentence only if it follows logically from the decided statement, given the four quantifier",
        "slots the reader recorded and, for each slot, how the specification relates to the sentence there (`same`,",
        "`narrowed`, `widened`, `incomparable`; for the cfl slot also whether the decided statement is over a `range` of",
        "CFL numbers or at one `value`). What does not follow does not pass. A verdict passes only if all four slots",
        "let it pass. `error` is a record that cannot be scored (the scorer refuses); so is a row that is missing.",
        "",
        "**Classes of the slot values:**",
    ]
    for slot in d["classes"]:
        by_class: dict = {}
        for value, cls in d["classes"][slot].items():
            by_class.setdefault(cls, []).append(f"`{value}`")
        out.append(f"- {slot}: " + "; ".join(f"{', '.join(values)} = {cls}" for cls, values in by_class.items()))
    out += [
        "",
        "**Positive polarity** (the property holds for the slots as recorded). A cell lists the verdicts that pass.",
        "",
        *_table(rows, "positive", every),
        "",
        f"**Negative polarity** (the property fails for the slots as recorded). First `{'`, `'.join(order['before_flip'])}` is applied to the",
        f"checker's verdict on the property, with the positive table. Then VERIFIED and REFUTED are exchanged. Then `{'`, `'.join(order['after_flip'])}`",
        "are applied with this table, whose V and R are the verdicts AFTER the exchange (V: the checker refuted the property).",
        "",
        *_table(rows, "negative", order["after_flip"]),
        "",
        f"Verdict words: only `decisive` ({', '.join(d['decisive'])}) have rows; for a word of `carries_nothing` ({', '.join(d['carries_nothing'])}) there is no lookup and the field is undecided; any other word is a refusal.",
        f"Directions scored: {', '.join(d['direction']['scored'])}; never reaching the scorer: {', '.join(d['direction']['unscored'])}. One sensitivity lookup, beside the endpoint and never the endpoint: "
        + "; ".join(f"{s['slot']} `{s['value']}` with the class {s['class']}" for s in d["sensitivity"]) + ".",
        "",
        "**Three worked cases** (invented sentences, no item of any set):",
        "1. *Narrowed, universal.* \"Every scheme of the family F has property P for CFL numbers up to 1.\" Read: scheme",
        "   universal, cfl universal, positive. The specification takes one member of F and every CFL number in (0, 1]:",
        "   scheme `narrowed`, cfl `same`. REFUTED passes: one failing member refutes \"every\". VERIFIED does not pass:",
        "   the other members were not looked at, and the sentence stays undecided as printed.",
        "2. *Widened.* \"The method M has P for CFL numbers up to 0.5.\" Read: scheme fixed, cfl universal, positive. The",
        "   specification states P for M and every CFL number in (0, 1]: cfl `widened`, spec_cfl `range`. VERIFIED passes,",
        "   since (0, 0.5] lies inside (0, 1]. REFUTED does not: the failure may be at 0.8, where the sentence is silent.",
        "3. *Negative, with the trap.* \"No scheme of the class C has P for CFL numbers up to 1.\" Read: scheme universal,",
        "   cfl universal, negative. The specification states P for every scheme of C and every CFL number in (0, 1]:",
        "   both slots `same`. The checker answers REFUTED; exchanged, that is VERIFIED, and it does NOT pass: the",
        "   checker found one scheme of C failing at one CFL number, and the sentence says every scheme fails at every",
        "   one. Had the checker answered VERIFIED, the exchanged REFUTED would pass: P holds throughout.",
    ]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if "--check" in sys.argv[1:]:
        sys.exit(0 if PAGE.read_text() == render() else 1)
    PAGE.write_text(render())
