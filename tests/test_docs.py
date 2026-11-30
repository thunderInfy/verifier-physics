"""README.md and docs/: every relative link resolves, the front page stays a front page, its generated claim-kinds
table is the registry's, and two sentences whose earlier wording did not match what the tool prints. Fast: no Lean."""
import importlib.util
import re
from pathlib import Path

from physverify import claimkinds
from physverify.schemes import claims

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
EXPECTED_DOCS = {"FAULTS.md", "benchmarks.md", "claim-kinds.md", "class-theorems.md", "derivations.md",
                 "lean-certificates.md", "limiters.md", "reconstruction.md", "schemes.md", "systems.md", "theories.md",
                 "variational.md", "TRUST.md"}


def _tool():
    spec = importlib.util.spec_from_file_location("readme_kinds", ROOT / "tools" / "readme_kinds.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _slug(heading: str) -> str:
    """GitHub's anchor for a heading: lower case, punctuation dropped, spaces to hyphens."""
    text = re.sub(r"[`*]", "", heading.strip().lower())
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def _anchors(path: Path) -> set:
    prose = re.sub(r"```.*?```", "", path.read_text(), flags=re.S)
    return {_slug(m) for m in re.findall(r"^#{1,6} (.+)$", prose, flags=re.M)}


def _links(path: Path) -> list:
    prose = re.sub(r"```.*?```", "", path.read_text(), flags=re.S)
    prose = re.sub(r"`[^`\n]*`", "", prose)
    return re.findall(r"\[[^\]\n]*\]\(([^)\s]+)\)", prose)


def test_slug():
    assert _slug("Checks and claims") == "checks-and-claims"
    assert _slug("`el_equations`: these equations, of *this* Lagrangian") == "el_equations-these-equations-of-this-lagrangian"


def test_every_relative_link_resolves():
    assert {p.name for p in PAGES[1:]} == EXPECTED_DOCS
    checked = 0
    for page in PAGES:
        for link in _links(page):
            if re.match(r"[a-z]+://|mailto:", link):
                continue
            target, _, anchor = link.partition("#")
            dest = (page.parent / target).resolve() if target else page
            assert dest.exists(), f"{page.relative_to(ROOT)}: link to {link} does not resolve"
            if anchor:
                assert dest.suffix == ".md" and anchor in _anchors(dest), \
                    f"{page.relative_to(ROOT)}: no heading for #{anchor} in {dest.relative_to(ROOT)}"
            checked += 1
    assert checked >= 50


def test_the_index_lists_every_docs_file():
    readme = (ROOT / "README.md").read_text()
    index = readme.split("## Documentation", 1)[1].split("\n## ", 1)[0]
    assert set(re.findall(r"\(docs/([\w.-]+\.md)\)", index)) == EXPECTED_DOCS


def test_the_front_page_stays_short():
    assert len((ROOT / "README.md").read_text().splitlines()) <= 260


def test_short_claim_kinds_table_is_generated():
    rk = _tool()
    full = (ROOT / "docs" / "claim-kinds.md").read_text()
    assert claimkinds.readme_block(full) == rk.full_table(), "run uv run python tools/readme_kinds.py --write"
    assert rk.readme_block((ROOT / "README.md").read_text()) == rk.table(), \
        "README claim-kinds table drifted: run uv run python tools/readme_kinds.py --write"
    outside_schemes = [name for name in claimkinds.KINDS if name not in claims.CLAIMS]
    assert sorted(rk.SOURCE) == sorted(outside_schemes)
    rows = rk.table().splitlines()[2:]
    assert len(rows) == len(claimkinds.KINDS)
    assert sum("none (gloss only)" in r for r in rows) == sum(not k["meaning"] for k in claimkinds.KINDS.values())
    # a kind whose every check is a float study never says "exact"
    for name in ("converges_order_p_l1", "converges_order_p_linf", "converges_to_riemann_solution"):
        assert rk.decided_by(name) == "float study only"
        assert {claims.GUARANTEE[c] for c, *_ in claims.CLAIMS[name][1]} == {claims.EMPIRICAL}
    assert rk.decided_by("consistent") == "exact Python"
    assert rk.decided_by("conservative") == "exact Python or float study"


def test_verdict_words_in_prose_are_the_printed_ones():
    flat = lambda p: " ".join(p.read_text().split())
    readme = flat(ROOT / "README.md")
    # the run prints NOT_REFUTED with one finding [UNKNOWN] (tests/test_enclosure_undecided.py)
    assert "Newtonian gravity is not refuted by the same check (the enclosure overlaps the observation)" in readme
    schemes = flat(ROOT / "docs" / "schemes.md")
    # FTCS: at the spec's dt/dx the study refutes too; the sentence is scoped to the dt/dx where it does not
    assert ("At dt/dx = 1/2, T = 1/4 the same study prints order 1.00 and `NOT_REFUTED`; at those parameters only "
            "the exact von Neumann checks (`REFUTED`) show the instability") in schemes
    for page in PAGES:
        text = flat(page)
        if page.name != "FAULTS.md":            # FAULTS.md quotes the earlier wordings it records
            assert "passes the same check" not in text, page.name
            assert "only the exact check sees the instability" not in text, page.name
            assert "a reading a person chose" not in text and "checked by review" not in text, page.name


def test_ftcs_study_verdicts_at_both_step_ratios():
    """What the scoped FTCS sentence rests on: REFUTED_EMPIRICALLY at the spec's dt/dx = 4/5, T = 1/2; NOT_REFUTED at
    dt/dx = 1/2, T = 1/4; the exact von Neumann checks REFUTED at both."""
    from physverify import schemes
    spec = schemes.load(ROOT / "schemes" / "broken-advection-ftcs.json")
    assert (spec["test"]["lam"], spec["test"]["T"]) == (0.8, 0.5)
    for lam, T, study in ((0.8, 0.5, "REFUTED_EMPIRICALLY"), (0.5, 0.25, "NOT_REFUTED")):
        spec["test"] = {**spec["test"], "lam": lam, "T": T}
        verdicts = {v["claim"]: v["verdict"] for v in schemes.check(spec)["claims"]}
        assert verdicts["converges_order_p"] == study, (lam, T)
        assert verdicts["von_neumann_stable_under_cfl"] == verdicts["stable_for_small_cfl"] == "REFUTED"
