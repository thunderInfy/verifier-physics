"""Harness controls C1-C5 of PREREG-S section 8 (with the team's decided changes), on the population of
`fresh-writer/population.txt` (the frozen arm S tree, read only, as its data/ and controls-v3c/). In this tree
everything goes to this tree's controls-v4/ (CTRL); arm S's v3c, v3b, v3 and v2 runs stay in fresh-writer/harness/,
and COMPARE.md compares against arm S's v3c runs (PREV, the comparator of this tree, read only).

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/harness/controls.py map        # controls-v4/population_map.json
  uv run python research/next-paper/seeded-referee/harness/controls.py expect     # controls-v4/c1_expected.json
  uv run python research/next-paper/seeded-referee/harness/controls.py build      # controls-v4/c*_statements.json
  uv run python research/next-paper/seeded-referee/harness/controls.py run C1 [--heartbeats N]
  uv run python research/next-paper/seeded-referee/harness/controls.py compare    # controls-v4/COMPARE.md

map      Each row of population.txt (`<store unit id> :: <stratum> :: <check> :: <verdict>`) to the one harness unit
         key (`uid #ci`, data/store_units.json) with that uid, check and verdict, stratum lmp_claim iff the claim is
         local_max_principle_under_cfl decided by tvd_harten. A row with no key or several stops the script (exit 1).
         Each row's copies are mapped the same way, and the stager's input key of every unit and copy is computed
         (v3: select_pilot.input_sha256 itself). It stops (exit 1) unless every row's key equals population.txt's
         last column byte for byte, no copy has another writer input, and the stager stages exactly one input per
         row.
expect   The expected C1 label of every population unit, from population.txt and the rules of PREREG-S section 7
         as the team decided them (per-direction scoring), written BEFORE any C1 run (RULES below).
build    The fresh statements of each control:
           C1 store-as-fresh: the store's text at the pin; the 2 lmp_claim units their pre-fix text;
           C2 reference-as-fresh: the reference;
           C3 the layer-matched mutants of controls/c3_expected.json (c3.py, committed before the run);
           C4 the paraphrases of controls/c4_paraphrases.json (written by hand before the run);
           C5 the two local-maximum-principle units, pre-fix and fixed text.
run      equiv.py on one control -> controls/<c>_equiv[_2N].json (+ _errors).
compare  expected vs got, unit by unit, for every control run present -> controls/COMPARE.md.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import leanrun  # noqa: E402
import store_units as SU  # noqa: E402

CTRL = HERE / "controls-v4"          # this tree's own outputs (arm S's v3c, v3b, v3 stay in the frozen fresh-writer/)
PREV = SU.FW_HARNESS / "controls-v3c"  # (frozen, read only) COMPARE.md lists every outcome change against these runs
PREV_NAME: dict = {}                 # v3c already has v4's C4 item names (v3b's " rank 1" rename is behind it)
DATA = SU.FW_HARNESS / "data"          # (frozen, read only)
POP = SU.FW / "population.txt"         # (frozen, read only)
LMP = "local_max_principle_under_cfl"
RANGE_CHECKS = ("positivity", "tvd_harten", "tv_increase", "max_principle_violation")

RULES = """C1 expected label, from population.txt and PREREG-S section 7 with the team's decided changes:
- range-keyed unit (check positivity, tvd_harten, tv_increase or max_principle_violation, stratum not lmp_claim):
  the store text has `0 < lam` on a claimed range that contains nu = 0 (R2 deletes it in the reference), so
  - VERIFIED, not lam_pole: MISMATCH weaker (the store leaves out lam = 0);
  - VERIFIED, lam_pole: POLE-ONLY if the range's lower end is 0 (the gap is lam = 0 only), else MISMATCH weaker
    (the gap also covers nu < 0: u20);
  - REFUTED, not lam_pole: OS-PROVED (stronger: a counterexample with lam > 0, which the store's accepted
    refutation shows exists);
  - REFUTED, lam_pole: POLE-ONLY if the range's lower end is 0, else OS-PROVED;
- lmp_claim: the pre-fix text (`0 < lam`): MISMATCH weaker;
- every other unit: the store text is the reference (R3): MATCH.
lam_pole is population.txt's column; the range is the spec's positive_cfl / tvd_cfl (data/references.json)."""


def dump(o) -> str:
    return json.dumps(o, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def population(path: Path = POP) -> list[dict]:
    rows = []
    for line in path.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        c = [x.strip() for x in line.split(" | ")]
        uid, stratum, check, verdict = [x.strip() for x in c[0].split(" :: ")]
        rows.append({"unit_id": c[0], "uid": uid, "stratum": stratum, "check": check, "verdict": verdict,
                     "rank": int(c[2]), "target": None if c[4] == "no" else c[4], "lam_pole": c[5] == "yes",
                     "nu0_pole": None if c[6] == "no" else c[6], "claims": c[7], "theorems": c[8].split(),
                     "copies": [] if c[9] == "-" else [x.strip() for x in c[9].split(" ; ")],
                     "input_sha256": c[10] if len(c) > 10 else None})
    return rows


def units() -> list[dict]:
    return json.loads(SU.OUT.read_text())["units"]


def refs() -> dict:
    return json.loads((DATA / "references.json").read_text())["references"]


def key_of(us: list[dict], uid: str, stratum: str, check: str, verdict: str) -> list[str]:
    lmp = stratum == "lmp_claim"
    return sorted(u["key"] for u in us if u["uid"] == uid and u["lean_check"] == check and u["verdict"] == verdict
                  and not u.get("variant") and not u["multi"]
                  and (u["claim"] == LMP and u["lean_check"] == "tvd_harten") == lmp)


def build_map() -> tuple[dict, list[str]]:
    import stage_writer as SW
    us, rf = units(), refs()
    rows = population()
    out, bad = {}, []
    for r in rows:
        ks = key_of(us, r["uid"], r["stratum"], r["check"], r["verdict"])
        if len(ks) != 1:
            bad.append(f"{r['unit_id']}: {len(ks)} keys {ks}")
            continue
        cps = {}
        for c in r["copies"]:
            ck = key_of(us, c, r["stratum"], r["check"], r["verdict"])
            cps[c] = ck[0] if len(ck) == 1 else None
            if len(ck) != 1:
                bad.append(f"{r['unit_id']}: copy {c}: {len(ck)} keys {ck}")
        out[r["unit_id"]] = {"key": ks[0], "stratum": r["stratum"], "lam_pole": r["lam_pole"],
                             "target": r["target"], "copies": cps, "population_input_sha256": r["input_sha256"]}
    keys = [v["key"] for v in out.values()]
    if len(set(keys)) != len(keys):
        bad.append("two population units map to one key")
    if not bad:
        allk = sorted(set(keys) | {k for v in out.values() for k in v["copies"].values() if k})
        specs = SW.B.sign_cover().unit_specs({SW.ref_uid(k) for k in allk})
        ik = {k: SW.input_key(rf[k], specs[SW.ref_uid(k)]) for k in allk}
        for u, v in out.items():
            v["input_sha256"] = ik[v["key"]]
            v["copies_distinct_input"] = sorted(c for c, k in v["copies"].items() if ik[k] != ik[v["key"]])
            v["input_sha256_agrees"] = v["population_input_sha256"] == ik[v["key"]]
            if not v["input_sha256_agrees"]:       # v3: the stager's key is select_pilot's; a row must match by sha
                bad.append(f"{u}: stager input sha {ik[v['key']][:12]} != population.txt {v['population_input_sha256']}")
            if v["copies_distinct_input"]:
                bad.append(f"{u}: copies with another writer input {v['copies_distinct_input']}")
        man = SW.manifest(allk, rf, specs)
        if len(man["ids"]) != len(out):
            bad.append(f"the stager stages {len(man['ids'])} distinct inputs for the {len(allk)} keys, "
                       f"population.txt has {len(out)} units")
    return out, bad


def expected_label(r: dict, pre_fix: bool, lam_pole: bool) -> tuple[str, str | None, str]:
    """RULES applied to one unit whose fresh statement is the store's text (or, pre_fix, an lmp pre-fix text)."""
    if pre_fix:
        return "MISMATCH", "weaker", "lmp_claim, pre-fix text"
    if r["lean_check"] in RANGE_CHECKS and r.get("range") and r["changes"]:
        lo = r["range"][0]
        pole_only = lam_pole and lo == "0"
        why = f"range-keyed {r['verdict']}, lam_pole {lam_pole}, range [{lo}, {r['range'][1]}]"
        if r["verdict"] == "VERIFIED":
            return ("POLE-ONLY", None, why) if pole_only else ("MISMATCH", "weaker", why)
        return ("POLE-ONLY", None, why) if pole_only else ("OS-PROVED", "stronger", why)
    return "MATCH", None, "store text = reference (R3)"


def expected_c1(mp: dict) -> dict:
    rf = refs()
    out = {}
    for uid, v in sorted(mp.items()):
        lab, d, why = expected_label(rf[v["key"]], v["stratum"] == "lmp_claim", v["lam_pole"])
        out[uid] = {"key": v["key"], "label": lab, "direction": d, "why": why}
    return out


def expected_d1() -> dict:
    """The same rules over the 123-unit self-test (every non-system store unit and the 2 pre-fix texts); lam_pole
    from the pinned writer's text (build_10ii.divides_by_lam), as population.txt's column is not there."""
    rf = refs()
    out = {}
    for u in units():
        if u["multi"]:
            continue
        base = u["key"].removesuffix(" pre-fix")
        r = rf[base]
        lab, d, why = expected_label(r, bool(u.get("variant")),
                                     SU.B.divides_by_lam(r["source_statement"]))
        out[u["key"]] = {"key": base, "label": lab, "direction": d, "why": why}
    return out


# ---------------------------------------------------------------- statements

def c1_statements(mp: dict) -> tuple[dict, dict]:
    us = {u["key"]: u for u in units()}
    stm, ids = {}, {}
    for uid, v in sorted(mp.items()):
        k = v["key"]
        src = us[k + " pre-fix"] if v["stratum"] == "lmp_claim" else us[k]
        stm[uid] = {"statement": src["statement"], "notes": "pre-fix text" if src.get("variant") else "store text"}
        ids[uid] = k
    return stm, ids


def c2_statements(mp: dict) -> tuple[dict, dict]:
    rf = refs()
    return ({uid: {"statement": rf[v["key"]]["statement"], "notes": "the reference"} for uid, v in mp.items()},
            {uid: v["key"] for uid, v in mp.items()})


def c5_statements() -> tuple[dict, dict, dict]:
    us = {u["key"]: u for u in units()}
    keys = sorted(u["key"] for u in us.values() if u["claim"] == LMP and u["lean_check"] == "tvd_harten"
                  and not u.get("variant"))
    stm, ids, exp = {}, {}, {}
    for k in keys:
        for v, lab in (("pre-fix", ("MISMATCH", "weaker")), ("fixed", ("MATCH", None))):
            sid = f"{k} :: {v}"
            src = us[k + " pre-fix"] if v == "pre-fix" else us[k]
            stm[sid] = {"statement": src["statement"], "notes": f"the {v} text"}
            ids[sid] = k
            exp[sid] = {"key": k, "label": lab[0], "direction": lab[1],
                        "why": "pre-fix: `0 < lam` on a range with lo = 0, witness lam = 0" if v == "pre-fix"
                        else "fixed text = reference"}
    return stm, ids, exp


def c1u(mp: dict) -> tuple[dict, dict, dict]:
    """C1 on the population unfolded by writer input (item 4): every row, plus every folded copy whose writer input
    differs from its row's, as a unit of its own (`<copy uid> :: <stratum> :: <check> :: <verdict>`), its store text
    as the fresh statement, its expected label by the same RULES (lam_pole of its row)."""
    stm, ids = c1_statements(mp)
    exp = json.loads((CTRL / "c1_expected.json").read_text())["units"]
    exp = dict(exp)
    us, rf = {u["key"]: u for u in units()}, refs()
    for uid, v in sorted(mp.items()):
        rest = uid.split(" :: ", 1)[1]
        for c in v.get("copies_distinct_input", []):
            k = v["copies"][c]
            cid = f"{c} :: {rest}"
            stm[cid] = {"statement": us[k]["statement"], "notes": "store text (a folded copy, distinct input)"}
            ids[cid] = k
            lab, d, why = expected_label(rf[k], False, v["lam_pole"])
            exp[cid] = {"key": k, "label": lab, "direction": d, "why": why + "; a copy of " + uid}
    return stm, ids, exp


def from_expected(path: Path) -> tuple[dict, dict, dict]:
    e = json.loads(path.read_text())["items"]
    return ({k: {"statement": v["statement"], "notes": v.get("rule", "")} for k, v in e.items()},
            {k: v["key"] for k, v in e.items()},
            {k: {"key": v["key"], "label": v["label"], "direction": v.get("direction"), "why": v.get("rule", "")}
             for k, v in e.items()})


def build() -> None:
    mp = json.loads((CTRL / "population_map.json").read_text())["units"]
    exp1 = json.loads((CTRL / "c1_expected.json").read_text())["units"]
    s, i = c1_statements(mp)
    write("c1", s, i, exp1)
    s, i = c2_statements(mp)
    write("c2", s, i, {u: {"key": v["key"], "label": "MATCH", "direction": None, "why": "reference"}
                       for u, v in mp.items()})
    s, i, e = c5_statements()
    write("c5", s, i, e)
    if any(v.get("copies_distinct_input") for v in mp.values()):
        write("c1u", *c1u(mp))
    for c, f in (("c3", "c3_expected.json"), ("c4", "c4_paraphrases.json")):
        if (CTRL / f).is_file():
            write(c, *from_expected(CTRL / f))
    # the 123-unit self-test (dry run D1 of the first harness): store text of every non-system unit and the 2
    # pre-fix texts, keyed by unit key
    us = units()
    write("d1", {u["key"]: {"statement": u["statement"], "notes": "store text"} for u in us if not u["multi"]},
          {u["key"]: u["key"].removesuffix(" pre-fix") for u in us if not u["multi"]}, expected_d1())


def write(c: str, stm: dict, ids: dict, exp: dict | None) -> None:
    (CTRL / f"{c}_statements.json").write_text(dump(stm))
    (CTRL / f"{c}_ids.json").write_text(dump(ids))
    if exp is not None and c not in ("c1", "c3", "c4"):
        (CTRL / f"{c}_expected_labels.json").write_text(dump(exp))
    print(f"{c}: {len(stm)} statements")


def run(c: str, heartbeats: int) -> int:
    import equiv
    suffix = "" if heartbeats == leanrun.HEARTBEATS else f"_{heartbeats // leanrun.HEARTBEATS}N"
    n = c.lower()
    return equiv.main(["--statements", str(CTRL / f"{n}_statements.json"), "--ids", str(CTRL / f"{n}_ids.json"),
                       "--out", str(CTRL / f"{n}_equiv{suffix}.json"),
                       "--errors", str(CTRL / f"{n}_errors{suffix}.json"), "--heartbeats", str(heartbeats)])


def expected_of(c: str) -> dict | None:
    if c == "c1":
        return json.loads((CTRL / "c1_expected.json").read_text())["units"]
    if c in ("c3", "c4"):
        f = CTRL / ("c3_expected.json" if c == "c3" else "c4_paraphrases.json")
        return from_expected(f)[2] if f.is_file() else None
    f = CTRL / f"{c}_expected_labels.json"
    return json.loads(f.read_text()) if f.is_file() else None


def compare_one(exp: dict, got: dict) -> list[dict]:
    rows = []
    for k in sorted(set(exp) | set(got["units"])):
        e, g = exp.get(k, {}), got["units"].get(k, {})
        ok = (e.get("label"), e.get("direction")) == (g.get("outcome"), g.get("direction"))
        rows.append({"id": k, "expected": e.get("label"), "exp_dir": e.get("direction"), "got": g.get("outcome"),
                     "got_dir": g.get("direction"), "agree": ok, "why": e.get("why", "")})
    return rows


def prev_and_perm(c: str, g: dict, g2: dict | None) -> list[str]:
    """(v3c) Outcome or direction changes against PREV's run of the same control (unit by unit, at N and at 2N), and
    every planned σ with Lean's answer for perm_σ (and the three others) at N and at 2N."""
    L = []
    for tag, mine, f in (("N", g, PREV / f"{c}_equiv.json"), ("2N", g2, PREV / f"{c}_equiv_2N.json")):
        if mine is None or not f.is_file():
            continue
        old = {PREV_NAME.get(c, lambda k: k)(k): u for k, u in json.loads(f.read_text())["units"].items()}
        ch = [f"{k}: {old.get(k, {}).get('outcome')} {old.get(k, {}).get('direction') or ''} -> {u['outcome']} "
              f"{u.get('direction') or ''}" for k, u in mine["units"].items()
              if (u["outcome"], u.get("direction")) != (old.get(k, {}).get("outcome"), old.get(k, {}).get("direction"))]
        L += [f"Against {PREV.name} at {tag}: {len(ch)} outcome or direction changes" + (": " + "; ".join(ch) if ch
                                                                                      else ""), ""]
    rows = []
    for k, u in sorted(g["units"].items()):
        for s, v in u.get("perm", {}).items():
            v2 = (g2 or {}).get("units", {}).get(k, {}).get("perm", {}).get(s)
            rows.append((k, s, v, v2))
    if rows:
        n = sum(1 for _, _, v, _ in rows if v.get("perm"))
        n2 = sum(1 for _, _, _, v2 in rows if v2 and v2.get("perm"))
        L += [f"perm_σ: {len(rows)} planned σ, proved {n} at N" + (f", {n2} at 2N" if g2 else ""), "",
              "| unit | σ | perm N | incA incB eqA N | perm 2N | outcome |", "|---|---|---|---|---|---|"]
        yn = {True: "yes", False: "no", None: "-"}
        L += [f"| {k} | {s} | {yn[v.get('perm')]} | {' '.join(yn[v.get(o)] for o in ('incA', 'incB', 'eqA'))}"
              f"{' (not stated)' if 'not_stated' in v else ''} | {yn[v2.get('perm') if v2 else None]} | "
              f"{g['units'][k]['outcome']} |" for k, s, v, v2 in rows]
        L.append("")
    return L


def compare() -> int:
    import report
    L = ["# Controls: expected vs got (generated by `controls.py compare`; do not edit)", ""]
    for c in ("c1", "c1u", "c2", "c3", "c4", "c5", "d1"):
        got = CTRL / f"{c}_equiv.json"
        if not got.is_file():
            continue
        g = json.loads(got.read_text())
        L += [f"## {c.upper()}", "", f"Counts at N: {g['counts']}", ""]
        g2 = CTRL / f"{c}_equiv_2N.json"
        if g2.is_file():
            g2 = json.loads(g2.read_text())
            ch = [k for k in g["units"] if (g["units"][k]["outcome"], g["units"][k].get("direction")) !=
                  (g2["units"].get(k, {}).get("outcome"), g2["units"].get(k, {}).get("direction"))]
            L += [f"2N ({g2['heartbeats']} heartbeats): {len(ch)} outcome changes" +
                  (": " + "; ".join(ch) if ch else ""), ""]
        else:
            L += ["2N: not run", ""]
        L += prev_and_perm(c, g, g2 if isinstance(g2, dict) else None)
        exp = expected_of(c)
        if exp is None:
            L += ["(no expected list)", ""]
            continue
        rows = compare_one(exp, g)
        bad = [r for r in rows if not r["agree"]]
        L += [f"Agree: {len(rows) - len(bad)} of {len(rows)}", "",
              "| unit | expected | got | agree |", "|---|---|---|---|"]
        L += [f"| {report.short(r['id'])} | {r['expected']} {r['exp_dir'] or ''} | {r['got']} {r['got_dir'] or ''} | "
              f"{'yes' if r['agree'] else '**NO**'} |" for r in sorted(rows, key=lambda r: (r["agree"], r["id"]))]
        L.append("")
    (CTRL / "COMPARE.md").write_text("\n".join(L) + "\n")
    print(f"wrote {CTRL / 'COMPARE.md'}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=["map", "expect", "build", "run", "compare"])
    ap.add_argument("control", nargs="?", choices=["C1", "C1U", "C2", "C3", "C4", "C5", "D1"])
    ap.add_argument("--heartbeats", type=int, default=leanrun.HEARTBEATS)
    a = ap.parse_args(argv)
    CTRL.mkdir(exist_ok=True)
    if a.what == "map":
        mp, bad = build_map()
        if bad:
            print("STOP: the population does not map one to one onto harness units:")
            print("\n".join(bad))
            return 1
        (CTRL / "population_map.json").write_text(dump({"population_sha256": sha256(POP.read_bytes()),
                                                         "units": mp}))
        distinct = sum(len(v["copies_distinct_input"]) for v in mp.values())
        agree = sum(v["input_sha256_agrees"] for v in mp.values())
        print(f"{len(mp)} units mapped one to one; {agree} of {len(mp)} match population.txt's input sha256; "
              f"{sum(len(v['copies']) for v in mp.values())} folded copies, {distinct} of them a distinct writer input")
        return 0
    if a.what == "expect":
        mp = json.loads((CTRL / "population_map.json").read_text())
        exp = expected_c1(mp["units"])
        counts = {}
        for v in exp.values():
            lab = v["label"] + (f" {v['direction']}" if v["direction"] else "")
            counts[lab] = counts.get(lab, 0) + 1
        (CTRL / "c1_expected.json").write_text(dump({"population_sha256": mp["population_sha256"], "rules": RULES,
                                                      "counts": counts, "units": exp}))
        print(f"C1 expected: {counts}")
        return 0
    if a.what == "build":
        build()
        return 0
    if a.what == "run":
        return run(a.control, a.heartbeats)
    return compare()


if __name__ == "__main__":
    sys.exit(main())
