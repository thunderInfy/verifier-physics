"""Stage 4 M7 step 1 (key listing): checks on benchmark/ec_s4/keys/KEYS.json and KEYS.md.

The clones are not needed: these tests read the committed outputs, and run the extractor's parsers on small
synthetic sources.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[1] / "benchmark" / "ec_s4" / "keys"
D = json.loads((DIR / "KEYS.json").read_text())
MD = (DIR / "KEYS.md").read_text()
IN_SYSTEMS = {"euler1d", "euler2d", "euler3d", "swe1d", "swe2d", "burgers", "advection"}


@pytest.fixture(scope="module")
def lk():
    sys.path.insert(0, str(DIR))
    try:
        import list_keys
    finally:
        sys.path.pop(0)
    return list_keys


def test_json_parses_and_ids_unique():
    keys = D["keys"]
    assert keys, "no keys"
    ids = [k["key_id"] for k in keys]
    assert len(ids) == len(set(ids))
    for k in keys:
        assert k["key_id"] == f"{k['repo']}:{k['path']}:{k['line']}"
        assert k["status"] in ("in", "out")
        assert k["phrase_class"] in ("EC", "ES-only", "energy->EC", "energy-unmapped")
        assert k["docstring"] and k["signature"]


def test_in_keys_are_in_the_m3_list(lk):
    for k in D["keys"]:
        if k["status"] == "in":
            assert k["system"] in IN_SYSTEMS, k["key_id"]
            assert k["phrase_class"] in ("EC", "energy->EC"), k["key_id"]
            assert not k["out_reasons"] and k["out_reason"] is None
        else:
            assert k["out_reasons"] and k["out_reason"] == k["out_reasons"][0]
            assert set(k["out_reasons"]) <= set(lk.OUT_ORDER)
            assert k["out_reasons"] == [r for r in lk.OUT_ORDER if r in k["out_reasons"]]


def test_json_counts_match_keys(lk):
    keys = D["keys"]
    c = D["counts"]
    assert c["keys"] == len(keys)
    assert c["in"] == sum(k["status"] == "in" for k in keys)
    assert c["out"] == sum(k["status"] == "out" for k in keys)
    by_reason = Counter(k["out_reason"] for k in keys if k["status"] == "out")
    assert c["out_by_reason"] == {r: by_reason.get(r, 0) for r in lk.OUT_ORDER}
    by_sys = Counter(k["system"] for k in keys if k["status"] == "in")
    assert c["in_by_system"] == {s: by_sys.get(s, 0) for s in lk.IN_SYSTEMS}
    assert c["swe_removed_bathymetry_or_nonconservative_pair"] == sum(
        1 for k in keys if k["system"].startswith("swe")
        and "nonconservative pair or bathymetry" in k["out_reasons"])
    assert c["attached_non_key_definitions"] == len(D["attached_non_key_definitions"])


def test_md_counts_match_json(lk):
    c = D["counts"]
    assert MD.startswith("# Stage 4 keys: M7 step 1: listing only; no body read; no verdict\n")
    assert f"Keys: **{c['keys']}** ({c['in']} in stage 4, {c['out']} out)." in MD
    assert f"| in | {c['in']} |" in MD
    for r in lk.OUT_ORDER:
        assert f"| out: {r} | {c['out_by_reason'][r]} |" in MD
    for s in lk.IN_SYSTEMS:
        assert f"| {s} | {c['in_by_system'][s]} |" in MD
    assert f"**{c['swe_removed_bathymetry_or_nonconservative_pair']}**." in MD
    rows = re.findall(r"^\| `([^`]+)` \| `[^`]*` \| .* \| (in|out) \| [^|]* \|$", MD, re.M)
    assert [r[0] for r in rows] == [k["key_id"] for k in D["keys"]]
    assert [r[1] for r in rows] == [k["status"] for k in D["keys"]]
    for tab in ("prose_hits", "attached_non_key_hits", "citation_hits"):
        tot = Counter()
        for row in D[tab].values():
            tot.update(row)
        total_row = "| **total** | " + " | ".join(str(tot[x]) for x in D["count_classes"]) + \
            f" | {sum(tot.values())} |"
        assert total_row in MD, tab
    assert MD == lk.render_md(D)


def _julia_signature_stops(sig: str) -> bool:
    """True if a Julia signature ends at its argument list (or a where/return-type tail, or is a stub)."""
    s = sig.strip()
    if re.fullmatch(r"(?:@\w+\s+)*function\s+[\w!.]+\s+end", s):
        return True
    lines = s.split("\n")
    depth = 0
    for i, line in enumerate(lines):
        depth += sum(line.count(ch) for ch in "([{") - sum(line.count(ch) for ch in ")]}")
        last = i == len(lines) - 1
        if not last and depth == 0 and not re.search(r"(?:,|\bwhere|::)\s*$", line):
            return False  # a further line follows a complete signature
    if depth != 0:
        return False
    return bool(re.search(r"\)\s*(?:where\b.*|::\s*[\w.{}, ]+)?$", lines[-1]))


def test_no_signature_runs_into_a_body():
    for k in D["keys"]:
        sig = k["signature"]
        assert not re.search(r"\n\s*(?:end|return|if|for|while|local|let|begin)\b", sig), k["key_id"]
        if k["language"] == "julia":
            assert _julia_signature_stops(sig), k["key_id"]
            assert not re.search(r"\)\s*=(?!=)", sig), k["key_id"]  # no right-hand side of a short form
        elif k["language"] == "fortran":
            lines = sig.split("\n")
            assert all(l.rstrip().endswith("&") for l in lines[:-1]), k["key_id"]
            assert lines[-1].rstrip().endswith(")"), k["key_id"]


def test_repos_checked_and_recorded(lk):
    assert len(D["repos"]) == 26
    for repo, e in D["repos"].items():
        assert lk.REPOS[repo] == e["record_commit"]
        if e["status"] == "SCANNED":
            assert e["clone_head"] == e["record_commit"]
    assert D["repos_skipped"] == sorted(r for r, e in D["repos"].items() if e["status"] != "SCANNED")
    assert dict(lk.parse_repos()) == lk.REPOS


# ---------------------------------------------------------------- the parsers on synthetic sources

SRC = '''\
"""
    flux_x(u_ll, u_rr, orientation_or_normal_direction, equations::CompressibleEulerEquations2D)

Entropy conserving and kinetic energy preserving two-point flux by
- Someone (2013)
  An Entropy Stable Scheme
  [DOI: 10.1/x](https://doi.org/10.1/x)
"""
@inline function flux_x(u_ll, u_rr, orientation::Integer,
                        equations::CompressibleEulerEquations2D)
    BODY_LINE_ONE = 1
    return BODY_LINE_ONE
end

@inline function flux_x(u_ll, u_rr, normal_direction::AbstractVector,
                        equations::CompressibleEulerEquations2D)
    BODY_LINE_TWO = 2
end

"""
    flux_y(u_ll, u_rr, orientation, equations::LinearScalarAdvectionEquation1D)

Kinetic energy preserving flux, see
- Other (2020) Entropy Stable things
"""
flux_y(u_ll, u_rr, orientation::Integer, equations::LinearScalarAdvectionEquation1D) = BODY_RHS * u_ll

"""
    flux_z(u_ll, u_rr, orientation, equations::ShallowWaterEquations1D)

Energy conservative flux for the shallow water equations with bottom topography.
"""
flux_z(u_ll, u_rr, orientation::Integer, equations::ShallowWaterEquations1D) = BODY_RHS
'''


def _keys_from(lk, src: str) -> list[dict]:
    units, covered, lines = lk.scan_file(src, "julia")
    index = lk.julia_method_index(lines)
    out = []
    for u in units:
        k = lk.make_key("o/r", "f.jl", u, u, named=False)
        if k:
            out.append(k)
        for hs in lk.doc_header_sigs(u["doc"]):
            name, params = lk.split_params(hs)
            for m in index:
                if m["name"] == name and m["line"] != u["line"] and \
                        lk.equations_type(m["params"]) == lk.equations_type(params):
                    mu = {"line": m["line"], "name": name, "signature": m["signature"], "params": m["params"],
                          "form": "function", "lang": "julia"}
                    nk = lk.make_key("o/r", "f.jl", mu, u, named=True)
                    if nk:
                        out.append(nk)
    return out


def test_parser_emits_no_body(lk):
    keys = _keys_from(lk, SRC)
    blob = json.dumps(keys)
    assert "BODY_" not in blob
    names = [(k["name"], k["direction"]) for k in keys]
    assert ("flux_x", "integer orientation") in names and ("flux_x", "normal vector") in names
    for k in keys:
        assert _julia_signature_stops(k["signature"])


def test_parser_rules(lk):
    keys = {(k["name"], k["line"]): k for k in _keys_from(lk, SRC)}
    x = keys[("flux_x", 9)]
    assert x["status"] == "in" and x["system"] == "euler2d" and x["phrase_class"] == "EC"
    assert "kinetic energy preserving" in x["phrases"]
    assert "Entropy Stable" in x["citation_phrases"] and "Entropy Stable" not in x["phrases"]
    # flux_y: KEP in its text and ES only inside a citation -> no key
    assert not any(n == "flux_y" for n, _ in keys)
    z = [k for (n, _), k in keys.items() if n == "flux_z"][0]
    assert z["phrase_class"] == "energy->EC" and z["system"] == "swe1d"
    assert z["status"] == "out" and z["out_reason"] == "nonconservative pair or bathymetry"
    assert z["signature"].endswith("equations::ShallowWaterEquations1D)")


def test_citation_mask(lk):
    doc = ["Entropy conserving flux by", "- A. Author (2019)", "  An entropy stable title", "",
           "Reference: B. Author, entropy stable", "more title", "", "Plain entropy stable text."]
    assert lk.citation_mask(doc) == [False, True, True, False, True, True, False, False]
