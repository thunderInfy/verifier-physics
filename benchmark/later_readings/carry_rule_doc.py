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
ORDER = ("universal", "existential", "existential_bound", "fixed", "not_applicable", "neither")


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
        "Written by `carry_rule_doc.py` from `carry_rule.json` (second version), which is the rule and gives a reason",
        "for every row.",
        "**The principle.** The checker decides a specification, not the printed sentence. What it decides is always:",
        "for every member of the specification's set, in every slot, the property holds (a specification at one scheme",
        "or one value has a set of one member). VERIFIED: that is true. REFUTED: some member is a counterexample. The",
        "checker never decides a \"for some\" statement. The quantifier is the sentence's: it comes from the slot value",
        "the reader recorded. The writer of the specification records, for each slot, the relation of the two SETS,",
        "the specification's S' against the sentence's S, and nothing about a quantifier:",
        "",
    ]
    out += [f"- `{rel}`: {text}" for rel, text in d["relations"].items()]
    out += ["", "and for the cfl slot what the specification states there (`spec_cfl`):", ""]
    out += [f"- `{name}`: {text}" for name, text in d["spec_cfl"].items()]
    out += [
        "",
        "A verdict passes to the claim only if it follows logically from the decided statement. What does not follow",
        "does not pass. A verdict passes only if all four slots let it pass. `error` is a record that no pair of sets",
        "can be (the scorer refuses); so is a row that is missing.",
        "",
        "**Classes of the slot values** (a universal or existential set has more than one member):",
    ]
    for slot in d["classes"]:
        by_class: dict = {}
        for value, cls in d["classes"][slot].items():
            by_class.setdefault(cls, []).append(f"`{value}`")
        out.append(f"- {slot}: " + "; ".join(f"{', '.join(values)} = {cls}" for cls, values in by_class.items()))
    out += ["", "A value is `fixed` when the sentence names one member and `not_applicable` when the claim has nothing in the",
            "slot; `class_reasons` in the file gives the reason for each value."]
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
        "**Notes on claim kinds** (from `docs/claim-kinds.md`):",
        "- `stable_for_small_cfl` is the one kind that does not state \"for every member of a set\": it states \"there",
        "  is a bound below which\", and is recorded with spec_cfl `some_bound`. Its VERIFIED proves \"there is a bound\"",
        "  and \"for some CFL number\", and nothing about a given value or range. Its REFUTED refutes \"there is a bound\"",
        "  and every \"for every CFL number of S\" whose S contains (0, c] for some c > 0.",
        "- `limiter_accuracy` says \"there is a constant C such that for all ...\". The constant is not a slot; over the",
        "  four slots the statement is \"for every\".",
        "- `ssp_coefficient` is a statement about numbers, with no quantifier: it has nothing in the cfl and data slots.",
        "- `converges_order_p`, `converges_order_p_l1`, `converges_order_p_linf`, `converges_to_riemann_solution` and",
        "  `correct_shock_speed` are decided on the specification's own data: S' has one member, chosen by the writer,",
        "  which is `narrowed` against a sentence that is universal over data. Most of their verdicts are words of",
        "  `carries_nothing`.",
        "- \"At least p\" in the order kinds is not a matter of this file: the order is in the reading's",
        "  `property_params`, not in a quantifier slot, and the specification states the order the reading states. When",
        "  the reading's order is a free symbol, the params slot is universal and a specification at one order is",
        "  `narrowed`.",
        "- No kind states the denial of a property, so the exchange for negative polarity is the only one.",
        "",
        "**Five worked cases** (invented sentences, no item of any set):",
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
        "4. *Verified on a wider set proves \"for some\".* \"The method M has P for some CFL number between 0.5 and 1.\"",
        "   Read: scheme fixed, cfl existential, positive. The specification states P for M and every CFL number in",
        "   (0, 1]: cfl `widened`, spec_cfl `range`. VERIFIED passes: P holds at every CFL number of [0.5, 1], so at one",
        "   of them. REFUTED does not pass, and would not on any relation: one failing CFL number refutes \"for every\",",
        "   never \"for some\".",
        "5. *The sentence at one value, the specification on a range.* \"At CFL number 0.1, the method M has P.\" Read:",
        "   scheme fixed, cfl fixed, positive. The specification states P for M and every CFL number in (0, 0.5]: cfl",
        "   `widened`, spec_cfl `range`. VERIFIED passes: 0.1 lies in (0, 0.5]. REFUTED does not: the failure may be at",
        "   0.4. A specification at CFL number 0.1 itself is `same` with spec_cfl `value`, and both verdicts pass.",
    ]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if "--check" in sys.argv[1:]:
        sys.exit(0 if PAGE.read_text() == render() else 1)
    PAGE.write_text(render())
