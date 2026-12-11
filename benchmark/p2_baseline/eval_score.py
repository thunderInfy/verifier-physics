"""Paper 2 non-model baseline, STEP 4 scoring: the one eval run's output (eval/readings.json, eval/refusals.json,
written by the frozen translator and committed as written) typed by layer B and scored by score.py, as the freeze
entry fixes (plan entry benchmark/prereg/20261211T032608Z-paper2-nonmodel-baseline-plan.md, R1a, R2, R2b, R4b, R5,
R7 (b), class count; freeze entry 20261211T045214Z and its relabel 20261211T060127Z).

Does not run the translator. Reads, and checks by sha256 first (PINS): the translator's output and its input view,
score.py, reading_layer_b.py, the primary reader's files (R4a) and the items files (R4). Writes eval/report.txt
(deterministic; every number of the STEP 4 result entry).

Typing (R1a): `reading_layer_b.apply(readings)`, no sentence argument, the call of the set 4 typed files and of the
freeze run. Scoring (O1): score.py `outcome_layer_a` for the baseline and set 4's r1 (typed file), `outcome_v1` for
sets 1-3's A1. Exposed ids (R2b, the 10 of make_dev_view.POLICY_QUOTED) are scored and printed in their own table
and left out of every count below the per-set tables marked "exposed excluded".

    uv run python -I benchmark/p2_baseline/eval_score.py           # write eval/report.txt
    uv run python -I benchmark/p2_baseline/eval_score.py --check   # exit 1 if the file differs
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
B = ROOT / "benchmark"
EV = HERE / "eval"
REPORT = EV / "report.txt"

PINS = {   # file -> sha256 recorded in the plan, freeze, rebase record or STEP 4 view entries
    "benchmark/p2_baseline/translator.py": "4ddf9edcc223d667beb30ec2f002ae1c9505d7fef2c8ef4c89e8cad657f83559",
    "benchmark/p2_baseline/score.py": "cf880864e4a70b537981a28025ca98210d2b8fc6fb5ad7055e2880a320dcbaf7",
    "benchmark/reading_layer_b.py": "cff9d2fdd5a709d3c2180fa85ee0945f9fdd5ea60c2f2d74f3a2b9359dc6c071",
    "benchmark/reading_schema.py": "6756b159c59e0a780f0fc76906ce4df6db7a08e98f3aacc7085ff40072aaabd5",
    "benchmark/p2_baseline/make_dev_view.py": "19465eea6f7261338b8e67c5d59e7b5ccbd7c462da4121509a3ad466d0ab9e2c",
    "benchmark/p2_baseline/eval/eval_sentences.json":
        "b8c29bd3611ba11b903d60cfa3f4b254ad9c2a93d1bb60936c5f42329d1f6ba4",
    "benchmark/p2_baseline/eval/readings.json": "78fee53bdeb733a19e5e61251663c95470d7285b775dcbe774ce57a8fd307c00",
    "benchmark/p2_baseline/eval/refusals.json": "0b52072f18ad64b58d24c408f0c85e113d289e6b5e9921fcf1eb177881e7a82e",
    "benchmark/outside/heldout_readings.json": "a71269709f29ca6a2ca522caa88b8bf7003eb8907019d8965e1ae1c2eed27474",
    "benchmark/outside/dev_readings.json": "b54c2618d6d5763be2f3c167f27d79996351b43d061b273c8676ae8d13c945d7",
    "benchmark/outside_v2/readings.json": "314ad1f1236f11ae49a493e8dfa5967042298f6f3b8928692c693a320f31a27c",
    "benchmark/outside_v3/readings.json": "7e103cfe4ed37f215ffebeada99893917e7affb0a210c2ed2974399f9ae1e37d",
    "benchmark/later_readings/readings_v4_r1.json": "446763a54ff4b910b497d6173d933a468b03276307e7a51b525d396f93bfe494",
    "benchmark/outside/items.jsonl": "93f64efe131d30d978f5afc7723e9fa15bf39aba004ab23343afc7c10d201ade",
    "benchmark/outside_v2/items.jsonl": "df9b49aaff107752a728313039f165dfb1338c77da70e082b55d2314cd1b7f05",
    "benchmark/outside_v3/items.jsonl": "2a2731446ba19be9ccf98878a20041673eed881e3b2d37aeb23a3d82cd1c4933",
    "benchmark/outside_v4/items.jsonl": "e09abaa11040790acd7d8678ff837d5d57badfcc22045ce684db0e2cda34d897",
}
UNPINNED_READ = ("benchmark/later_readings/layer_b_v4_r1.json", "benchmark/outside/run_dev.py",
                 "benchmark/outside/heldout_verdicts.json", "benchmark/p2_baseline/freeze_run.py")
# R2: eval sentences sharing their first 60 normalised characters with a dev sentence (flagged; R7 printed without).
R2_FLAGGED = ("zhang_shu_2010_euler_positivity:03", "zhang_shu_2010_euler_positivity:04",
              "zhang_xia_shu_2012_triangles:10", "zhang_xia_shu_2012_triangles:12")
# Dev numbers the class count is always printed beside (freeze entry; freeze relabel entry item 2).
DEV_RECALL, DEV_TAGGED, DEV_FALSE_FLAGS = 7, 44, 20
SETS = ("1", "2", "3", "4")
CLAIM_SHOW = ("scope", "class_family", "instance_name", "property", "property_params", "quantifier", "polarity",
              "direction", "hypotheses")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def _sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def pin_errors() -> list[str]:
    return [f"{rel}: {_sha(rel)} != pinned {want}" for rel, want in PINS.items() if _sha(rel) != want]


def _set_of(ev: dict[str, list[str]]) -> dict[str, str]:
    return {i: s for s in SETS for i in ev[s]}


def primary_class_tag(rd) -> dict[str, bool]:
    """R4b: sets 1-3, an unformalised entry of A1 whose primary reason is scheme-class; set 4, a claim of r1 with
    scope class."""
    tag = {}
    for p in (B / "outside" / "heldout_readings.json", B / "outside_v2" / "readings.json",
              B / "outside_v3" / "readings.json"):
        for e in _json(p)["items"]:
            tag[e["id"]] = any(rd.primary(u["reasons"]) == "scheme-class" for u in e.get("unformalized") or [])
    for e in _json(B / "later_readings" / "readings_v4_r1.json")["items"]:
        tag[e["id"]] = any(c.get("scope") == "class" for c in e.get("claims") or [])
    return tag


def primary_kinds() -> dict[str, list[str]]:
    """The kinds the primary reader states: sets 1-3 the named `claim` of each component, set 4 r1's layer-B kind
    (typed claims only)."""
    out = {}
    for p in (B / "outside" / "heldout_readings.json", B / "outside_v2" / "readings.json",
              B / "outside_v3" / "readings.json"):
        for e in _json(p)["items"]:
            out[e["id"]] = sorted({c["claim"] for r in e.get("readings") or [] for c in r.get("formalization") or []
                                   if c.get("claim")})
    for e in _json(B / "later_readings" / "layer_b_v4_r1.json")["items"]:
        out[e["id"]] = sorted({c["layer_b"]["kind"] for c in e.get("claims") or []
                               if c["layer_b"]["kind"] not in ("class_kind_missing", "claim-kind-missing")})
    return out


def _claim_line(c: dict) -> str:
    d = {k: c.get(k) for k in CLAIM_SHOW}
    return (f"kind {c['layer_b']['kind']}" + (f" (why {c['layer_b']['why']})" if c["layer_b"].get("why") else "")
            + "; " + json.dumps(d, ensure_ascii=False, sort_keys=True)
            + (f"; quote: {c['quote']}" if c.get("quote") else ""))


def build() -> str:
    errs = pin_errors()
    if errs:
        raise SystemExit("pinned input changed:\n  " + "\n  ".join(errs))
    sc = _load("p2_score", HERE / "score.py")
    lb = _load("p2_reading_layer_b", B / "reading_layer_b.py")
    dv = _load("p2_make_dev_view", HERE / "make_dev_view.py")
    rd = _load("p2_run_dev", B / "outside" / "run_dev.py")
    fr = _load("p2_freeze_run", HERE / "freeze_run.py")

    sentences = _json(EV / "eval_sentences.json")
    text = {s["id"]: s["sentence"] for s in sentences}
    readings, refusals = _json(EV / "readings.json"), _json(EV / "refusals.json")
    typed = lb.apply(readings)
    titem = {it["id"]: it for it in typed["items"]}
    base = {i: sc.outcome_layer_a(it) for i, it in titem.items()}
    po = sc.primary_outcomes()
    prim = {i: v for s in SETS for i, v in po[s].items()}
    ev = dv.eval_ids()
    setof = _set_of(ev)
    exposed = set(dv.POLICY_QUOTED)
    assert dv.r2b_exposed() == sorted(exposed)
    tag = primary_class_tag(rd)
    pkinds = primary_kinds()
    refs = {}
    for r in refusals:
        refs.setdefault(r["id"], []).append(r)
    class_ref = {r["id"] for r in refusals if r["reason"] == "class-of-schemes"}

    def bkinds(i):
        return sorted({c["layer_b"]["kind"] for c in titem[i].get("claims") or [] if sc._typed(c)})

    def bshort(i):
        return "claims, none typed" if base[i] == sc.NONE else base[i]

    def refusal_text(i):
        return "; ".join(f"{r['scope']} {r['reason']} ({r['rule']})" for r in refs.get(i, []))

    def flags(i):
        return ",".join(f for f, on in (("R2b-exposed", i in exposed), ("R2-near-dup", i in R2_FLAGGED)) if on)

    rep = ["STEP 4 RESULT REPORT: the frozen translator's one run on the 286 eval sentences, typed by layer B and "
           "scored by score.py", ""]
    rep.append("inputs checked by sha256 (every pinned file the run and this scoring read):")
    rep.extend(f"  {rel} {want}" for rel, want in PINS.items())
    rep.append("read, not pinned by an entry (sha256 printed): "
               + ", ".join(f"{rel} {_sha(rel)}" for rel in UNPINNED_READ))
    se = fr.sidecar_errors(sentences, readings, refusals)
    rep.append(f"O2 sidecar checks on eval: {len(se)} errors" + "".join(f"\n  {e}" for e in se))
    rep.append(f"baseline claims on eval: {sum(len(it.get('claims', [])) for it in readings['items'])}; "
               f"refusal entries: {len(refusals)}")
    rep.append("")

    # --- per-set counts ---------------------------------------------------------------------------------------------
    rep.append("PER-SET OUTCOMES (score.py; 'stated' = at least one claim layer B types). Correctness is not in these "
               "counts: no specialist; the only correctness check is the team's C2 (not yet done).")
    for label, keep in (("all ids", lambda i: True), ("exposed excluded", lambda i: i not in exposed),
                        ("exposed and R2 near-dups excluded", lambda i: i not in exposed and i not in R2_FLAGGED)):
        rep.append(f"  [{label}]")
        for s in SETS:
            ids = [i for i in ev[s] if keep(i)]
            cb = Counter(base[i] for i in ids)
            cp = Counter(prim[i][0] for i in ids)
            same = sum(base[i] == prim[i][0] for i in ids)
            rep.append(f"  set {s} ({len(ids)}): baseline in full {cb[sc.FULL]}, in part {cb[sc.PART]}, none "
                       f"{cb[sc.NONE]} | primary in full {cp[sc.FULL]}, in part {cp[sc.PART]}, none {cp[sc.NONE]} | "
                       f"same outcome {same}/{len(ids)} (agreement, not correctness)")
    rep.append("  set 4: the layer-A format has no narrowing field, so 'in full' on set 4 is an upper bound for "
               "baseline and r1 alike; r1's O1 count (3 in full, 1 in part) differs from the paper's v4.r1.stated (3, "
               "a spec run) by definition (O1_REPRODUCTION.md).")
    rep.append("")

    # --- refusal families -------------------------------------------------------------------------------------------
    rep.append("REFUSAL FAMILIES per set (each its own row, never summed; counts of refusal entries, all ids / exposed "
               "excluded)")
    for s in SETS:
        rep.append(f"  set {s}:")
        for scope in ("whole", "part"):
            for reason in fr.REFUSAL_REASONS:
                n_all = sum(1 for r in refusals if setof[r["id"]] == s and r["scope"] == scope
                            and r["reason"] == reason)
                n_ex = sum(1 for r in refusals if setof[r["id"]] == s and r["scope"] == scope
                           and r["reason"] == reason and r["id"] not in exposed)
                rep.append(f"    {scope:5s} {reason:16s} {n_all} / {n_ex}")
    rep.append("OUR OMISSIONS (gaps in our registry and layer B; never summed with class-of-schemes), per set, all ids "
               "/ exposed excluded:")
    for s in SETS:
        nk = [r for r in refusals if setof[r["id"]] == s and r["reason"] == "no-kind"]
        un = [(it["id"], c["layer_b"]["kind"]) for it in typed["items"] if setof[it["id"]] == s
              for c in it.get("claims", []) if not sc._typed(c)]
        rep.append(f"  set {s}: translator no-kind {len(nk)} / {sum(r['id'] not in exposed for r in nk)}; "
                   f"claims layer B leaves untyped (R1a; the eval analogue of kind-unreachable-under-frozen-layer-B, "
                   f"not adjudicated): class_kind_missing "
                   f"{sum(k == lb.CLASS_MISSING for _, k in un)} / "
                   f"{sum(k == lb.CLASS_MISSING and i not in exposed for i, k in un)}, claim-kind-missing "
                   f"{sum(k == lb.INSTANCE_MISSING for _, k in un)} / "
                   f"{sum(k == lb.INSTANCE_MISSING and i not in exposed for i, k in un)}")
    kinds = Counter(c["layer_b"]["kind"] for it in typed["items"] for c in it.get("claims", []))
    rep.append("  layer-B kinds of the baseline's eval claims: "
               + ", ".join(f"{k} {n}" for k, n in sorted(kinds.items(), key=lambda kv: (-kv[1], kv[0]))))
    rep.append("")

    # --- R6 ---------------------------------------------------------------------------------------------------------
    rep.append("R6 (as printed at freeze): rate A 8/31 = 25.8% on dev, floor 50% (a judgment threshold chosen by the "
               "team, not calibrated): NOT MET. The baseline is UNDERPOWERED; as preregistered, NO language-versus-"
               "reader claim is made, and reading (a) cannot hold. Rate B (probe) 0/15.")
    rep.append("")

    # --- (b) candidates -----------------------------------------------------------------------------------------------
    cand = [i for s in SETS for i in ev[s] if i not in exposed and base[i] != sc.NONE and prim[i][0] == sc.NONE]
    rep.append(f"READING (b) CANDIDATES under C2 (exposed excluded): sentences the baseline states (in full or in "
               f"part) that the primary reader stated none of: {len(cand)} "
               + "(" + ", ".join(f"set {s} {sum(setof[i] == s for i in cand)}" for s in SETS) + ")")
    for i in cand:
        rep.append(f"  set {setof[i]} {i} [{flags(i) or '-'}]: baseline {base[i]}"
                   + (f"; refused parts: {refusal_text(i)}" if refs.get(i) else ""))
        rep.append(f"    sentence: {text[i]}")
        for c in titem[i]["claims"]:
            rep.append(f"    claim: {_claim_line(c)}")
    # Typing-version check (reported only; R4a fixes r1's typing as layer_b_v4_r1.json and that count stands).
    r1_now = lb.apply(_json(B / "later_readings" / "readings_v4_r1.json"))
    r1_old = {e["id"]: e for e in _json(B / "later_readings" / "layer_b_v4_r1.json")["items"]}
    moved = [(e["id"], [c["layer_b"]["kind"] for c in r1_old[e["id"]].get("claims", [])],
              [c["layer_b"]["kind"] for c in e.get("claims", [])]) for e in r1_now["items"]
             if [c["layer_b"]["kind"] for c in e.get("claims", [])]
             != [c["layer_b"]["kind"] for c in r1_old[e["id"]].get("claims", [])]]
    r1_now_out = {e["id"]: sc.outcome_layer_a(e) for e in r1_now["items"]}
    rep.append(f"TYPING-VERSION CHECK (reported only; R4a's typed file stands): r1's set 4 readings re-typed by the "
               f"layer B that typed the baseline give a different kind on {len(moved)} items:")
    for i, old, now in moved:
        rep.append(f"  {i}: layer_b_v4_r1.json {old} -> frozen layer B {now}; r1 outcome "
                   f"{prim[i][0]} -> {r1_now_out[i]}"
                   + ("; a reading (b) candidate above" if i in cand else "")
                   + ("" if i not in exposed else "; exposed"))
    cand_same = [i for i in cand if setof[i] == "4" and r1_now_out[i] != sc.NONE]
    rep.append(f"  reading (b) candidates of set 4 that r1 states under the frozen layer B: {len(cand_same)}"
               + (" (" + ", ".join(cand_same) + ")" if cand_same else ""))
    stated_other = [i for s in SETS for i in ev[s] if i not in exposed and base[i] != sc.NONE
                    and prim[i][0] != sc.NONE]
    rep.append(f"baseline-stated sentences the primary reader also stated (exposed excluded): {len(stated_other)}"
               + "".join(f"\n  set {setof[i]} {i}: baseline {base[i]} {bkinds(i)} / primary {prim[i][0]} "
                         f"{pkinds.get(i, [])}" for i in stated_other))
    rep.append("")

    # --- class count ------------------------------------------------------------------------------------------------
    rep.append("MODEL-FREE CLASS COUNT (sentences with a class-of-schemes refusal; exposed excluded). A POOR proxy for "
               f"the reader's class scope, NOT a standalone measure of the language gap: on dev the same refusal caught "
               f"{DEV_RECALL}/{DEV_TAGGED} of the primary reader's class sentences and flagged {DEV_FALSE_FLAGS} the "
               f"reader did not tag (freeze entry; freeze relabel entry item 2).")
    for group, ss in (("sets 1-3", "123"), ("set 4 (r1 scope class; reported apart)", "4")):
        ids = [i for s in ss for i in ev[s] if i not in exposed]
        bc = [i for i in ids if i in class_ref]
        rc = [i for i in ids if tag[i]]
        rep.append(f"  {group}: baseline class-of-schemes {len(bc)} of {len(ids)} | primary reader class tag "
                   f"{len(rc)} | both {len(set(bc) & set(rc))} | dev recall {DEV_RECALL}/{DEV_TAGGED}, dev false "
                   f"flags {DEV_FALSE_FLAGS}")
        for s in ss:
            sid = [i for i in ev[s] if i not in exposed]
            rep.append(f"    set {s}: baseline class {sum(i in class_ref for i in sid)}, reader tag "
                       f"{sum(tag[i] for i in sid)}, both {sum(i in class_ref and tag[i] for i in sid)}")
        rep.append("    baseline class, reader not: " + (", ".join(i for i in bc if not tag[i]) or "none"))
        rep.append("    reader class, baseline not: " + (", ".join(
            f"{i} [{next((r['reason'] for r in refs.get(i, []) if r['scope'] == 'whole'), bshort(i))}]"
            for i in rc if i not in class_ref) or "none"))
        bc2 = [i for i in bc if i not in R2_FLAGGED]
        rep.append(f"    without the R2 near-dups: baseline class {len(bc2)}")
    rep.append("")

    # --- excluded row -----------------------------------------------------------------------------------------------
    rep.append("EXCLUDED: the 10 exposed ids (R2b), run and shown, left out of the floor, readings (a)/(b) and the "
               "class count")
    for i in sorted(exposed, key=lambda x: (setof[x], x)):
        rep.append(f"  set {setof[i]} {i} [{flags(i)}]: baseline {base[i]} {bkinds(i)}"
                   + (f" refusals: {refusal_text(i)}" if refs.get(i) else "")
                   + f" | primary {prim[i][0]} {pkinds.get(i, [])} | reader class tag {'yes' if tag[i] else 'no'}")
    cx = Counter(base[i] for i in exposed)
    rep.append(f"  excluded totals: baseline in full {cx[sc.FULL]}, in part {cx[sc.PART]}, none {cx[sc.NONE]}; "
               f"class-of-schemes {sum(i in class_ref for i in exposed)}; would-be (b) candidates "
               f"{sum(base[i] != sc.NONE and prim[i][0] == sc.NONE for i in exposed)}")
    rep.append("")

    # --- per-sentence table -----------------------------------------------------------------------------------------
    rep.append("PER-SENTENCE TABLE: set | id | flags | baseline outcome | baseline refusals (scope reason (rule)) | "
               "baseline kinds | primary outcome | primary in-part conditions | primary kinds | same outcome | "
               "reader class tag")
    for s in SETS:
        for i in ev[s]:
            rep.append(" | ".join([s, i, flags(i) or "-", base[i], refusal_text(i) or "-",
                                   ",".join(bkinds(i)) or "-", prim[i][0],
                                   ("; ".join(prim[i][1]) if prim[i][0] == sc.PART else "") or "-",
                                   ",".join(pkinds.get(i, [])) or "-",
                                   "yes" if base[i] == prim[i][0] else "no", "yes" if tag[i] else "no"]))
    return "\n".join(rep) + "\n"


def main(argv: list[str]) -> int:
    text = build()
    if "--check" in argv:
        same = REPORT.exists() and REPORT.read_text(encoding="utf-8") == text
        print("eval/report.txt is up to date" if same else "eval/report.txt differs")
        return 0 if same else 1
    REPORT.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
