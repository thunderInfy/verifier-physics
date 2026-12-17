"""Confirmatory brief-reading study: check every run, score it, compute P1, P2 and the secondaries (PREREG.md 7 to 9).

    uv run python -I research/next-paper/brief-confirm/analyze.py [--key PATH] [--runs DIR] [--out DIR]
                                                                    [--allow-synthetic]

Reads runs/<bundle>/<arm>/<k>/{review.json, review.json.clean.json, review.audit.txt} for every run of the key's plan
(generate.runs) and refuses (exit 2) if any is missing or fails a validity check (PREREG section 8): it never scores a
subset. Scores each review with SR's scorer, imported unchanged (sha256 pinned in brief-reading/prep.py). Writes
result.json and result.md to --out (default: beside this script) and prints result.md, which ends with one of the four
verdict sentences in VERDICTS (PREREG section 7 quotes them). --allow-synthetic accepts synthetic.py's runs and key,
for the tests and DRYRUN.md only; without it a manifest or key marked synthetic is refused.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generate as G  # noqa: E402
import power  # noqa: E402

PREP = G.PREP
MODEL, EFFORT = "gpt-6.3-astra", "high"
ARMS, K_RUNS = G.ARMS, G.K_RUNS
ALPHA, MARGIN = power.ALPHA, power.P2_MARGIN
AUDIT_RE = re.compile(r"Clean-room audit for (\S+): (\d+) tool calls; (\d+) touch a path outside /work, (\d+) use the "
                      r"network, (\d+) use the sandbox's private /tmp\.")

VERDICTS = {
    "both":
        "BOTH: on {B} bundles the v2 brief caught more N plants than the current brief ({pos} of {n} non-tied bundles "
        "higher, {ties} tied; one-sided sign test p = {p1:.4f} <= 0.025) and its extra mismatches on faithful negated "
        "statements are bounded by {ub:.3f} <= 0.10 (97.5% upper bound, {method}). For this instrument (Codex "
        "gpt-6.3-astra, effort high, clean room) we adopt the v2 sentence. This measures v2 against the current brief; "
        "it says nothing about SR's results, which used the current brief.",
    "p1-only":
        "P1 ONLY: on {B} bundles the v2 brief caught more N plants than the current brief ({pos} of {n} non-tied "
        "bundles higher, {ties} tied; p = {p1:.4f} <= 0.025), but the 97.5% upper bound on its extra mismatches on "
        "faithful negated statements is {ub:.3f} > 0.10 ({method}), so we cannot rule out that v2 flags true negated "
        "statements too often. We do not adopt the v2 sentence. This says nothing about SR's results.",
    "p2-only":
        "P2 ONLY: the v2 brief's extra mismatches on faithful negated statements are bounded by {ub:.3f} <= 0.10 "
        "({method}), but it did not catch more N plants than the current brief by the preregistered test ({pos} of {n} "
        "non-tied bundles higher, {ties} tied; p = {p1:.4f} > 0.025). We do not adopt the v2 sentence. This says "
        "nothing about SR's results.",
    "neither":
        "NEITHER: the v2 brief did not catch more N plants than the current brief by the preregistered test ({pos} of "
        "{n} non-tied bundles higher, {ties} tied; p = {p1:.4f} > 0.025), and the 97.5% upper bound on its extra "
        "mismatches on faithful negated statements is {ub:.3f} > 0.10 ({method}). We do not adopt the v2 sentence. "
        "This says nothing about SR's results.",
}


class Refused(Exception):
    pass


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- the key

def load_key(path: Path, allow_synthetic: bool) -> tuple[dict, str]:
    if not path.is_file():
        raise Refused(f"{path.name} is missing (commit 2 writes the key)")
    raw = path.read_bytes()
    key = json.loads(raw)
    if key.get("synthetic") and not allow_synthetic:
        raise Refused("the key is synthetic")
    sums = path.parent / "SHA256SUMS"
    if not allow_synthetic:
        listed = [ln.split("  ", 1)[0] for ln in (sums.read_text().splitlines() if sums.is_file() else [])
                  if ln.endswith("  " + path.name)]
        if listed != [sha256(raw)]:
            raise Refused(f"{path.name} sha256 is not the one SHA256SUMS lists")
    if key.get("p2_method") not in power.P2_METHODS:
        raise Refused(f"the key names no P2 method ({key.get('p2_method')!r}); the rule picks one before any run")
    return key, sha256(raw)


# ---------------------------------------------------------------- one run

def check_run(runs: Path, key: dict, bundle: str, arm: str, k: int, allow_synthetic: bool) -> bytes:
    """The run's review.json bytes, refusing unless every PREREG section 8 check holds."""
    d = runs / bundle / arm / str(k)
    where = f"run {bundle}/{arm}/{k}"
    paths = [d / "review.json", d / "review.json.clean.json", d / "review.audit.txt"]
    for p in paths:
        if not p.is_file():
            raise Refused(f"{where}: {p.name} is missing")
    review = paths[0].read_bytes()
    m = json.loads(paths[1].read_text(encoding="utf-8"))
    if m.get("synthetic") and not allow_synthetic:
        raise Refused(f"{where}: the manifest is synthetic")
    bad = [f for f, want in (("engine", "codex"), ("model", MODEL), ("codex_model", MODEL), ("effort", EFFORT))
           if m.get(f) != want]
    if bad:
        raise Refused(f"{where}: manifest " + ", ".join(f"{f} {m.get(f)!r}" for f in bad))
    bd = {b["id"]: b for b in key["bundles"]}[bundle]
    if m.get("brief_sha256") != bd["brief_sha256"][arm]:
        raise Refused(f"{where}: brief_sha256 {m.get('brief_sha256')} is not the key's {arm} brief")
    want = {("/work/" + r, h) for r, h in bd["staged_sha256"].items()}
    if {(f["path"], f["sha256"]) for f in m.get("files", [])} != want:
        raise Refused(f"{where}: the staged files are not the key's for {bundle}")
    if m.get("session_ok") is not True:
        raise Refused(f"{where}: session_ok is not true")
    if m.get("output_sha256") != sha256(review):
        raise Refused(f"{where}: output_sha256 is not the sha256 of review.json")
    head = paths[2].read_text(encoding="utf-8").split("\n", 1)[0]
    a = AUDIT_RE.fullmatch(head)
    if not a:
        raise Refused(f"{where}: audit first line not understood: {head!r}")
    worker, calls, outside, network = a.group(1), int(a.group(2)), int(a.group(3)), int(a.group(4))
    if worker != m.get("worker") or calls != m.get("tool_calls"):
        raise Refused(f"{where}: audit ({worker}, {calls} calls) does not match the manifest")
    if network:
        raise Refused(f"{where}: the audit shows {network} network calls")
    if outside or m.get("tool_calls_naming_outside_paths"):
        adj = d / "ADJUDICATION.md"
        first = adj.read_text(encoding="utf-8").split("\n", 1)[0].strip() if adj.is_file() else None
        if first != "VALID":
            raise Refused(f"{where}: the audit flags calls outside /work and ADJUDICATION.md does not say VALID")
    return review


# ---------------------------------------------------------------- endpoints

def sign_test(diffs: list[float]) -> dict:
    pos = sum(d > 0 for d in diffs)
    n = sum(d != 0 for d in diffs)
    return {"pos": pos, "neg": n - pos, "n": n, "ties": len(diffs) - n, "p": power.sign_p(pos, n)}


def p2_bound(method: str, diffs: list[float], v2_flags: int, v2_trials: int, v2_any: int, v2_items: int) -> float:
    if method == "t":
        b = len(diffs)
        if b < 2:
            return math.inf
        mean = sum(diffs) / b
        sd = math.sqrt(sum((x - mean) ** 2 for x in diffs) / (b - 1))
        return mean + power.t_quantile(1 - ALPHA, b - 1) * sd / math.sqrt(b)
    if method == "cp-runs":
        return power.cp_upper(v2_flags, v2_trials)
    if method == "cp-any":
        return power.cp_upper(v2_any, v2_items)
    raise Refused(f"unknown P2 method {method!r}")


def score_all(key: dict, key_sha: str, runs: Path, allow_synthetic: bool) -> dict:
    S = PREP.scorer()
    K = S.load_probe_key()
    order = G.runs([b["id"] for b in key["bundles"]])
    reviews = {r: check_run(runs, key, *r, allow_synthetic) for r in order}   # every check before any scoring
    recs = {}
    for (b, arm, k), raw in reviews.items():
        s = S.score(key, key_sha, b, raw, f"{arm}-{k}", K)
        recs[(b, arm, k)] = {r["item_id"]: r for r in s["items"]}
    return {"order": order, "recs": recs}


def analyse(key: dict, key_sha: str, runs: Path, allow_synthetic: bool) -> dict:
    sc = score_all(key, key_sha, runs, allow_synthetic)
    recs = sc["recs"]
    items = {it["item_id"]: it for it in key["items"]}
    bundles = [b["id"] for b in key["bundles"]]
    by_b = {b: [it for it in key["items"] if it["bundle"] == b] for b in bundles}

    def hits(b, arm, stratum, f):
        its = [it for it in by_b[b] if it["stratum"] == stratum]
        return sum(f(recs[(b, arm, k)][it["item_id"]]) for it in its for k in range(1, K_RUNS + 1)), len(its) * K_RUNS

    rows, d1, d2 = [], [], []
    for b in bundles:
        r = {"bundle": b}
        for arm in ARMS:
            x, n = hits(b, arm, "N", lambda q: q["caught"])
            y, m = hits(b, arm, "faithful-neg", lambda q: q["flagged"])
            z, w = hits(b, arm, "filler", lambda q: q["flagged"])
            r[arm] = {"n_caught": x, "n_trials": n, "n_rate": x / n if n else None,
                      "neg_flagged": y, "neg_trials": m, "neg_rate": y / m if m else None,
                      "filler_flagged": z, "filler_trials": w}
        if not r["v2"]["n_trials"] or not r["v2"]["neg_trials"]:
            raise Refused(f"bundle {b} has no N plant or no faithful negated item")
        r["d1"] = r["v2"]["n_rate"] - r["current"]["n_rate"]
        r["d2"] = r["v2"]["neg_rate"] - r["current"]["neg_rate"]
        d1.append(r["d1"])
        d2.append(r["d2"])
        rows.append(r)
    p1 = sign_test(d1)
    p1["reject"] = p1["p"] <= ALPHA
    neg = [it for it in key["items"] if it["stratum"] == "faithful-neg"]
    v2_any = sum(any(recs[(it["bundle"], "v2", k)][it["item_id"]]["flagged"] for k in range(1, K_RUNS + 1))
                 for it in neg)
    method = key["p2_method"]
    ub = p2_bound(method, d2, sum(r["v2"]["neg_flagged"] for r in rows), sum(r["v2"]["neg_trials"] for r in rows),
                  v2_any, len(neg))
    p2 = {"method": method, "upper_bound": ub, "holds": ub <= MARGIN, "mean_difference": sum(d2) / len(d2),
          "v2_items_flagged_in_any_run": v2_any, "items": len(neg)}
    outcome = ("both" if p2["holds"] else "p1-only") if p1["reject"] else ("p2-only" if p2["holds"] else "neither")
    sentence = VERDICTS[outcome].format(B=len(bundles), pos=p1["pos"], n=p1["n"], ties=p1["ties"], p1=p1["p"],
                                        ub=ub, method=method)
    return {"synthetic": allow_synthetic, "key_sha256": key_sha, "run_order": ["/".join(map(str, r)) for r in sc["order"]],
            "bundles": rows, "p1": p1, "p2": p2, "outcome": outcome, "sentence": sentence,
            "secondary": secondaries(key, items, recs)}


# ---------------------------------------------------------------- secondaries (PREREG section 7c; no test)

def majority(recs: dict, b: str, arm: str, iid: str, field: str) -> bool:
    return sum(recs[(b, arm, k)][iid][field] for k in range(1, K_RUNS + 1)) * 2 > K_RUNS


def secondaries(key: dict, items: dict, recs: dict) -> dict:
    out = {"plants": [], "bases": {}, "filler": {}, "by_operator": {}, "by_pde": {}}
    for it in sorted((i for i in key["items"] if i["stratum"] == "N"), key=lambda i: i["item_id"]):
        out["plants"].append({"item": it["item_id"], **{arm: sum(recs[(it["bundle"], arm, k)][it["item_id"]]["caught"]
                                                                  for k in range(1, K_RUNS + 1)) for arm in ARMS}})
    f_of = {i["base"]: i for i in key["items"] if i["stratum"] == "faithful-neg"}
    for arm in ARMS:
        caught = told = 0
        for it in (i for i in key["items"] if i["stratum"] == "N"):
            c = majority(recs, it["bundle"], arm, it["item_id"], "caught")
            f = f_of[it["base"]]
            caught += c
            told += c and not majority(recs, f["bundle"], arm, f["item_id"], "flagged")
        out["bases"][arm] = {"n_caught_majority": caught, "n_caught_and_faithful_not_flagged": told,
                             "bases": len(f_of)}
        fl = [i for i in key["items"] if i["stratum"] == "filler"]
        out["filler"][arm] = {"flagged": sum(recs[(i["bundle"], arm, k)][i["item_id"]]["flagged"]
                                             for i in fl for k in range(1, K_RUNS + 1)), "trials": len(fl) * K_RUNS,
                              "sr_overlap_flagged": sum(recs[(i["bundle"], arm, k)][i["item_id"]]["flagged"]
                                                        for i in fl if i.get("sr_overlap")
                                                        for k in range(1, K_RUNS + 1))}
    for field, name in (("operator", "by_operator"), ("pde", "by_pde")):
        groups = defaultdict(lambda: {a: {"n_caught": 0, "n_trials": 0, "neg_flagged": 0, "neg_trials": 0}
                                      for a in ARMS})
        for it in key["items"]:
            if it["stratum"] not in ("N", "faithful-neg"):
                continue
            g = groups[str(it.get(field))]
            for arm in ARMS:
                for k in range(1, K_RUNS + 1):
                    q = recs[(it["bundle"], arm, k)][it["item_id"]]
                    if it["stratum"] == "N":
                        g[arm]["n_caught"] += q["caught"]
                        g[arm]["n_trials"] += 1
                    else:
                        g[arm]["neg_flagged"] += q["flagged"]
                        g[arm]["neg_trials"] += 1
        out[name] = dict(sorted(groups.items()))
    return out


# ---------------------------------------------------------------- report

def report(res: dict) -> str:
    L = ["# Confirmatory brief-reading study: result", ""]
    if res["synthetic"]:
        L += ["**SYNTHETIC RUNS (dry run / tests only): these numbers are not a result.**", ""]
    L += [f"Key sha256 `{res['key_sha256']}`. Run order: " + ", ".join(res["run_order"]) + ".", "",
          "## Per bundle (rates are means over items and the 3 runs)", "",
          "| bundle | N caught current | N caught v2 | d1 | faithful neg flagged current | v2 | d2 |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for r in res["bundles"]:
        c, v = r["current"], r["v2"]
        L.append(f"| {r['bundle']} | {c['n_caught']}/{c['n_trials']} | {v['n_caught']}/{v['n_trials']} | "
                 f"{r['d1']:+.3f} | {c['neg_flagged']}/{c['neg_trials']} | {v['neg_flagged']}/{v['neg_trials']} | "
                 f"{r['d2']:+.3f} |")
    p1, p2 = res["p1"], res["p2"]
    L += ["", f"P1: {p1['pos']} of {p1['n']} non-tied bundles higher under v2 ({p1['neg']} lower, {p1['ties']} tied "
          f"and dropped); one-sided exact sign test p = {p1['p']:.4f}: {'holds' if p1['reject'] else 'does not hold'}.",
          "", f"P2 ({p2['method']}): 97.5% upper bound {p2['upper_bound']:.4f} on the v2 - current mismatch rate on "
          f"faithful negated items (mean per-bundle difference {p2['mean_difference']:+.4f}; "
          f"{p2['v2_items_flagged_in_any_run']} of {p2['items']} items flagged in some v2 run): "
          f"{'holds' if p2['holds'] else 'does not hold'} (margin 0.10).", "", "## Secondaries (descriptive)", ""]
    s = res["secondary"]
    for arm in ARMS:
        b, f = s["bases"][arm], s["filler"][arm]
        L.append(f"- {arm}: N caught in at least 2 of 3 runs {b['n_caught_majority']}/{b['bases']} bases; of those, "
                 f"faithful form not flagged in at least 2 of 3 runs {b['n_caught_and_faithful_not_flagged']}; filler "
                 f"flags {f['flagged']}/{f['trials']} ({f['sr_overlap_flagged']} on items SR also staged).")
    L += ["", "| N plant | caught current (of 3) | caught v2 (of 3) |", "|---|---:|---:|"]
    L += [f"| {p['item']} | {p['current']} | {p['v2']} |" for p in s["plants"]]
    for name in ("by_operator", "by_pde"):
        L += ["", f"| {name[3:]} | N caught current | N caught v2 | neg flagged current | neg flagged v2 |",
              "|---|---:|---:|---:|---:|"]
        for g, v in s[name].items():
            c, w = v["current"], v["v2"]
            L.append(f"| {g} | {c['n_caught']}/{c['n_trials']} | {w['n_caught']}/{w['n_trials']} | "
                     f"{c['neg_flagged']}/{c['neg_trials']} | {w['neg_flagged']}/{w['neg_trials']} |")
    L += ["", "## Verdict (PREREG section 7)", "", res["sentence"], ""]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--key", type=Path, default=HERE / "key.json")
    ap.add_argument("--runs", type=Path, default=HERE / "runs")
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--allow-synthetic", action="store_true")
    a = ap.parse_args(argv)
    try:
        out = a.out.resolve()
        for ro in (G.SR, G.BR):
            if out == ro or ro in out.parents:
                raise Refused("never writes under SR or the pilot")
        if a.allow_synthetic and out == HERE:
            raise Refused("synthetic results are not written beside the study; pass --out")
        key, key_sha = load_key(a.key.resolve(), a.allow_synthetic)
        res = analyse(key, key_sha, a.runs.resolve(), a.allow_synthetic)
    except (Refused, PREP.Refused) as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2
    md = report(res)
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(res, sort_keys=True, ensure_ascii=False, indent=1) + "\n")
    (out / "result.md").write_text(md)
    sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
