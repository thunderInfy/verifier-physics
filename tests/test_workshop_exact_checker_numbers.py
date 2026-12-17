"""The workshop paper papers/workshop-exact-checker (SCLIT 2027: acmart sigconf, 6 pages in all) and its public
supplement papers/workshop-exact-checker-supplement print no number typed by hand.

Each directory's numbers.tex holds only \\pnset lines copied byte for byte from the long manuscript's numbers.tex (same
key, value and source), one for every key its .tex files print with \\rn or \\rv, and nothing else; the generated
inputs the paper copies from the long manuscript, and the inputs the supplement copies from the paper's directory, are
unchanged copies. sync_numbers.py regenerates all of them. Also checked here: the caveats the paper must keep, the
one definition of the supplement's commit, and the Lean record behind the paper's statement of what Lean proves of
Rusanov's scheme.
"""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import pytest
from conftest import scheme_rows

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "papers" / "workshop-exact-checker"
SUPPLEMENT = ROOT / "papers" / "workshop-exact-checker-supplement"
DIRS = pytest.mark.parametrize("directory", [PAPER, SUPPLEMENT], ids=["paper", "supplement"])


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sync():
    return _load("workshop_sync_numbers", PAPER / "sync_numbers.py")


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def _flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


@DIRS
def test_every_line_is_a_pnset_line_of_the_long_paper(directory):
    long_lines = set(_sync().long_lines().values())   # the long paper's, at the pinned commit if frozen
    ours = _lines(directory / "numbers.tex")
    assert ours, "numbers.tex is empty"
    for line in ours:
        assert line.startswith("\\pnset{"), f"not a \\pnset line: {line!r}"
        assert line in long_lines, f"differs from the long paper's numbers.tex: {line!r}"


@DIRS
def test_every_used_key_is_set_and_no_other(directory):
    sync = _sync()
    used = sync.used_keys(directory)
    assert used, "main.tex prints no generated number"
    keys = [re.match(r"\\pnset\{([^}]+)\}", line).group(1) for line in _lines(directory / "numbers.tex")]
    assert len(keys) == len(set(keys)), "a key is set twice"
    missing = sorted(used - set(keys))
    assert not missing, f"keys used but not in numbers.tex: {missing}"
    unused = sorted(set(keys) - used)
    assert not unused, f"keys in numbers.tex that no .tex file uses: {unused}"


def test_numbers_and_copied_inputs_are_what_sync_numbers_writes():
    sync = _sync()
    files = sync.expected()
    assert SUPPLEMENT / "rusanov_prop.tex" in files and SUPPLEMENT / "numbers.tex" in files
    for path, text in files.items():
        assert path.read_text(encoding="utf-8") == text, f"{path} is out of date: run sync_numbers.py"


@DIRS
def test_no_number_is_typed_into_a_macro_by_hand(directory):
    # \rn and \rv take a key; a literal value in their place would bypass numbers.tex.
    text = (directory / "main.tex").read_text(encoding="utf-8").split("\\begin{document}", 1)[1]
    for key in re.findall(r"\\r[nv]\{([^}]*)\}", text):
        assert re.fullmatch(r"[a-z][A-Za-z0-9.]*", key), f"not a key: {key!r}"   # e.g. p1.full.cons.orig.V


def test_the_paper_is_acmart_sigconf_without_acm_reference_block():
    tex = (PAPER / "main.tex").read_text(encoding="utf-8")
    assert tex.startswith("\\documentclass[sigconf]{acmart}")
    for line in ("\\settopmatter{printacmref=false}", "\\setcopyright{none}",
                 "\\renewcommand\\footnotetextcopyrightpermission[1]{}", "\\bibliographystyle{ACM-Reference-Format}"):
        assert line in tex, line
    assert tex.count("\\author{") == 1 and "Author names to be added" in tex
    assert "\\appendix" not in tex and "\\AIuse" not in tex and "cknowledg" not in tex


def test_the_supplement_commit_is_defined_once_and_cited():
    tex, bib = (PAPER / "main.tex").read_text(encoding="utf-8"), (PAPER / "refs.bib").read_text(encoding="utf-8")
    assert len(re.findall(r"\\newcommand\{\\artifactcommit\}", tex)) == 1
    assert "\\artifactcommit" not in (SUPPLEMENT / "main.tex").read_text(encoding="utf-8")
    entry = bib[bib.index("@misc{supplement,"):].split("\n}\n", 1)[0]
    for said in ("https://github.com/thunderInfy/verifier-physics", "papers/workshop-exact-checker-supplement/",
                 "commit \\artifactcommit"):
        assert said in entry, said
    assert "\\cite{supplement}" in tex


def test_the_published_claims_section_is_in_the_paper_and_the_supplement():
    """Section 4.5 is published_slot.tex, input once before Section 5; its numbers come from published_numbers.tex,
    which the supplement holds as a copy (Section H)."""
    tex = (PAPER / "main.tex").read_text(encoding="utf-8")
    assert "% SLOT" not in tex
    assert tex.count("\\input{published_slot}") == 1 and "\\input{published_numbers.tex}" in tex
    assert tex.index("\\input{published_slot}") < tex.index("\\section{What failed, and the limits}")
    assert "\\label{sec:published}" in (PAPER / "published_slot.tex").read_text(encoding="utf-8")
    supp = (SUPPLEMENT / "main.tex").read_text(encoding="utf-8")
    assert "\\input{published_numbers.tex}" in supp and "\\label{app:published}" in supp
    assert SUPPLEMENT / "published_numbers.tex" in _sync().expected()


def test_the_caveats_that_must_stay_in_the_paper():
    paper = _flat(PAPER / "main.tex")
    for said in (
            # Lean proves monotonicity in the componentwise order at c = 1/3 (u7_monotone3); what stays by hand is named
            "\\code{u7\\_monotone3}: $H$ is monotone on $B_{\\lambda,1/3}$ in the componentwise order",
            "so Lean, not Python, checks the derivatives used",
            "\\emph{By hand only:} $c < 1/3$ (a smaller box) and the scaling in part~(ii)",
            # the differential test checks only a stated sentence's logic
            "The test checks only a stated sentence's logic",
            # the formal readings: no independent specialist review (no sentence about who or what wrote them)
            "each claim kind's formal reading (no independent specialist has reviewed the readings)",
            # the statement writer writes H's formula: a writer error makes Lean prove the wrong H
            "a writer error would make Lean prove a statement about the wrong $H$",
            # the empty-domain check on lam (schemes.empty_domain), and the two gaps after it, closed: a stated_identity
            # domain decided in Q (2387d424) and a nu range for a non-linear flux (ee4debb8); what is left is UNKNOWN
            "decides exactly (interval arithmetic in $\\mathbb{Q}$) whether the restrictions on $\\lambda$ a \\V{} rests "
            "on have a common point", "a \\code{stated\\_identity} whose domain contradicts itself is now "
            "\\textsf{MALFORMED} (decided exactly in $\\mathbb{Q}$ for affine conditions, else \\U;",
            "a $\\nu$ range for a non-linear flux, reachable only as SSP at CFL $0$ ($\\lambda = 0$), is read exactly "
            "there and gives \\U{} elsewhere (\\code{ee4debb8})",
            # the Julia reader is outside this paper; its J0b caveat (coverage, not power) lives in Supplement F since
            # review round 2 cut the paragraph (test_cut_caveats_survive_in_the_supplement checks it there)
            "Faults (8)--(12) are in a prototype reader of Julia source outside this paper (\\supp{F})",
            # the lecture-notes sentence: Section 3 points to Section 4.5, which reads it under (4.10), our reading
            "We found no source that states this constant for the local-speed flux. That search (December 2026) was "
            "narrow: the lecture notes \\cite{mishranotes2023} assert that the Rusanov scheme is monotone, without a "
            "constant (Section~\\ref{sec:published} reads that sentence; p.~51 lists the scheme among those monotone "
            "``under a CFL condition like (4.10)'', and ``like'' need not commit them to the $1/2$ of (4.10)). Our search "
            "for the constant did not cover textbooks."):
        assert said in paper, said
    # no sentence about sessions, models or how the text was written
    for gone in ("session", "model family", "Automated", "A gap remains", "still gets \\V"):
        assert gone not in paper, gone
    assert "checked mechanically nowhere" not in paper
    assert "NodePy computes SSP coefficients" not in paper
    # the assurance counts are the pinned run's, named as such, and not the main store's
    assert "Table~\\ref{tab:assure} counts the verdicts of the pinned run" in paper
    assert "\\rv{p1.assure.total}" in paper and "not the long paper's main-store counts" in paper


def test_cut_caveats_survive_in_the_supplement():
    supp = _flat(SUPPLEMENT / "main.tex")
    for said in ("a rebound index name", "a method Julia would not dispatch to", "(8)--(12)~Five faults of one shape",
                 "all \\rn{ecj0b.rtwos.ec} of these yes cases are labelled EC, so the run measures J0b's coverage, not "
                 "its power to refuse a false yes", "\\RusanovProof", "\\input{p1_eval_table.tex}",
                 "\\input{assurance_by_kind.tex}", "\\emph{Not in Lean}:", "tested less than the checks"):
        assert said in supp, said
    proof = (PAPER / "proofs" / "rusanov_prop.tex").read_text(encoding="utf-8")
    assert "\\newcommand{\\RusanovProof}{%\n\\RusanovLemma" in proof    # the paper prints the Lemma; the proof starts with it


def test_what_the_paper_says_lean_proves_of_rusanov_is_on_record():
    """Section 3: for schemes/burgers-rusanov.json at c = 1/3, one theorem per cell of the check (rusanov.third.cells)
    plus one whole-domain theorem over every lam > 0, accepted by Lean on the record; the statement fixes c = 1/3 and
    states the cover, H = P_k and the partials, and nothing about H being non-decreasing."""
    S = _load("sign_cover_ws", ROOT / "tools" / "sign_cover.py")
    _, store = S.main_store()
    uid = "schemes/burgers-rusanov.json"
    units = S.cell_units(store)
    spec, r = S._checked(S.unit_specs({uid})[uid])
    assert spec["claims"]["monotone_cfl"] == "1/3"
    items = S.whole_obligation(spec, r, f"u{units.index(uid)}")
    cells = re.search(r"\\pnset\{rusanov\.third\.cells\}\{(\d+)\}", (PAPER / "numbers.tex").read_text()).group(1)
    assert len(items) == int(cells) + 1
    rec = json.loads(S.RESULTS.read_text())["theorems"][S.sha(S.source(items))]
    assert rec["unit"] == uid and rec["status"] == "accepted" and rec["theorems"] == len(items)
    whole = items[-1][1]
    assert whole.startswith("∀ lam um1 u0 up1 : ℝ, 0 < lam → ") and whole.count(" ∨ (") == int(cells) - 1
    assert whole.count("((1 : ℝ) / 3)") == 6 and "Monotone" not in whole


def test_the_nu_range_recount_in_supplement_f_is_the_committed_record():
    """Supplement F's before/after count of the nu-range fix (227 specs, 471 VERIFIED rows, none moved) is the
    record tools/nu_range_recount.py wrote, and the record's totals agree with its own rows."""
    rec = json.loads((ROOT / "benchmark" / "nu_range_recount.json").read_text(encoding="utf-8"))
    t = rec["totals"]
    assert (rec["before"][:8], rec["after"][:8]) == ("f92a6eef", "ee4debb8")
    assert len(rec["rows"]) == t["specs"] and len(rec["spec_files"]) == t["spec files"]
    assert t["VERIFIED rows before"] == sum(s == "VERIFIED" for r in rec["rows"] for _, s in r["before"])
    assert t["VERIFIED rows after"] == sum(s == "VERIFIED" for r in rec["rows"] for _, s in r["after"])
    assert t["rows changed"] == len(rec["changed"]) == 0 == len(rec["claims_changed"])
    assert all(r["before"] == r["after"] for r in rec["rows"])
    supp = _flat(SUPPLEMENT / "main.tex")
    said = (f"Run before and after on {t['specs']} committed specs, none of the {t['VERIFIED rows before']} \\V{{}} "
            "rows moved (no committed spec has SSP at CFL $0$; record \\code{benchmark/\\allowbreak{}nu\\_range\\_recount.json}, "
            "from \\code{tools/\\allowbreak{}nu\\_range\\_recount.py})")
    assert said in supp


def _divides_by_lam(e) -> bool:
    """True if the expression has a quotient whose denominator contains lam."""
    from physverify.expr import variables
    return (e.kind == "div" and "lam" in variables(e.args[1])) or any(_divides_by_lam(a) for a in e.args)


WORDS = {3: "Three", 4: "Four", 8: "Eight", 10: "ten", 11: "eleven"}


def test_the_whole_statement_domain_census_in_supplement_d():
    """Supplement D's census of the positivity and TVD verdicts at "Lean, whole statement" in the pinned run, and the
    paper's sentence on it: how many there are, which claim a range below 0 (the Lax-Friedrichs ones, where Lean's
    0 < lam covers only the half where nu = a*lam has the sign of a), which have a flux or update that divides by lam
    (where the exact decision at nu = 0 is about the update's continuous extension, not the identity) and which omit
    only nu = 0. The statement writers are read as they are now; the census itself was also made at the run's commit."""
    from fractions import Fraction
    from physverify.schemes import checks, lean_cert
    from physverify.schemes import poly as P
    S = _load("sign_cover_census", ROOT / "tools" / "sign_cover.py")
    store = S.main_store(S._paper_numbers().PAPER_STORE)[1]
    rows = [(uid, v.get("kind") or v["claim"]) for uid, rec in store["specs"].items() for v in rec.get("claims", [])
            if (v.get("kind") or v["claim"]) in ("positive_under_cfl", "tvd_under_cfl")
            and S.level(v, False) == "Lean, whole statement"]
    specs = S.unit_specs({uid for uid, _ in rows})
    assert set(specs) == {uid for uid, _ in rows}
    below, divides, only_zero = [], [], []
    for uid, kind in rows:
        spec = specs[uid]
        key = "positive_cfl" if kind == "positive_under_cfl" else "tvd_cfl"
        lo, hi = (Fraction(x) for x in spec["claims"][key])
        a = Fraction(spec["params"]["a"])
        head = (lean_cert.positivity_statement(spec, lean_cert.layout(spec))[0] if kind == "positive_under_cfl"
                else lean_cert._tvd_head(spec))
        assert head.startswith("∀ lam : ℝ, 0 < lam → "), (uid, head[:80])
        F = checks.numerical_flux(spec)
        if _divides_by_lam(F if F is not None else checks.update(spec)):
            divides.append((uid, kind))
            H0 = P.subst(P.from_expr(checks.update(spec)), {"lam": P.const(0)})
            assert H0 != P.var("u0"), uid          # the continuous extension at nu = 0 is not the identity
        if lo < 0:
            assert kind == "positive_under_cfl" and "lax-friedrichs" in uid and (lo, hi) == (-1, 1) and a != 0
            below.append((uid, kind))
        else:
            assert lo == 0 < hi
            only_zero.append((uid, kind))
    assert (len(rows), sum(k == "positive_under_cfl" for _, k in rows), len({u for u, _ in rows})) == (11, 8, 10)
    assert (len(below), len(divides), len({u for u, _ in divides}), len(only_zero)) == (3, 4, 3, 8)
    assert {Fraction(specs[u]["params"]["a"]) for u, _ in below} == {1, Fraction(-1, 2)}
    assert sum(not _divides_by_lam(checks.numerical_flux(specs[u]) or checks.update(specs[u]))
               for u, _ in only_zero) == 6
    supp, paper = _flat(SUPPLEMENT / "main.tex"), _flat(PAPER / "main.tex")
    for said in (f"at this level: {WORDS[11]}, {WORDS[8].lower()}", f"on {WORDS[10]} units",
                 f"{WORDS[8]} verdicts claim $[0, \\nu_{{\\max}}]$, and Lean omits only $\\nu = 0$",
                 "For the six of them whose flux or update does not divide by $\\lambda$",
                 f"{WORDS[3]} Lax--Friedrichs positivity verdicts claim $\\nu \\in [-1, 1]$",
                 f"{WORDS[4]} of the {WORDS[11]} verdicts, on {WORDS[3].lower()} units, have a flux that divides by",
                 "For the six other kinds at this level", "\\code{DOMAIN\\_\\allowbreak{}CENSUS}",
                 "\\rn{p1.assure.wholestatement.match}", "\\rn{p1.assure.wholestatement.unchecked} unchecked",
                 "\\rn{p1.assure.wholestatement.lamonly} of them only if"):
        assert said in supp, said
    assert "We have not audited each translation" not in supp
    assert "We have not checked the domains of the other kinds" not in supp
    kinds = {k for k, _ in S.DOMAIN_CENSUS} - {"positive_under_cfl", "tvd_under_cfl", "tvd_monotone_class"}
    assert len(kinds) == 6 and all(f"\\code{{{k}}}".replace("_", "\\_\\allowbreak{}") in supp for k in kinds), kinds
    assert (f"the {WORDS[3].lower()} Lax--Friedrichs positivity verdicts claim $\\nu \\in [-1, 1]$, and Lean covers "
            "only the half where $\\nu = a\\lambda$ has the sign of $a$") in paper
    assert "the decision at $\\nu = 0$ is about the update's continuous extension" in paper


def test_build_checks_six_pages_and_the_slot():
    sh = (PAPER / "build.sh").read_text(encoding="utf-8")
    assert "pages > 6" in sh and "MIN_FREE" in sh and "/tmp/" in sh and "sync_numbers.py --check" in sh


REJUDGE = ROOT / "research" / "next-paper" / "p1-rejudge"
TARGET = ROOT / "research" / "next-paper" / "independent-target"


def test_the_rejudge_sentence_is_the_join_record():
    """Section 4.3's rejudge sentence types its counts (no numbers.tex key holds them); each is the record's: the 161
    pinned VERIFIED all VERIFIED again on unchanged inputs, no verdict of the 278 moved, 144 VERIFIED with no Lean
    answer, the other 17 on Lean files identical to the pin's, no pinned spec with a swept emptying value, and 3
    VERIFIED of selects_entropy_solution_semidiscrete, all on the flux u^2/2."""
    j = json.loads((REJUDGE / "out" / "join.json").read_text(encoding="utf-8"))
    assert j["head"].startswith("db1a91b9") and j["claims_pinned"] == j["claims_joined"]
    v = j["verified_pinned"]
    assert v == j["verified_joined"] == j["verified_survived_input_unchanged"] == j["table_verified"]["survived"]
    assert all(a.split(" -> ")[0] == a.split(" -> ")[1] for a in j["all_verdicts_transition"])
    assert sum(j["all_verdicts_transition"].values()) == j["claims_pinned"]
    nolean = j["verified_still_verified_with_no_lean"]
    total = re.search(r"\\pnset\{p1\.assure\.total\}\{(\d+)\}", (PAPER / "numbers.tex").read_text()).group(1)
    assert int(total) == j["claims_pinned"]
    scan = json.loads((REJUDGE / "out" / "sweep_scan.json").read_text(encoding="utf-8"))
    assert "0 of the 107 pinned specs carry an emptying value" in (REJUDGE / "README.md").read_text(encoding="utf-8")
    assert scan, "sweep scan record missing"
    semi = [r for r in j["rows"] if r["claim_kind"] == "selects_entropy_solution_semidiscrete"
            and r["pinned"]["verdict"] == "VERIFIED"]
    assert semi and all(r["head"]["verdict"] == "VERIFIED" for r in semi)
    rows = dict(scheme_rows())          # a replaced Burgers row id names its generated file
    for r in semi:
        spec = json.loads(rows.get(r["spec_path"], ROOT / r["spec_path"]).read_text(encoding="utf-8"))
        assert spec["pde"]["flux"].replace(" ", "") == "u^2/2", r["spec_path"]
    paper = _flat(PAPER / "main.tex")
    said = (f"all {v} \\V{{}} of the pinned run are \\V{{}} again on byte-identical inputs, and none of the "
            f"\\rn{{p1.assure.total}} verdicts changed; {nolean} of the {v} are reached by the Python judge alone, the "
            f"other {v - nolean} rest on Lean files identical to the pinned ones; no pinned input is one of the sweep's "
            f"vacuous inputs, and {len(semi)} \\V{{}} (one claim kind) rest on a convexity premise the checker does not "
            "yet check, which holds for their flux $u^2/2$.")
    assert said in paper
    assert "Lean answered from recorded measurements, not re-run" in paper and "all 161 are correct" not in paper


def test_the_independent_target_sentence_is_the_record():
    """Section 3's sentence on the clean-room target: the audit's three calls (two reads, one write) touch nothing
    outside /work and no network; the bridge's main proof is 9 lines; the run and the equivalence were accepted with
    the standard axioms; the clean target is Iff.rfl-equal to the first one, which the bridge proves (Supplement B says
    the chain is two checks)."""
    audit = (TARGET / "clean" / "audit.txt").read_text(encoding="utf-8")
    assert audit.startswith("Clean-room audit for w1369: 3 tool calls; 0 touch a path outside /work, 0 use the network")
    calls = re.findall(r"^\s+\d+\. Bash: (.*)$", audit, re.M)
    assert [c.split()[:2] for c in calls] == [["cat", "INSTRUCTIONS.md"], ["cat", "paper.tex"], ["cat", ">"]]
    lean = (TARGET / "RusanovFlagship.lean").read_text(encoding="utf-8")
    proof = lean.split("theorem flagship_independent : IndependentTarget.target := by\n", 1)[1]
    proof = proof.split("\n\n", 1)[0].splitlines()
    assert len(proof) == 9 and "Real.sqrt_sq_eq_abs" in proof[6] and proof[-1].rstrip().endswith("ring")
    assert "'flagship_independent' depends on axioms: [propext, Classical.choice, Quot.sound]" in (
        TARGET / "run.log").read_text(encoding="utf-8")
    assert "theorem clean_iff_first : CleanTarget.target ↔ IndependentTarget.target := Iff.rfl" in (
        TARGET / "clean" / "Equiv.lean").read_text(encoding="utf-8")
    manifest = json.loads((TARGET / "clean" / "manifest.json").read_text(encoding="utf-8"))
    assert "gpt-6.3-astra" in json.dumps(manifest)
    paper, supp = _flat(PAPER / "main.tex"), _flat(SUPPLEMENT / "main.tex")
    assert ("(its audited command log: two reads, one write, no network), wrote a Lean target for part~(i) "
            "independently") in paper
    assert "by a 9-line Lean proof (rewriting $\\sqrt{x^2}$ as $|x|$, then \\code{ring}), with the standard axioms only" in paper
    assert "definitionally" not in paper
    for said in ("\\code{Iff.rfl}", "The chain is two Lean checks", "sharpness, part~(ii), is not covered by it",
                 "a 9-line main proof"):
        assert said in supp, said


def test_the_refutation_recount_in_supplement_d():
    """Supplement D: the exact refutations of the pinned run are 57 of scheme units and 21 of variational and kernel
    units; of these 21, 19 are replayed in Lean (their certificate's meaning theorem) and 2 not; the totals are the
    keys cexlean + cexpython."""
    store = json.loads((ROOT / "papers" / "scheme-claims" / "lean_measured_b2cafbe.json").read_text(encoding="utf-8"))
    refuted = [(u["kind"], c.get("guarantee") or "") for u in store["specs"].values() for c in u.get("claims", [])
               if c.get("verdict") == "REFUTED"]
    other = [g for k, g in refuted if k in ("variational", "kernels")]
    scheme = len(refuted) - len(other)
    replayed = sum(g.startswith("proven (Lean)") for g in other)
    keys = dict(re.findall(r"\\pnset\{(p1\.assure\.cex\w+)\}\{(\d+)\}",
                           (SUPPLEMENT / "numbers.tex").read_text(encoding="utf-8")))
    assert len(refuted) == int(keys["p1.assure.cexlean"]) + int(keys["p1.assure.cexpython"])
    supp = _flat(SUPPLEMENT / "main.tex")
    for said in (f"Of the {len(refuted)} exact refutations", f"{scheme} are of scheme units",
                 f"{len(other)} of variational and kernel units", f"All {scheme} scheme-unit refutations rest on a",
                 f"The other {len(other)} are decided by their own certificates",
                 f"{replayed} are replayed in Lean as the certificate's meaning theorem",
                 f"The {len(other) - replayed} not replayed", "were not re-classified"):
        assert said in supp, said
