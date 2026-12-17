"""The seeded-referee paper (papers/seeded-referee/main.tex) types no number by hand. numbers.py generates
numbers.tex from the study's analysis.json; these tests check that the committed numbers.tex is what numbers.py
writes now, that main.tex's body carries no digit outside a short list of names, that every generated macro is used
(and every macro main.tex uses from numbers.tex is defined there), and that the section 16 headline and its scope, as
main.tex prints them, equal the analysis output word for word."""
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "papers" / "seeded-referee"
STUDY = ROOT / "research" / "next-paper" / "seeded-referee"
HINT = "run: uv run python papers/seeded-referee/numbers.py"

DEFINE = re.compile(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}%")

# Digits main.tex may carry in its body, as whole tokens: stratum, cap and baseline names, model ids, file names,
# preregistration section and amendment numbers, and the interval level. Anything else must come from a macro.
ALLOWED = [
    r"\bS[123]\b", r"\bK2\b", r"\bB[01]\b", r"\bb[01]\.py\b", r"\bv[12]\b",
    r"gpt-6\.3-astra", r"claude-opus-5-5", r"\bsha256s?\b", r"SHA256SUMS",
    r"\bsection 1[56]\b", r"\bsection 3\b", r"\bAmendment [456]\b", r"\b95\\%",
]
COLSPEC = re.compile(r"\\begin\{tabularx?\}(\{\\linewidth\})?\{[^{}]*(\{[^{}]*\}[^{}]*)*\}")
REFLABEL = re.compile(r"\\(?:ref|label)\{[^}]*\}")
HEX = re.compile(r"\b[0-9a-f]{12,64}\b")


def _strip_comments(text: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", text)


def _numbers_module():
    spec = importlib.util.spec_from_file_location("seeded_paper_numbers", PAPER / "numbers.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _macros() -> dict[str, str]:
    out = {}
    for line in (PAPER / "numbers.tex").read_text().splitlines():
        if line.startswith("\\newcommand"):
            m = DEFINE.match(line)
            assert m, f"numbers.tex: macro name not letters-only or line malformed: {line}"
            out[m.group(1)] = m.group(2)
    return out


def _body() -> str:
    text = (PAPER / "main.tex").read_text()
    return _strip_comments(text.split("\\begin{document}", 1)[1])


def test_numbers_tex_regenerates_byte_identical():
    assert _numbers_module().render() == (PAPER / "numbers.tex").read_text(), f"numbers.tex is stale; {HINT}"


def test_no_typed_digits_in_body():
    body = _body()
    known = (STUDY / "main" / "MAIN.md").read_text() + (STUDY / "PREREG.md").read_text()
    for h in HEX.findall(body):
        if re.search(r"\d", h):
            assert h in known, f"hex {h} in main.tex is not printed in MAIN.md or PREREG.md"
    body = HEX.sub(" ", body)
    body = COLSPEC.sub(" ", body)
    body = REFLABEL.sub(" ", body)
    for pattern in ALLOWED:
        body = re.sub(pattern, " ", body)
    stray = [line.strip() for line in body.splitlines() if re.search(r"\d", line)]
    assert not stray, "digits typed in main.tex (use a numbers.tex macro):\n" + "\n".join(stray)


def test_macros_used_and_defined():
    macros = _macros()
    assert len(macros) == len(set(macros)), "duplicate macro in numbers.tex"
    text = _strip_comments((PAPER / "main.tex").read_text())
    used = set(re.findall(r"\\([A-Za-z]+)", text))
    unused = sorted(set(macros) - used)
    assert not unused, f"numbers.tex macros main.tex never uses: {unused}"
    defined_here = set(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", text))
    assert not (defined_here & set(macros)), "main.tex redefines a numbers.tex macro"


def _between(text: str, tag: str) -> str:
    m = re.search(rf"% BEGIN {tag}\n(.*?)% END {tag}", text, re.S)
    assert m, f"main.tex has no BEGIN/END {tag} block"
    return m.group(1)


def _plain(tex: str, macros: dict[str, str]) -> str:
    tex = _strip_comments(tex)
    tex = re.sub(r"\\([A-Za-z]+)(\{\})?", lambda m: macros.get(m.group(1), m.group(0)), tex)
    tex = tex.replace("\\item", " ").replace("\\textminus{}", "-").replace("$", "").replace("~", " ")
    tex = tex.replace("\\%", "%").replace("\\_", "_").replace("\\,", "")
    tex = re.sub(r"\\(?:sha|texttt|seqsplit)\{([^{}]*)\}", r"\1", tex)
    tex = tex.replace("{}", "")
    assert "\\" not in tex, f"unexpanded TeX left in the headline: {tex}"
    return " ".join(tex.split())


def test_headline_verbatim():
    text = (PAPER / "main.tex").read_text()
    macros = _macros()
    printed = _plain(_between(text, "HEADLINE"), macros) + " " + _plain(_between(text, "SCOPE"), macros)
    analysis = json.loads((STUDY / "main" / "analysis.json").read_text())["headline"]
    assert analysis["variant"] == "both_pass"
    assert printed == " ".join(analysis["text"].split())
    main_md = (STUDY / "main" / "MAIN.md").read_text()
    m = re.search(r"^## Section 16 headline: both_pass\n\n(.+)$", main_md, re.M)
    assert m, "MAIN.md has no section 16 headline paragraph"
    assert printed == " ".join(m.group(1).split())
