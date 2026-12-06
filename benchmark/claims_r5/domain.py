"""Round 5 domain rule (benchmark/ARTIFACT_PREREG.md s15, 15.A5, 15.B2; ANSWERS Q5, Q17, Q18).

IN DOMAIN: method_class in {explicit_rk, low_storage_rk}, function non-null, and a probed language (Julia, Python).
Everything else is OUT OF DOMAIN with a reason code from REASON_CODES. Decided from the docs' method_class only,
before any probe; a probe-side finding never reclassifies (15.B2).

Language comes from the repository's class in benchmark/claims_r5/REPOS.md: 'in-scope' (it has Python/Julia step-map
candidates) -> probed; 'compiled-only' -> compiled, OUT OF DOMAIN for all of round 5 unless `spike_lines` names the
repository with a dated line (Q18: a compiled-spike certification brings in only that map's repository). The default
is no spike line.
"""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "stepmap"))

import report_r4  # noqa: E402  (wilson_of: round 4's Wilson code)
from resolve import METHOD_CLASS_DISAGREE  # noqa: E402

REPOS_MD = os.path.join(HERE, "REPOS.md")
IN_DOMAIN, OUT_OF_DOMAIN = "IN DOMAIN", "OUT OF DOMAIN"
REASON_CODES = ("implicit", "imex_implicit_part", "multistep", "compiled", "no_function_named", "other")
EXPLICIT_CLASSES = ("explicit_rk", "low_storage_rk")
IN_SCOPE, COMPILED_ONLY = "in-scope", "compiled-only"


def repo_classes(path=REPOS_MD):
    """{repository: 'in-scope' | 'compiled-only'} from the REPOS.md table (read, never edited)."""
    out = {}
    for line in open(path, encoding="utf-8"):
        if re.match(r"^\| \d+ \|", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            out[cells[1]] = cells[6]
    return out


def probed(repo, repo_class, spike_lines=None):
    """True iff claims of this repository are in a probed language. spike_lines: {repository: dated line} (Q18)."""
    if repo_class == IN_SCOPE:
        return True
    if repo_class == COMPILED_ONLY:
        return bool((spike_lines or {}).get(repo))
    raise ValueError(f"unknown repository class {repo_class!r} for {repo}")


@dataclass(frozen=True)
class Domain:
    status: str                 # IN_DOMAIN / OUT_OF_DOMAIN
    reason: str | None          # the reported code (the first applicable one in REASON_CODES order)
    reasons: tuple[str, ...]    # every applicable code
    text: str | None            # METHOD_CLASS_DISAGREE where it applies


def classify(rc, repo_class, spike_lines=None) -> Domain:
    """IN / OUT OF DOMAIN of one resolved claim (resolve.ResolvedClaim).
    S15-OPEN: 15.A5 gives one reason code per claim but several can apply (an implicit method in a compiled-only
    repository with no function named). We report every applicable code and count the claim once, under the first
    applicable code in the order 15.A5 lists them (implicit, imex_implicit_part, multistep, compiled,
    no_function_named, other), except that a method_class disagreement is always reported as 'other: writers
    disagree on method_class' (Q5 names that reason).
    S15-OPEN: language is per repository (REPOS.md class), not per function: a claim in an 'in-scope' repository whose
    function is compiled code is still in a probed language here."""
    codes = []
    mc = rc.method_class
    if mc == "implicit":
        codes.append("implicit")
    elif mc == "imex":
        codes.append("imex_implicit_part")
    elif mc == "multistep":
        codes.append("multistep")
    if not probed(rc.repo, repo_class, spike_lines):
        codes.append("compiled")
    if rc.function is None:
        codes.append("no_function_named")
    if mc == "other":
        codes.append("other")
    if not codes:
        assert mc in EXPLICIT_CLASSES
        return Domain(IN_DOMAIN, None, (), None)
    codes.sort(key=REASON_CODES.index)
    disagree = mc == "other" and rc.method_class_reason == METHOD_CLASS_DISAGREE
    # Q5 names the reason of a method_class disagreement explicitly, so it is the reported one even when another code
    # also applies (the others stay in `reasons`).
    primary = "other" if disagree else codes[0]
    # s15 CLARIFICATION: a claim with function and scheme both null is OUT OF DOMAIN 'no_function_named' (named
    # there for this case, so it is the reported code even when another code also applies; all stay in `reasons`).
    if rc.function is None and rc.scheme is None:
        primary = "no_function_named"
    return Domain(OUT_OF_DOMAIN, primary, tuple(codes), METHOD_CLASS_DISAGREE if disagree else None)


def in_stage_b(rc, dom: Domain) -> bool:
    """Stage B population (15.A5): in-domain claims with order non-null (list-filled orders included, labelled)."""
    return dom.status == IN_DOMAIN and rc.order is not None


def q17_figure(claims, repo_class, spike_lines=None):
    """ANSWERS Q17, the stage A figure: claims with a non-null function in a probed language / all claims, with n and
    Wilson 95% (report_r4.wilson_of). S15-OPEN: the denominator is the resolved claims of the repository."""
    k = sum(1 for c in claims if c.function is not None and probed(c.repo, repo_class, spike_lines))
    return report_r4.wilson_of(k, len(claims))
