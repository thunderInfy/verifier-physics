"""The seeded-referee paper (papers/seeded-referee/main.tex) types no number by hand. numbers.py generates
numbers.tex from the study's analysis.json; these tests check that the committed numbers.tex is what numbers.py
writes now, that main.tex's body carries no digit outside a short list of names, that every generated macro is used
(and every macro main.tex uses from numbers.tex is defined there), and that the section 16 headline and its scope, as
main.tex prints them, equal the analysis output word for word. Bundle ids in the body must be the study's bundles,
every quotation in the discussion's notices paragraph must be a verbatim finish notice from MAIN.md, every quotation
from the referee brief (\\briefq) must be the brief's text on the lines printed, and the values
numbers.py reads from committed files rather than analysis.json (the B0 and scorer sha256s, the scorer's last-change
commit and the first commit adding main-run outputs) are checked against the files and git."""
import hashlib
import importlib.util
import json
import re
import subprocess
from pathlib import Path

from conftest import assert_on_history, fail_unless_shallow

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "papers" / "seeded-referee"
STUDY = ROOT / "research" / "next-paper" / "seeded-referee"
HINT = "run: uv run python papers/seeded-referee/numbers.py"

DEFINE = re.compile(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}%")

# Digits main.tex may carry in its body, as whole tokens: stratum, cap, baseline and rewrite-kind names, model ids,
# file names, preregistration section and amendment numbers, and the interval level. Anything else must come from a
# macro.
ALLOWED = [
    r"\bS[123]\b", r"\bK2\b", r"\bB[01]\b", r"\bb[01]\.py\b", r"\bv[12]\b", r"\bF[1-6]\b",
    r"gpt-6\.3-astra", r"claude-opus-5-5", r"\bsha256s?\b", r"SHA256SUMS",
    r"\bsection 1[256]\b", r"\bsection 3\b", r"\bAmendment [456]\b", r"\b95\\%",
    r"\\texttt\{b1/briefs/(?:plain|reference)\.md\}", r"\\texttt\{tests/test\\_seeded\\_b1\\_briefs\.py\}",
    r"\\briefq\{\d+--\d+\}",  # a referee-brief line range, checked by test_brief_quotes_verbatim
]
BUNDLE = re.compile(r"\br\d{6}\b")  # a bundle id: checked against the study's bundles, then removed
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


def _bundles() -> set[str]:
    inputs = json.loads((STUDY / "main" / "analysis.json").read_text())["inputs"]["rater"]
    return {f["bundle"] for f in inputs["files"]}


def test_numbers_tex_regenerates_byte_identical():
    assert _numbers_module().render() == (PAPER / "numbers.tex").read_text(), f"numbers.tex is stale; {HINT}"


def test_no_typed_digits_in_body():
    body = _body()
    known = (STUDY / "main" / "MAIN.md").read_text() + (STUDY / "PREREG.md").read_text()
    for h in HEX.findall(body):
        if re.search(r"\d", h):
            assert h in known, f"hex {h} in main.tex is not printed in MAIN.md or PREREG.md"
    body = HEX.sub(" ", body)
    bundles = _bundles()
    for b in BUNDLE.findall(body):
        assert b in bundles, f"{b} in main.tex is not one of the study's bundles"
    body = BUNDLE.sub(" ", body)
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


def test_hypothesis_quotes_verbatim():
    """Each ``...'' quotation in the notices paragraph is a finish notice's words, verbatim, from MAIN.md."""
    text = _strip_comments((PAPER / "main.tex").read_text())
    m = re.search(r"\\paragraph\{What the raters' notices say, and what is untested\.\}(.*?)(?=\\paragraph|\\section)",
                  text, re.S)
    assert m, "main.tex has no notices paragraph"
    para = m.group(1)
    assert "untested" in para
    quotes = [" ".join(q.split()) for q in re.findall(r"``(.*?)''", para, re.S)]
    assert quotes, "the notices paragraph quotes no finish notice"
    notices = (STUDY / "main" / "MAIN.md").read_text().split("## The finish notices, verbatim", 1)[1]
    notices = " ".join(" ".join(line.removeprefix(">") for line in notices.splitlines()).split())
    for q in quotes:
        assert q in notices, f"not a verbatim finish notice in MAIN.md: {q}"


BRIEFQ = re.compile(r"\\briefq\{(\d+)--(\d+)\}\{((?:[^{}]|\{[^{}]*\})*)\}")


def _flat(text: str) -> str:
    return " ".join(text.split())


def test_brief_quotes_verbatim():
    """Every \\briefq quotation is the referee brief's own text (whitespace normalised) and lies on the lines the paper
    prints; the brief is the one the paper and the study record pin (sha256 6839c539...)."""
    brief = (STUDY / "referee-prompt.md").read_text()
    sha = hashlib.sha256(brief.encode()).hexdigest()
    assert sha.startswith("6839c539"), "referee-prompt.md is not the brief the study pinned"
    text = _strip_comments((PAPER / "main.tex").read_text())
    body = text.split("\\begin{document}", 1)[1]
    assert re.search(rf"Referee prompt & \\sha\{{{sha}\}}", body), "the frozen-items table does not print the brief's sha256"
    quotes = BRIEFQ.findall(body)
    assert quotes, "main.tex quotes nothing from the referee brief"
    assert len(quotes) == body.count("\\briefq{"), "a \\briefq call the test cannot parse"
    lines = brief.splitlines()
    for a, b, q in quotes:
        a, b, q = int(a), int(b), _flat(q)
        assert q in _flat(brief), f"not verbatim in referee-prompt.md: {q}"
        assert q in _flat(" ".join(lines[a - 1:b])), f"quotation not on lines {a}-{b} of referee-prompt.md: {q}"
        narrower = (_flat(" ".join(lines[a:b])), _flat(" ".join(lines[a - 1:b - 1])))
        assert all(q not in s for s in narrower), f"lines {a}-{b} are wider than the quotation needs: {q}"


def test_frozen_shas_are_the_files():
    mod, macros = _numbers_module(), _macros()
    assert macros["BZeroSha"] == hashlib.sha256(mod.B0_PY.read_bytes()).hexdigest()
    assert macros["BZeroSha"].startswith("52ea1450c8d4"), "B0's sha256 is not the one the study record prints"
    assert macros["ScorerSha"] == hashlib.sha256(mod.SCORER.read_bytes()).hexdigest()


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def test_scorer_frozen_before_main_outputs():
    """The scorer's last change is an ancestor of the first commit that added main-run outputs, and numbers.py names
    both commits correctly."""
    mod = _numbers_module()
    scorer = assert_on_history(mod.SCORER_COMMIT)
    first = assert_on_history(mod.FIRST_MAIN_OUTPUT_COMMIT)
    last = _git("log", "-1", "--format=%H", "--", str(mod.SCORER.relative_to(ROOT))).stdout.strip()
    if not last:
        fail_unless_shallow("no commit changes scoring/score_items.py")
    assert last == scorer, f"score_items.py last changed in {last}, not {scorer}: update numbers.py"
    added = _git("log", "--diff-filter=A", "--format=%H", "--",
                 ":(glob)research/next-paper/seeded-referee/main/r*/**").stdout.split()
    if not added:
        fail_unless_shallow("no commit adds main-run outputs")
    assert added[-1] == first, f"the first commit adding main-run outputs is {added[-1]}, not {first}"
    assert _git("merge-base", "--is-ancestor", scorer, first).returncode == 0, \
        "the scorer's last change is not an ancestor of the first main-output commit"
