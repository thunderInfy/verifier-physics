"""Round 5 OUT OF DOMAIN 'other' sub-codes (benchmark/claims_r5/ood_other/, report-side only): the JSON covers exactly
the QUEUE.json no_adapter claims whose 15.A5 reasons include 'other', with the same first code and codes; every
sub-code is one of those defined in SUBCODES.md; the README count table matches the JSON."""
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "benchmark/adapters_r5/QUEUE.json"
OOD = ROOT / "benchmark/claims_r5/ood_other"


def _queue_other():
    q = json.loads(QUEUE.read_text(encoding="utf-8"))
    return {x["claim_key"]: x for x in q["no_adapter"] if "other" in x["reasons"]}


def _rows():
    return json.loads((OOD / "ood_other.json").read_text(encoding="utf-8"))["claims"]


def _defined():
    return re.findall(r"^\| `([a-z_]+)` \|", (OOD / "SUBCODES.md").read_text(encoding="utf-8"), re.M)


def test_covers_exactly_the_queue_other_claims():
    q, rows = _queue_other(), _rows()
    keys = [r["claim_key"] for r in rows]
    assert len(keys) == len(set(keys))
    assert set(keys) == set(q)
    for r in rows:
        x = q[r["claim_key"]]
        assert r["repo"] == x["repo"] and r["function"] == x["function"]
        assert r["reasons"] == x["reasons"]
        assert f"OUT OF DOMAIN: {r['first_code']}" == x["reason"]
    assert sum(r["first_code"] == "other" for r in rows) == 41
    assert sum(r["first_code"] != "other" for r in rows) == 8


def test_first_code_other_count_matches_the_queue_tally():
    q = json.loads(QUEUE.read_text(encoding="utf-8"))
    tally = collections.Counter(x["reason"] for x in q["no_adapter"])
    assert tally["OUT OF DOMAIN: other"] == sum(r["first_code"] == "other" for r in _rows())


def test_subcodes_closed_set_and_reasons():
    defined = _defined()
    assert 4 <= len(defined) <= 8 and len(defined) == len(set(defined))
    for r in _rows():
        assert r["subcode"] in defined, r["claim_key"]
        assert r["reason"].strip() and '"' in r["reason"], r["claim_key"]  # quotes the claim
        assert set(r["slots"]) <= {"w1", "w2"} and r["slots"]


def test_readme_table_matches_json():
    rows = _rows()
    first = collections.Counter(r["subcode"] for r in rows if r["first_code"] == "other")
    rest = collections.Counter(r["subcode"] for r in rows if r["first_code"] != "other")
    table = re.findall(r"^\| `([a-z_]+)` \| (\d+) \| (\d+) \| (\d+) \|$",
                       (OOD / "README.md").read_text(encoding="utf-8"), re.M)
    assert {t[0] for t in table} == set(_defined())
    for name, a, b, c in table:
        assert (int(a), int(b), int(c)) == (first[name], rest[name], first[name] + rest[name]), name
    tot = re.search(r"^\| total \| (\d+) \| (\d+) \| (\d+) \|$", (OOD / "README.md").read_text(encoding="utf-8"),
                    re.M)
    assert tot and tuple(map(int, tot.groups())) == (sum(first.values()), sum(rest.values()), len(rows))
