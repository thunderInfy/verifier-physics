"""README.md and docs/: every relative link resolves, the front page stays a front page, its generated claim-kinds
table is the registry's, and two sentences whose earlier wording did not match what the tool prints. Fast: no Lean."""
import re
from pathlib import Path

from physverify import all_n, claimkinds, claimkinds_readme as rk
from physverify.schemes import claims

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
EXPECTED_DOCS = {"FAULTS.md", "benchmarks.md", "claim-kinds.md", "class-theorems.md", "derivations.md",
                 "lean-certificates.md", "limiters.md", "reconstruction.md", "reconstruction-spec-format.md", "schemes.md", "spec-format.md", "systems.md", "theories.md",
                 "variational.md", "TRUST.md", "ALL_N_LAYER.md", "dev-rerun-wrong-fields.md",
                 "kind-exclusions.md", "claim-kind-counts.md", "claims-necessity-sweep.md"}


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
    assert len((ROOT / "README.md").read_text().splitlines()) <= 277  # was 260; +1 all-n docs row, +4 generated all-n kind rows, +1 dev-rerun docs row, +1 kind-exclusions row, +1 claim-kind-counts row, +1 spec-generator trust row, +1 solver-link trust row, +1 convergence-report trust row, +1 claims-necessity-sweep row, +1 Lagrangian-to-code command row, +1 Euler positivity kind row, +1 line on the Euler equations in Known limits, +1 Maxwell energy kind row, +1 line on the Maxwell equations in Known limits


def test_short_claim_kinds_table_is_generated():
    assert rk.README == ROOT / "README.md"
    assert rk.readme_block(rk.README.read_text()) == rk.table(), \
        "README claim-kinds table drifted: run uv run python -m physverify.claimkinds_readme --write"
    outside_schemes = [name for name in claimkinds.KINDS if name not in claims.CLAIMS and name not in all_n.ALL_N]
    assert sorted(rk.DECIDED_BY) == sorted(outside_schemes)
    # an all-n kind is decided as its one-step kind, then by the induction (physverify/all_n.py)
    for name, (one, *_) in all_n.ALL_N.items():
        assert rk.decided_by(name).startswith(f"as `{one}` ({rk.decided_by(one)}), then induction"), name
    rows = rk.table().splitlines()[2:]
    assert len(rows) == len(claimkinds.KINDS)
    assert sum("none (gloss only)" in r for r in rows) == sum(not k["meaning"] for k in claimkinds.KINDS.values())
    # a kind whose every check is a float study never says "exact"
    for name in ("converges_order_p_l1", "converges_order_p_linf", "converges_to_riemann_solution"):
        assert rk.decided_by(name) == "float study only"
        assert {claims.GUARANTEE[c] for c, *_ in claims.CLAIMS[name][1]} == {claims.EMPIRICAL}
    assert rk.decided_by("consistent") == "exact Python"
    assert rk.decided_by("conservative") == "exact Python"  # the shock-speed study no longer bears on it (2026-12-17)
    assert rk.decided_by("correct_shock_speed") == "exact Python or float study"


def test_short_table_write_is_clean_and_idempotent(tmp_path, monkeypatch):
    """`python -m physverify.claimkinds_readme --write`, on a copy of README.md: the committed file is already
    what it writes, and a second run changes nothing."""
    committed = rk.README.read_text()
    copy = tmp_path / "README.md"
    copy.write_text(committed)
    monkeypatch.setattr(rk, "README", copy)
    for _ in range(2):
        assert rk.main(["--write"]) == 0
        assert copy.read_text() == committed


def test_the_registry_file_holds_no_decided_by_table():
    """The column "Decided by" is hand-written for the kinds outside the schemes layer. It lives in
    physverify/claimkinds_readme.py, not in the registry file, whose sha256 benchmark/reading_layer_b.py records:
    correcting an entry of the column must not change that hash."""
    registry = (ROOT / "physverify" / "claimkinds.py").read_text()
    for word in ("DECIDED_BY", "decided_by", "Decided by", "claim-kinds-short", "README"):
        assert word not in registry, word
    assert not (ROOT / "tools" / "readme_kinds.py").exists()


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


def test_mutation_hole_counts_are_the_survivor_file_s():
    """The counts of blind spots typed in FAULTS.md, README.md and docs/benchmarks.md are those of
    benchmark/mutation/survivors_posthoc.json: holes found, closed (a `closed_since`) and open."""
    import json
    readings = json.loads((ROOT / "benchmark" / "mutation" / "survivors_posthoc.json").read_text()).values()
    holes = [r for r in readings if r["class"] == "hole"]
    closed = sum("closed_since" in r for r in holes)
    still_open = len(holes) - closed
    assert all(("closed_since" in r) != ("open_because" in r) for r in holes)
    flat = lambda name: " ".join((ROOT / name).read_text().split())
    assert (f"The ten listed here are among {len(holes)} holes found in the survivors; {closed} are closed, "
            f"{still_open} open") in flat("docs/FAULTS.md")
    assert f"and {len(holes)} blind spots of the tests, where no test noticed a broken checker; {closed} are closed" \
        in flat("README.md")
    assert f"They found {len(holes)} blind spots of the tests" in flat("docs/benchmarks.md")
    assert f"test noticed; {closed} closed since)" in flat("docs/benchmarks.md")
    # the ten of the list: the counts written in its bullets
    listed = flat("docs/FAULTS.md").split("## Blind spots of the tests")[1].split("Known open faults")[0]
    words = {"one": 1, "two": 2}
    assert sum(words[w] for w in re.findall(r"\b(one|two) (?:wrong|lost)\b", listed)) == 10


def _size_rows(text: str) -> dict:
    """{target: [functions, lines T, lines U]} of the rows of a Size table (a cell's note in brackets dropped)."""
    rows = {}
    for line in text.splitlines():
        if re.match(r"\| [a-z]+ \| \d", line):
            cells = [c.strip() for c in line.strip("|").split("|")]
            rows[cells[0]] = [int(c.split()[0].replace(",", "")) for c in cells[1:]]
    return rows


def test_the_trust_numbers_are_typed_once_and_counted_by_the_script():
    """The Size table of docs/TRUST.md is what tools/trust_count.py prints for the package as it is (every row,
    the sentence above the table, no function outside the table and none of the table missing from the code),
    and the three numbers of the README's sentence are its last row."""
    import subprocess
    import sys
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "trust_count.py"), str(ROOT)], capture_output=True,
                         text=True, check=True).stdout
    size = (ROOT / "docs" / "TRUST.md").read_text().split("\n## Size\n", 1)[1].split("\n## ", 1)[0]
    counted, written = _size_rows(out), _size_rows(size)
    assert list(counted) == ["kernel", "domain", "io", "utils", "services", "cli", "total"] and counted == written
    assert out.splitlines()[0] + "." in size.replace("\n", " ")
    assert "not in the table: 0 lines 0\n" in out and "in the table, not in the code: 0\n" in out
    functions, t, u = written["total"]
    percent = round(100 * t / (t + u))
    assert f"So {percent}% of the package is trusted today" in size
    kernel = next(line for line in out.splitlines() if line.startswith("kernel/ would hold"))
    assert kernel in size.replace("\n", " ")
    readme = (ROOT / "README.md").read_text()
    m = re.search(r"\(docs/TRUST\.md\): ([\d,]+) of ([\d,]+) code lines \((\d+)%\) are trusted today", readme)
    assert m and [int(x.replace(",", "")) for x in m.groups()] == [t, t + u, percent]
