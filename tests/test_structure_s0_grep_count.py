"""EXPLORATORY structure-preservation phrase count: the JSON parses and the .md totals match it.

Checks benchmark/structure_s0/exploratory/GREP_COUNT.{json,md} only; the count itself needs the clones
(not in the repo) and is not rerun here. One small lexer case runs on an inline string.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "benchmark" / "structure_s0" / "exploratory"


def _load():
    d = json.loads((DIR / "GREP_COUNT.json").read_text())
    md = (DIR / "GREP_COUNT.md").read_text()
    return d, md


def _md_table(md: str, heading: str) -> list[list[str]]:
    part = md.split(heading, 1)[1].split("\n## ", 1)[0]
    rows = [ln for ln in part.splitlines() if ln.startswith("|")]
    return [[c.strip() for c in r.strip("|").split("|")] for r in rows[2:]]


def test_json_is_exploratory_and_rows_match_totals():
    d, _ = _load()
    assert d["status"] == "EXPLORATORY"
    cols = d["hits_columns"]
    hits = [dict(zip(cols, r)) for r in d["hits_rows"]]
    t = d["totals"]
    assert len(hits) == t["hits"]
    code = [h for h in hits if h["section"] == "code"]
    assert len(code) == t["hits_code"]
    assert sum(h["section"] == "docs" for h in hits) == t["hits_docs"]
    assert sum(h["attached"] for h in code) == t["hits_code_attached"]
    c = Counter((h["repo"], h["pattern"]) for h in code)
    for repo, row in d["repo_x_pattern_code"].items():
        for p, n in row.items():
            assert c[(repo, p)] == n
    f = Counter((h["pattern"], h["family"]) for h in code)
    for p, row in d["pattern_x_family_code"].items():
        for fam, n in row.items():
            assert f[(p, fam)] == n
    for repo, e in d["repos"].items():
        if e["status"] == "SCANNED":
            assert e["clone_head"] == e["record_commit"]


def test_md_totals_match_json():
    d, md = _load()
    t = d["totals"]
    assert "EXPLORATORY" in md
    assert f"Totals: {t['hits']} hits, {t['hits_code']} in code ({t['hits_code_attached']} attached" in md
    rows = _md_table(md, "## Repository x pattern (code)")
    body = {r[0]: [int(x) for x in r[1:]] for r in rows}
    pats = list(d["totals"]["by_pattern_code"])
    for repo, row in d["repo_x_pattern_code"].items():
        assert body[repo] == [row[p] for p in pats] + [sum(row.values())]
    assert body["**total**"] == [t["by_pattern_code"][p] for p in pats] + [t["hits_code"]]
    fam_rows = {r[0]: r[1:] for r in _md_table(md, "## Pattern x code family (code)")}
    for p, row in d["pattern_x_family_code"].items():
        assert [int(x) for x in fam_rows[p][:len(row) + 2]] == list(row.values()) + [
            sum(row.values()), d["pattern_attached_code"][p]]
    assert int(fam_rows["**total**"][len(row)]) == t["hits_code"]
    top = _md_table(md, "## Top 20 hits attached")
    assert len(top) == len(d["top_attached"]) <= 20
    for r, h in zip(top, d["top_attached"]):
        assert r[2] == f"`{h['path']}:{h['line']}`" and h["attached"]
    assert len(re.findall(r"^\| \S+/\S+ \| `[0-9a-f]{40}` \|", md, re.M)) == t["repos"]


def test_lexer_attaches_docstring_and_not_prose():
    sys.path.insert(0, str(DIR))
    try:
        import grep_count as g
    finally:
        sys.path.pop(0)
    src = '"""\nEntropy stable flux.\n"""\nflux_es(u) = u\n\n# entropy prose\nx = 1\n'
    hits = list(g.scan_file(src, "julia"))
    es = [h for h in hits if h["pattern"] == "entropy_stable"]
    assert es and es[0]["context"] == "docstring" and es[0]["attached_to"] == "flux_es"
    prose = [h for h in hits if h["line"] == 6]
    assert prose and all(not h["attached"] for h in prose)
