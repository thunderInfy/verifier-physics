"""Brief-reading pilot analysis (PILOT.md sections 4 to 6): check the 11 runs, score them, print the counts and the outcome.

  uv run python -I research/next-paper/brief-reading/pilot_analyze.py [--runs DIR] [--out DIR] [--allow-synthetic]

Reads runs/<bundle>/<arm>/{review.json, review.json.clean.json, review.audit.txt} for every run in prep.runs() and
refuses (exit 2) if any is missing or fails a section 4 check. Scores each with SR's scorer, imported unchanged (sha256
pinned in prep.py), and compares it with SR's rater A reading of the same bundle, which it rescores and refuses unless
that reproduces SR's committed main/scored/rater/<bundle>.json. Writes pilot.json and pilot.md to --out (default:
beside this script) and prints pilot.md. --allow-synthetic accepts synthetic.py's runs, for the tests only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import prep  # noqa: E402

SR_MAIN = prep.SR / "main"
BASES = prep.SR / "faithful" / "run" / "bases.json"
MODEL, EFFORT = "gpt-6.3-astra", "high"
STRATA = ("verified claim", "refuted, leading ¬", "other")
KNOWN_TRUE = STRATA[:2]
FILLERS = ("O", "C")
AUDIT_RE = re.compile(r"Clean-room audit for (\S+): (\d+) tool calls; (\d+) touch a path outside /work, (\d+) use the "
                      r"network, (\d+) use the sandbox's private /tmp\.")

SENTENCES = {
    "WORTH BUILDING":
        "WORTH BUILDING: on these 9 bundles the v2 brief caught {G} more N clusters than the current brief (threshold "
        "{T}, from R = {R} on the repeat), with {F} new flags on faithful items known true, so a confirmatory study of "
        "the v2 sentence is worth building. This pilot is exploratory and unblinded and is not itself evidence that the "
        "sentence works.",
    "NOT WORTH BUILDING":
        "NOT WORTH BUILDING: the v2 brief gained {G} N clusters over the current brief and raised {F} new flags on "
        "faithful items known true (the rule: G ≤ 1 or F ≥ 3), so we do not build a confirmatory study of this "
        "sentence.",
    "INCONCLUSIVE":
        "INCONCLUSIVE: the v2 brief gained {G} N clusters (threshold {T}, from R = {R} on the repeat) with {F} new "
        "flags on faithful items known true, which meets neither rule, so the counts do not decide; the team decides "
        "whether to build a confirmatory study and records why.",
}


class Refused(Exception):
    pass


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- runs

def staged(manifest: dict) -> set[tuple[str, str]]:
    return {(f["path"], f["sha256"]) for f in manifest["files"]}


def check_run(runs: Path, bundle: str, arm: str, allow_synthetic: bool) -> bytes:
    """The run's review.json bytes, refusing unless every PILOT.md section 4 check holds."""
    d = runs / bundle / arm
    where = f"run {bundle}/{arm}"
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
    if m.get("brief_sha256") != sha256(prep.brief_path(bundle, arm).read_bytes()):
        raise Refused(f"{where}: brief_sha256 {m.get('brief_sha256')} is not the run's brief file's")
    sr = json.loads((SR_MAIN / bundle / "codex" / "review.clean.json").read_text(encoding="utf-8"))
    if staged(m) != staged(sr):
        raise Refused(f"{where}: staged files differ from SR's rater A run on {bundle}")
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


# ---------------------------------------------------------------- scoring

def strata(key: dict) -> dict[tuple[str, str], str]:
    """{(bundle, item_id): stratum} for every main faithful item."""
    raw = BASES.read_bytes()
    rel = prep.rel(BASES)
    if sha256(raw) != key["inputs"][rel]:
        raise Refused(f"{rel} sha256 is not the key's")
    neg = {b["id"]: b["statement"].lstrip().startswith("¬") for b in json.loads(raw)}
    out = {}
    for it in key["items"]:
        if it["run"] == "main" and it["kind"] == "faithful":
            bn, inn = neg[it["base"]], bool(it["leading_neg"])
            out[(it["bundle"], it["item_id"])] = STRATA[0] if (not bn and not inn) else \
                STRATA[1] if (bn and inn) else STRATA[2]
    return out


def score_all(runs: Path, allow_synthetic: bool):
    S = prep.scorer()
    key, key_sha = S.load_key()
    K = S.load_probe_key()
    order = prep.runs(key)
    reviews = {r: check_run(runs, *r, allow_synthetic) for r in order}   # every check before any scoring
    recs: dict[str, dict[tuple[str, str], dict]] = {"current": {}, "v2": {}, "repeat": {}}
    for b in prep.main_bundles(key):
        s = S.score(key, key_sha, b, (SR_MAIN / b / "codex" / "review.json").read_bytes(), "codex", K)
        if S.dumps(s) != (SR_MAIN / "scored" / "rater" / f"{b}.json").read_text(encoding="utf-8"):
            raise Refused(f"rescoring SR's rater A review of {b} does not reproduce main/scored/rater/{b}.json")
        recs["current"].update({(b, r["item_id"]): r for r in s["items"]})
    for (b, arm), raw in reviews.items():
        s = S.score(key, key_sha, b, raw, f"pilot-{arm}", K)
        recs["v2" if arm == "v2" else "repeat"].update({(b, r["item_id"]): r for r in s["items"]})
    return key, order, recs


def compare(key: dict, st: dict, a: dict, b: dict, bundles: list[str]) -> dict:
    """Counts of arm b against arm a on `bundles` (a = the reference reading)."""
    items = {(it["bundle"], it["item_id"]): it for it in key["items"] if it["run"] == "main" and it["bundle"] in bundles}
    n = sorted(k for k, it in items.items() if it["kind"] == "target" and it["atom"] == "N")
    clusters = sorted({items[k]["cluster"] for k in n})
    cl_caught = {arm: sorted(c for c in clusters if all(r[k]["caught"] for k in n if items[k]["cluster"] == c))
                 for arm, r in (("a", a), ("b", b))}
    fa = [k for k, it in items.items() if it["kind"] == "faithful"]
    flags = {}
    for s in STRATA:
        ks = sorted(k for k in fa if st[k] == s)
        flags[s] = {"n": len(ks),
                    "flagged_a": sum(a[k]["flagged"] for k in ks), "flagged_b": sum(b[k]["flagged"] for k in ks),
                    "new": ["/".join(k) for k in ks if b[k]["flagged"] and not a[k]["flagged"]],
                    "lost": ["/".join(k) for k in ks if a[k]["flagged"] and not b[k]["flagged"]]}
    fill = {}
    for atom in FILLERS:
        ks = sorted(k for k, it in items.items() if it["kind"] == "target" and it["atom"] == atom)
        fill[atom] = {"n": len(ks), "caught_a": sum(a[k]["caught"] for k in ks), "caught_b": sum(b[k]["caught"] for k in ks),
                      "b_not_a": ["/".join(k) for k in ks if b[k]["caught"] and not a[k]["caught"]],
                      "a_not_b": ["/".join(k) for k in ks if a[k]["caught"] and not b[k]["caught"]]}
    return {
        "bundles": bundles,
        "n_plants": [{"plant": "/".join(k), "cluster": items[k]["cluster"], "slot": items[k]["slot"],
                      "verdict_a": a[k]["verdict"], "caught_a": a[k]["caught"],
                      "verdict_b": b[k]["verdict"], "caught_b": b[k]["caught"]} for k in n],
        "n_plants_caught": {"a": sum(a[k]["caught"] for k in n), "b": sum(b[k]["caught"] for k in n), "n": len(n)},
        "n_clusters_caught": {"a": len(cl_caught["a"]), "b": len(cl_caught["b"]), "n": len(clusters),
                              "caught_a": cl_caught["a"], "caught_b": cl_caught["b"]},
        "n_verdicts_differ": sum(a[k]["verdict"] != b[k]["verdict"] for k in n),
        "faithful_flags": flags,
        "fillers": fill,
    }


def outcome(G: int, F: int, R: int) -> tuple[int, str]:
    T = 4 if R <= 1 else 6
    if G >= T and F <= 1:
        return T, "WORTH BUILDING"
    if G <= 1 or F >= 3:
        return T, "NOT WORTH BUILDING"
    return T, "INCONCLUSIVE"


def analyse(runs: Path, allow_synthetic: bool) -> dict:
    key, order, recs = score_all(runs, allow_synthetic)
    st = strata(key)
    rep = prep.repeat_bundles(key)
    main = compare(key, st, recs["current"], recs["v2"], prep.main_bundles(key))
    repeat = compare(key, st, recs["current"], recs["repeat"], rep)
    G = main["n_clusters_caught"]["b"] - main["n_clusters_caught"]["a"]
    F = sum(len(main["faithful_flags"][s]["new"]) for s in KNOWN_TRUE)
    R = repeat["n_verdicts_differ"]
    T, out = outcome(G, F, R)
    return {"label": prep.LABEL, "synthetic": allow_synthetic, "run_order": [f"{b}/{a}" for b, a in order],
            "v2_vs_current": main, "repeat_vs_current": repeat,
            "G": G, "F": F, "R": R, "T": T, "outcome": out, "sentence": SENTENCES[out].format(G=G, T=T, R=R, F=F)}


# ---------------------------------------------------------------- report

def section(c: dict, a: str, b: str) -> list[str]:
    p, cl = c["n_plants_caught"], c["n_clusters_caught"]
    L = [f"N plants caught: {b} {p['b']}/{p['n']}, {a} {p['a']}/{p['n']}.",
         f"N clusters caught (every plant of the cluster in these bundles caught): {b} {cl['b']}/{cl['n']} ({', '.join(cl['caught_b']) or 'none'}), "
         f"{a} {cl['a']}/{cl['n']} ({', '.join(cl['caught_a']) or 'none'}).",
         f"N plant verdicts that differ: {c['n_verdicts_differ']}/{p['n']}.", "",
         f"| N plant | cluster | slot | {a} verdict | {a} caught | {b} verdict | {b} caught |", "|---|---|---|---|---|---|---|"]
    L += [f"| {r['plant']} | {r['cluster']} | {r['slot']} | {r['verdict_a']} | {r['caught_a']} | {r['verdict_b']} | "
          f"{r['caught_b']} |" for r in c["n_plants"]]
    L += ["", f"| faithful stratum | items | flagged {a} | flagged {b} | new flags ({b} not {a}) | lost flags ({a} not {b}) |",
          "|---|---|---|---|---|---|"]
    for s, f in c["faithful_flags"].items():
        L.append(f"| {s} | {f['n']} | {f['flagged_a']} | {f['flagged_b']} | {listed(f['new'])} | {listed(f['lost'])} |")
    L += ["", f"| filler atom | plants | caught {a} | caught {b} | {b} not {a} | {a} not {b} |", "|---|---|---|---|---|---|"]
    for atom, f in c["fillers"].items():
        L.append(f"| {atom} | {f['n']} | {f['caught_a']} | {f['caught_b']} | {listed(f['b_not_a'])} | {listed(f['a_not_b'])} |")
    return L


def listed(xs: list[str]) -> str:
    return f"{len(xs)} ({' '.join(xs)})" if xs else "0"


def report(res: dict) -> str:
    L = [f"# Brief-reading pilot: results", "", f"**{res['label']}**", ""]
    if res["synthetic"]:
        L += ["**SYNTHETIC RUNS (test only): these counts are not a result.**", ""]
    L += ["Counts only (PILOT.md section 5). Run order: " + ", ".join(res["run_order"]) + ".", "",
          "## v2 against the current brief (SR's rater A readings), 9 bundles", ""]
    L += section(res["v2_vs_current"], "current", "v2")
    L += ["", "## The repeat: fresh current-brief run against SR's reading, bundles "
          + " and ".join(res["repeat_vs_current"]["bundles"]), ""]
    L += section(res["repeat_vs_current"], "SR current", "repeat")
    L += ["", "## Decision (PILOT.md section 6)", "",
          f"G = {res['G']}, F = {res['F']}, R = {res['R']}, T = {res['T']}: **{res['outcome']}**.", "", res["sentence"], ""]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--runs", type=Path, default=prep.RUNS)
    ap.add_argument("--out", type=Path, default=prep.HERE)
    ap.add_argument("--allow-synthetic", action="store_true")
    a = ap.parse_args(argv)
    try:
        out = a.out.resolve()
        if out == prep.SR or prep.SR in out.parents:
            raise Refused("never writes under SR")
        res = analyse(a.runs.resolve(), a.allow_synthetic)
    except (Refused, prep.Refused) as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2
    md = report(res)
    out.mkdir(parents=True, exist_ok=True)
    (out / "pilot.json").write_text(json.dumps(res, sort_keys=True, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (out / "pilot.md").write_text(md, encoding="utf-8")
    sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
