"""papers/scheme-claims/tools/prose_invariants.py (a guard for prose-only edits of the paper): a smoke test on the
current main.tex, and three small cases showing what a comparison catches."""
import importlib.util
import re
from pathlib import Path

PAPER = Path(__file__).resolve().parent.parent / "papers" / "scheme-claims"


def _tool():
    s = importlib.util.spec_from_file_location("prose_invariants", PAPER / "tools" / "prose_invariants.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


P = _tool()


def test_extractor_runs_on_the_paper():
    # the paper and the body of its companion (the editorial pass moved the audit records, app:corrected among
    # them, to companion.tex)
    companion = (PAPER / "companion.tex").read_text()
    main = (PAPER / "main.tex").read_text()
    tex = main[:main.rindex("\\bibliographystyle")] + companion[companion.index("\\begin{document}"):]
    got = P.extract(tex)
    assert list(got)[0] == "abstract" and {"sec:intro", "sec:trust", "sec:outside", "sec:v3", "sec:outlook",
                                           "app:glossary", "app:v3", "app:corrected", "app:trust"} <= set(got)
    assert all(set(v) == set(P.LISTS) for v in got.values())
    body = re.sub(r"(?<!\\)%.*", "", tex)
    body = body[body.index("\\begin{abstract}"):]
    # every generated number and marker of the body is in exactly one section's list
    assert sum(len(v["rn"]) for v in got.values()) == len(re.findall(r"\\(?:rn|repro)\{", body))
    assert sum(len(v["refs"]) for v in got.values()) == len(re.findall(r"\\(?:ref|eqref|cite|label)\{", body))
    assert "not" in got["sec:v3"]["bounds"] and "blind" in got["sec:v3"]["labels"]
    assert "frozen" in got["sec:v3"]["labels"] and "sensitivity" in got["sec:v3"]["labels"]
    # the section types no number: its only digits are those of the sets' fixed names (tab:names)
    names = re.findall(r"outside sets? ([123])(?: and ([123]))?", dict(P.sections(tex))["sec:v3"], re.I)
    assert sorted(got["sec:v3"]["numbers"]) == sorted(d for m in names for d in m if d)
    # the density pass moved the record of each correction, with its commits, from the section to its appendix
    assert "31f2218" in got["app:corrected"]["hashes"] and got["sec:corrected"]["hashes"] == []
    text, summary = P.compare(tex, tex)
    assert summary["differences"] == 0 and summary["identical"] == summary["lists"] == len(got) * len(P.LISTS)


BEFORE = r"""\begin{abstract}
The check is exact and does not verify the claim; it decides 3 of 10 fields at commit \code{abc1234}
(Section~\ref{sec:a}). Every verdict is \V{} or \R.
\end{abstract}
\section{One}\label{sec:a}
A pass is tested, not proven. It holds for $x \le 1$ only.
"""


def test_dropped_negation_number_and_label_are_listed_with_their_sentences():
    after = BEFORE.replace("does not verify", "does verify").replace("3 of 10", "3 of 11").replace(
        "tested, not proven", "proven")
    text, summary = P.compare(BEFORE, after)
    assert summary["unjustified"] == summary["differences"] >= 5
    for line in ("-not", "-10", "+11", "-tested", "The check is exact and does not verify the claim",
                 "The check is exact and does verify the claim", "      before: ", "      after : "):
        assert line in text, line
    # a note justifies a difference; a note that matches nothing is reported
    _, s2 = P.compare(BEFORE, after, {"abstract | bounds | -not": "x", "abstract | bounds | -nothing": "y"})
    assert s2["unjustified"] == summary["unjustified"] - 1 and s2["stale_notes"] == 1


def test_rewording_that_keeps_every_token_is_clean_and_a_reorder_is_seen():
    reworded = BEFORE.replace("A pass is tested, not proven.", "Passing is tested, not proven.")
    assert P.compare(BEFORE, reworded)[1]["differences"] == 0
    swapped = BEFORE.replace("A pass is tested, not proven.", "A pass is not proven, only tested.").replace(
        "$x \\le 1$ only", "$x \\le 1$")
    text, summary = P.compare(BEFORE, swapped)
    assert summary["differences"] >= 1 and "order differs" in text
    changed_math = BEFORE.replace("$x \\le 1$", "$x < 1$")
    assert "math" in P.compare(BEFORE, changed_math)[0]


def test_moved_section_is_a_difference_that_only_the_order_note_justifies():
    two = BEFORE + "\\section{Two}\\label{sec:b}\nNothing here is proven.\n"
    head, one, rest = two.partition("\\section{One}")
    body, sep, last = rest.partition("\\section{Two}")
    moved = head + sep + last + one + body
    _, s = P.compare(two, moved)
    assert s["differences"] == s["unjustified"] == 1 and s["identical"] == s["lists"]
    _, s = P.compare(two, moved, {"sections | order": "moved"})
    assert s["differences"] == 1 and s["unjustified"] == 0 and s["stale_notes"] == 0
    _, s = P.compare(two, BEFORE, {"sections | order": "moved"})      # a dropped section is not an order change
    assert s["unjustified"] >= 1 or s["stale_notes"] == 1


def test_one_note_per_section_and_the_compact_report():
    """A note "SECTION | *" justifies every difference of that section and "SECTION | LIST | *" every token of one
    list; the exact key wins; a wildcard that matches nothing is stale. The compact report has the tokens and the
    note and none of the sentences, and its summary is the full report's."""
    after = BEFORE.replace("does not verify", "does verify").replace("3 of 10", "3 of 11").replace(
        "tested, not proven", "proven")
    full, s0 = P.compare(BEFORE, after)
    assert s0["unjustified"] == s0["differences"] >= 5
    _, s1 = P.compare(BEFORE, after, {"abstract | *": "the abstract was rewritten", "sec:a | labels | *": "label moved"})
    assert s1["differences"] == s0["differences"] and s1["stale_notes"] == 0
    assert 0 < s1["unjustified"] < s0["unjustified"]                      # sec:a's bounds list has no note
    _, s2 = P.compare(BEFORE, after, {"abstract | *": "x", "sec:a | *": "y", "sec:a | bounds | -not": "exact"})
    assert s2["unjustified"] == 0 and s2["stale_notes"] == 0
    _, s3 = P.compare(BEFORE, after, {"abstract | *": "x", "sec:a | *": "y", "sec:nowhere | *": "z"})
    assert s3["unjustified"] == 0 and s3["stale_notes"] == 1
    short, s4 = P.compare(BEFORE, after, {"abstract | *": "the abstract was rewritten", "sec:a | *": "y"}, compact=True)
    assert s4 == s2 and len(short) < len(full) / 2
    assert "  note: the abstract was rewritten" in short and "-not" in short and "+11" in short
    assert "before: " not in short and "reworded sentence (BEFORE" not in short
    unnoted, _ = P.compare(BEFORE, after, compact=True)
    assert "UNJUSTIFIED" in unnoted
