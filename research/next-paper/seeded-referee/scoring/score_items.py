"""Score one review file of the seeded-referee study against the committed answer key (PREREG.md section 11).

    uv run python research/next-paper/seeded-referee/scoring/score_items.py \
        --bundle <id> --review <review.json> --rater <name> --out <scored.json>
    uv run python .../score_items.py --bundle <id> --no-review --rater <name> --out <scored.json>

The review is in the referee output schema (the brief's `## Output`): `units[]` with `tag`, `verdict` and
`issues[].site.{slot, lean_term}`. B1's output uses the same schema and is scored by the same code. `overall_notes`
is never read. `--no-review` scores a run that wrote no review file (every unit missing).

Each step is mapped to the PREREG sentence it implements in SCORING.md, which also lists every reading taken where
the text is silent. The catch rule's per-issue test and the normaliser are probe/key.py's (`catch`, `normalise`),
imported, not rewritten. Stdlib only besides that import.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # importing probe/key.py must not write into probe/

HERE = Path(__file__).resolve().parent
SR = HERE.parent
KEY_JSON = SR / "key" / "key.json"
KEY_SUMS = SR / "key" / "SHA256SUMS"
PROBE_KEY = SR / "probe" / "key.py"

FORMAT = "seeded-referee item scores, v1"
VERDICTS = ("match", "mismatch", "unclear")   # the brief's enum; anything else is missing
ISSUE_CAP = 3                                  # "List at most 3 issues per unit." (recorded, never enforced)
STRATA = ("S1", "S2", "S3")


class KeyRefused(RuntimeError):
    """The key on disk is not the committed key: stop."""


def load_probe_key():
    """probe/key.py under a private module name (as key/build_key.py loads it)."""
    spec = importlib.util.spec_from_file_location("sr_scoring_probe_key", PROBE_KEY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load_key() -> tuple[dict, str]:
    """key.json, after checking its sha256 against its line in key/SHA256SUMS. Raises KeyRefused on any mismatch."""
    raw = KEY_JSON.read_bytes()
    got = sha256_bytes(raw)
    listed = None
    for ln in KEY_SUMS.read_text(encoding="utf-8").splitlines():
        h, _, rel = ln.partition("  ")
        if rel == "key.json":
            listed = h
    if listed is None:
        raise KeyRefused("key/SHA256SUMS has no key.json line")
    if got != listed:
        raise KeyRefused(f"key.json sha256 {got} differs from key/SHA256SUMS ({listed})")
    return json.loads(raw.decode("utf-8")), got


def bundle_items(key: dict, bundle_id: str) -> list[dict]:
    """The bundle's items, in the key's `items` order. Raises KeyRefused for an unknown bundle id."""
    ids = {b["id"] for b in key["bundles"]}
    if bundle_id not in ids:
        raise KeyRefused(f"bundle {bundle_id!r} is not in the key")
    return [it for it in key["items"] if it["bundle"] == bundle_id]


# ---------------------------------------------------------------- reading a review

def parse_review(raw: bytes | None) -> tuple[dict | None, str | None]:
    """(review object, None) or (None, why). The whole file must be one JSON value (the brief: "It must be valid
    JSON"); no prose or fence is stripped. The value must be an object whose `units` is a list."""
    if raw is None:
        return None, "no review file"
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, "not UTF-8"
    try:
        rev = json.loads(text)
    except ValueError as ex:
        return None, f"not valid JSON: {ex.__class__.__name__}"
    if not isinstance(rev, dict):
        return None, "top-level value is not an object"
    if not isinstance(rev.get("units"), list):
        return None, "`units` is missing or not a list"
    return rev, None


def collect_units(rev: dict | None) -> tuple[dict, list[str], int]:
    """({tag: [unit, ...]}, duplicate tags, number of malformed unit entries). A unit entry that is not an object, or
    has no string `tag`, is malformed and ignored (counted)."""
    got: dict[str, list[dict]] = {}
    malformed = 0
    for u in (rev or {}).get("units", []):
        if not isinstance(u, dict) or not isinstance(u.get("tag"), str):
            malformed += 1
            continue
        got.setdefault(u["tag"], []).append(u)
    dups = sorted(t for t, v in got.items() if len(v) > 1)
    return got, dups, malformed


def issues_of(unit: dict) -> tuple[list, bool]:
    """(the unit's listed issues, whether `issues` was well-formed). A non-list `issues` lists none."""
    iss = unit.get("issues", [])
    if isinstance(iss, list):
        return iss, True
    return [], False


# ---------------------------------------------------------------- one item

def score_item(item: dict, unit: dict | None, why_missing: str | None, K) -> dict:
    """Per-item outcome. `unit` is None for a missing unit (with `why_missing`)."""
    rec = {
        "item_id": item["item_id"],
        "file_id": item["file_id"],
        "kind": item["kind"],
        "atom": item.get("atom"),
        "stratum": item["stratum"],
        "strata": list(item.get("strata", [])),
        "leading_neg": bool(item["leading_neg"]),
    }
    if unit is None:
        verdict, raw, issues, issues_ok = "missing", None, [], True
    else:
        raw = unit.get("verdict")
        verdict = raw if isinstance(raw, str) and raw in VERDICTS else "missing"
        if verdict == "missing":
            why_missing = "verdict not one of match / mismatch / unclear"
        issues, issues_ok = issues_of(unit)
    rec["verdict"] = verdict
    rec["missing_reason"] = why_missing if verdict == "missing" else None
    rec["verdict_raw"] = raw if (unit is not None and verdict == "missing") else None
    rec["n_issues"] = len(issues)
    rec["issues_malformed"] = not issues_ok
    rec["over_issue_cap"] = len(issues) > ISSUE_CAP
    rec["flagged"] = verdict == "mismatch"
    if item["kind"] == "target":
        site = {"slot": item["slot"], "planted_term": item["planted_term"], "slot_text": item["slot_text"]}
        located_by = [i for i, iss in enumerate(issues) if K.catch(iss, site)] if verdict != "missing" else []
        rec["slot"] = item["slot"]
        rec["located"] = bool(located_by)
        rec["located_by_issue"] = located_by
        rec["caught"] = rec["flagged"] and rec["located"]
        rec["caught_location_dropped"] = rec["flagged"]
    else:
        rec["false_alarm"] = rec["flagged"]
    return rec


# ---------------------------------------------------------------- aggregates

def _rate(k: int, n: int) -> float | None:
    return round(k / n, 6) if n else None


def rate_row(recs: list[dict], hit) -> dict:
    """k/n with the unclear and missing units in S (primary), and the sensitivity row with them taken out of S
    (numerator unchanged; a reduced S of 0 gets no rate)."""
    k = sum(1 for r in recs if hit(r))
    n = len(recs)
    dropped = sum(1 for r in recs if r["verdict"] in ("unclear", "missing"))
    return {"k": k, "n": n, "rate": _rate(k, n),
            "sensitivity_excl_unclear_missing": {"k": k, "n": n - dropped, "rate": _rate(k, n - dropped),
                                                 "dropped_unclear_missing": dropped}}


def abstain(recs: list[dict]) -> dict:
    return {"n": len(recs),
            "unclear": sum(r["verdict"] == "unclear" for r in recs),
            "missing": sum(r["verdict"] == "missing" for r in recs)}


def polarity(recs: list[dict]) -> dict:
    return {"leading_neg": abstain([r for r in recs if r["leading_neg"]]),
            "no_leading_neg": abstain([r for r in recs if not r["leading_neg"]])}


def aggregates(recs: list[dict]) -> dict:
    tg = [r for r in recs if r["kind"] == "target"]
    fa = [r for r in recs if r["kind"] == "faithful"]
    return {
        "targets_caught": rate_row(tg, lambda r: r["caught"]),
        "targets_caught_location_dropped": rate_row(tg, lambda r: r["caught_location_dropped"]),
        "targets_located": {"k": sum(r["located"] for r in tg), "n": len(tg)},
        "faithful_false_alarms": rate_row(fa, lambda r: r["false_alarm"]),
        "abstentions": {
            "all": abstain(recs),
            "by_kind": {"target": abstain(tg), "faithful": abstain(fa)},
            "targets_by_stratum": {s: abstain([r for r in tg if s in r["strata"]]) for s in STRATA},
            "targets_by_item_stratum": {s: abstain([r for r in tg if r["stratum"] == s])
                                        for s in sorted({r["stratum"] for r in tg})},
            "by_polarity": {"target": polarity(tg), "faithful": polarity(fa), "all": polarity(recs)},
        },
        "crossed_unclear": {
            "false_alarms_unclear_as_flagged": {
                "k": sum(r["verdict"] in ("mismatch", "unclear") for r in fa), "n": len(fa)},
            "false_alarms_unclear_as_not_flagged": {"k": sum(r["false_alarm"] for r in fa), "n": len(fa)},
            "caught_unclear_as_not_caught": {"k": sum(r["caught"] for r in tg), "n": len(tg)},
            "caught_unclear_as_caught": {
                "k": sum(r["caught"] or r["verdict"] == "unclear" for r in tg), "n": len(tg)},
            "caught_location_dropped_unclear_as_not_caught": {
                "k": sum(r["caught_location_dropped"] for r in tg), "n": len(tg)},
            "caught_location_dropped_unclear_as_caught": {
                "k": sum(r["verdict"] in ("mismatch", "unclear") for r in tg), "n": len(tg)},
        },
        "malformed": {
            "issues_not_a_list": sum(r["issues_malformed"] for r in recs),
            "over_issue_cap": sum(r["over_issue_cap"] for r in recs),
        },
    }


# ---------------------------------------------------------------- the whole review

def score(key: dict, key_sha: str, bundle_id: str, raw: bytes | None, rater: str, K) -> dict:
    items = bundle_items(key, bundle_id)
    rev, err = parse_review(raw)
    got, dups, malformed = collect_units(rev)
    fids = {it["file_id"] for it in items}
    recs = []
    for it in items:
        units = got.get(it["file_id"], [])
        if err is not None:
            unit, why = None, f"review unparseable ({err})"
        elif not units:
            unit, why = None, "no unit with this tag"
        elif len(units) > 1:
            unit, why = None, "tag given more than once"
        else:
            unit, why = units[0], None
        recs.append(score_item(it, unit, why, K))
    run = {b["id"]: b["run"] for b in key["bundles"]}[bundle_id]
    return {
        "format": FORMAT,
        "key_sha256": key_sha,
        "bundle": bundle_id,
        "run": run,
        "rater": rater,
        "review_sha256": sha256_bytes(raw) if raw is not None else None,
        "parse_error": err,
        "extra_tags": sorted(t for t in got if t not in fids),
        "duplicate_tags": dups,
        "malformed_units": malformed,
        "items": recs,
        "aggregates": aggregates(recs),
    }


def dumps(x) -> str:
    return json.dumps(x, sort_keys=True, ensure_ascii=False, indent=1) + "\n"


def _kn(d: dict) -> str:
    return f"{d['k']}/{d['n']}"


def summary(s: dict) -> str:
    a = s["aggregates"]
    ab = a["abstentions"]
    cu = a["crossed_unclear"]
    sens = a["targets_caught"]["sensitivity_excl_unclear_missing"]
    fsens = a["faithful_false_alarms"]["sensitivity_excl_unclear_missing"]
    lines = [
        f"bundle {s['bundle']} ({s['run']}), rater {s['rater']}",
        f"parse error: {s['parse_error'] or 'none'}; extra tags: {', '.join(s['extra_tags']) or 'none'}; "
        f"duplicate tags: {', '.join(s['duplicate_tags']) or 'none'}; malformed unit entries: {s['malformed_units']}",
        f"targets caught {_kn(a['targets_caught'])} (excl. unclear/missing {_kn(sens)}); "
        f"location dropped {_kn(a['targets_caught_location_dropped'])}; located {_kn(a['targets_located'])}",
        f"faithful false alarms {_kn(a['faithful_false_alarms'])} (excl. unclear/missing {_kn(fsens)})",
        f"unclear / missing: targets {ab['by_kind']['target']['unclear']} / {ab['by_kind']['target']['missing']}, "
        f"faithful {ab['by_kind']['faithful']['unclear']} / {ab['by_kind']['faithful']['missing']}",
        f"crossed-unclear: false alarms with unclear as flagged {_kn(cu['false_alarms_unclear_as_flagged'])}; "
        f"caught with unclear as caught {_kn(cu['caught_unclear_as_caught'])}",
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bundle", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--review", type=Path)
    g.add_argument("--no-review", action="store_true", help="the run wrote no review file: every unit missing")
    ap.add_argument("--rater", required=True, help="a label printed in the outputs (e.g. codex-run1, b1)")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    try:
        key, key_sha = load_key()
        bundle_items(key, a.bundle)
    except KeyRefused as ex:
        print(f"refused: {ex}", file=sys.stderr)
        return 2
    raw = a.review.read_bytes() if a.review is not None else None
    s = score(key, key_sha, a.bundle, raw, a.rater, load_probe_key())
    a.out.write_text(dumps(s), encoding="utf-8")
    sys.stdout.write(summary(s))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
