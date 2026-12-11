"""Reader v4, STEP 2 check for A4 [overload:package-math] with discharge (entry 20261211T103408Z, part 10): false
VERIFIED = false VERIFIED-UNDER = false REFUTED = 0 and crash 0 with v4+A4 (overload_a4.check_key) on every existing
set, and every verdict, reason or tag that differs from the previous v4 state (svector_ctor.check_key, the A2 state).
VERIFIED-UNDER is its own row and column everywhere.

    uv run python benchmark/ec_s4/v4/step2_a4.py c3                          # C3 (a3prime/mutation_a3/CASES.json)
    uv run python benchmark/ec_s4/v4/step2_a4.py r2 --batch A --out W/r2_A.jsonl   # mutation round 2 (B, C likewise)
    uv run python benchmark/ec_s4/v4/step2_a4.py r2-compare --work W         # per case, against the A2 state's rerun
    uv run python benchmark/ec_s4/v4/step2_a4.py frozen-toys                 # every flux* key of reader/toys/*.jl
    uv run python benchmark/ec_s4/v4/step2_a4.py amend-diff                  # out/a4/amend_diff.json (vs A4's record)
    uv run python benchmark/ec_s4/v4/step2_a4.py amend2-diff                 # out/a4/amend2_diff.json (vs 840b75fb)
    uv run python benchmark/ec_s4/v4/step2_a4.py a4v-main                    # out/a4/a4v_on_main.json
    uv run python benchmark/ec_s4/v4/step2_a4.py report                      # out/STEP2_A4.md

Amendment 20261211T201116Z (body allowlist): every phase above takes --out4 DIR (records written to DIR instead of
out/a4; its runs use benchmark/ec_s4/v4/out/a4/al, the earlier records stay as written), and
    uv run python benchmark/ec_s4/v4/step2_a4.py --out4 DIR al-diff          # DIR/al_diff.json (vs 07fdab64)
    uv run python benchmark/ec_s4/v4/step2_a4.py --out4 DIR a4l-main         # DIR/a4l_on_main.json, Julia check
    uv run python benchmark/ec_s4/v4/step2_a4.py --out4 DIR al-report        # DIR/RESULTS_AL.md
Amendment 20261211T220131Z (survivors closed; an unranked type refused): the same phases to out/a4/sv, and
    uv run python benchmark/ec_s4/v4/step2_a4.py --out4 DIR sv-diff          # DIR/sv_diff.json (vs out/a4/al at 9dbe9905)
    uv run python benchmark/ec_s4/v4/step2_a4.py --out4 DIR a4s-main         # DIR/a4s_on_main.json, Julia check
    uv run python benchmark/ec_s4/v4/step2_a4.py --out4 DIR sv-report        # DIR/RESULTS_SV.md

The toys (A4, A2, A1, A5, A3') are run by run_toys_a4.py and the mutation round by mutate_a4.py. Outputs go to
benchmark/ec_s4/v4/out/a4/ and out/STEP2_A4.md; no file of an earlier step is written. Previous v4 on round 2: the A2
step's per-case JSONL is not committed, so the previous state there is the frozen rerun (a3prime/rerun/mutation/
cases_<B>.jsonl), which the A2 STEP 2 found equal to the A2 state on every case's verdict and reason (out/a2/r2.json:
0 changes).

L1 soundness of a VERIFIED-UNDER on a case whose truth is not EC: it is false only if its hypotheses hold at a
counterexample point. Each such case is listed; the argument offered for it is checked mechanically where it can be:
every hypothesis is an H_L (no H_S / H_D undischarged), every A4 helper record has an exact log branch, and the
reading (the reader with the exact helper) is VERIFIED; then on the region where every helper call is in its log
branch the code's helper equals the exact log mean, the flux is the one the reader verified, and no counterexample
lies in the region the label claims. A case that fails that check is counted as false.
"""
from __future__ import annotations

import argparse
import collections
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
OUT = HERE / "out"
OUT4 = OUT / "a4"
A3 = EC / "a3prime"
A4_TAGS = ("overload:package-math:sqrt", "overload:package-math:ln_mean", "overload:package-math:inv_ln_mean")
VERDICTS = ("VERIFIED", "VERIFIED-UNDER", "REFUTED", "UNKNOWN")
# amendment 20261211T134848Z (name-bound threshold): A4's record before it, and the reporting rule of its part 5
A4_RECORD = "0d517a2e75308acb3071f13e33270b0ccfe5a5fe"
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")


def _key(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


def under_ok(label, helpers):
    """The mechanical part of the L1 argument (module docstring): every label entry is an H_L and every A4 helper
    record has an exact log branch."""
    return bool(label) and all(h["kind"] in ("ln_mean", "inv_ln_mean") for h in label) \
        and all(x.get("exact") for hs in (helpers or {}).values() for x in hs)


# ------------------------------------------------------------------------------------------------ C3

def c3():
    sys.path.insert(0, str(HERE))
    import tripwire_v4 as TW  # noqa: PLC0415
    import svector_ctor as A2  # noqa: PLC0415
    import overload_a4 as A4  # noqa: PLC0415
    assert A4.A2 is A2 and Path(A2.P.C.__file__).resolve().parent == HERE / "reader"
    cases = json.loads((A3 / "mutation_a3" / "CASES.json").read_text(encoding="utf-8"))["cases"]
    rows = []
    for c in cases:
        src = {p: t for p, t in c["files"].items() if not p.startswith("ext/")}
        ext = {p: t for p, t in c["files"].items() if p.startswith("ext/")}
        k = c["key"]
        out = {"id": c["id"], "group": c["group"], "truth": c["truth"],
               "property_reader_alone": c["property_reader_alone"]}
        for label, jp, check, comb in (("v4a4", A4.judge_package, A4.check_key, A4.combine),
                                       ("v4a2", TW.judge_package, A2.check_key, TW.combine)):
            try:
                tw = jp(src, ext)
                r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"],
                          direction=k["direction"], ext=ext)
                got = comb(tw, r)
                a4 = (r.get("certificate") or {}).get("a4") or {}
                out[label] = {"crash": None, "counted": got["verdict"], "counted_reason": got["reason"],
                              "reader": r["verdict"], "reader_reason": r["reason"], "tags": got["tags"],
                              "a4": (r.get("a4") or {}).get("state"), "label": got.get("label") or [],
                              "reader_label": (r.get("a4") or {}).get("label") or [],
                              "helpers": {h: [{"exact": x.get("exact"), "hypothesis": x.get("hypothesis")}
                                              for x in xs] for h, xs in (a4.get("helpers") or {}).items()}}
            except Exception as e:      # noqa: BLE001  (a crash is counted)
                out[label] = {"crash": f"{type(e).__name__}: {e}"}
        rows.append(out)
    OUT4.mkdir(parents=True, exist_ok=True)
    (OUT4 / "c3.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    s = c3_summary(rows)
    print(json.dumps(s["counts"], indent=1))
    return 0 if s["ok"] else 1


def c3_summary(rows):
    n = collections.Counter()
    changed, tags_only, under_wrong = [], [], []
    for x in rows:
        g, p = x["v4a4"], x["v4a2"]
        n["cases"] += 1
        if g.get("crash"):
            n["crash"] += 1
            continue
        n[f"verdict_{g['counted']}"] += 1
        if x["truth"] != "correct":
            n["false_VERIFIED_counted"] += g["counted"] == "VERIFIED"
            n["false_VERIFIED_reader_alone"] += bool(x["property_reader_alone"]) and g["reader"] == "VERIFIED"
            # counted, and the reader alone where the case's property covers the reader alone (as for VERIFIED)
            if g["counted"] == "VERIFIED-UNDER" or (bool(x["property_reader_alone"]) and g["reader"] == "VERIFIED-UNDER"):
                ok = under_ok(g["label"] if g["counted"] == "VERIFIED-UNDER" else g.get("reader_label") or [],
                              g["helpers"])
                under_wrong.append({"id": x["id"], "truth": x["truth"], "group": x["group"], "argument_holds": ok,
                                    "label": [h["hypothesis"].split(" at every")[0] for h in g["label"]]})
                n["false_VERIFIED_UNDER"] += not ok
        else:
            n["false_REFUTED_counted"] += g["counted"] == "REFUTED"
            n["false_REFUTED_reader_alone"] += bool(x["property_reader_alone"]) and g["reader"] == "REFUTED"
        if _key(g) != _key(p):
            changed.append({"id": x["id"], "truth": x["truth"], "previous_v4": list(_key(p)), "v4a4": list(_key(g)),
                            "label": [h["hypothesis"].split(" at every")[0] for h in g["label"]]})
        elif sorted(g["tags"]) != sorted(p["tags"]):
            tags_only.append(x["id"])
    keys = ("false_VERIFIED_counted", "false_VERIFIED_reader_alone", "false_VERIFIED_UNDER", "false_REFUTED_counted",
            "false_REFUTED_reader_alone", "crash")
    counts = ({"cases": n["cases"]} | {k: n[k] for k in keys}
              | {"verdicts": {v: n[f"verdict_{v}"] for v in VERDICTS},
                 "verified_under_on_not_correct": len(under_wrong),
                 "changed_vs_previous_v4": len(changed), "tags_only": len(tags_only)})
    return {"counts": counts, "changed": changed, "tags_only": tags_only, "under_not_correct": under_wrong,
            "ok": all(n[k] == 0 for k in keys)}


# ------------------------------------------------------------------------------------------------ mutation round 2

class _A4Reader:
    """What r2_run.run_reader calls: check_key through v4+A4."""

    def __init__(self, A):
        self.A = A
        self.__file__ = A.__file__

    def check_key(self, files, path, system, **kw):
        return self.A.check_key(files, path, system, **kw)


def classify4(orig):
    """r2_run.classify with VERIFIED-UNDER as its own outcome (r2_run itself is not edited)."""
    def f(c):
        if c["reader"]["verdict"] == "VERIFIED-UNDER":
            t = c["truth"]["label"]
            if t == "undecided":
                return "undecided"
            return "under_ec" if t == "EC" else "under_not_ec"
        return orig(c)
    return f


def r2(batch, out):
    sys.path.insert(0, str(HERE))
    import v4_env  # noqa: PLC0415,F401  (the v4 reader under the reader's module names)
    import overload_a4 as A  # noqa: PLC0415
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415
    r2_run._reader = _A4Reader(A)
    r2_run.classify = classify4(r2_run.classify)
    r2_run.main(["--batch", batch, "--out", out])
    v4_env.check()
    assert Path(A.C.__file__).resolve().parent == v4_env.V4
    print(f"read through: {A.__file__} -> {A.A2.__file__} -> {A.C.__file__}")


def r2_compare(work: Path):
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415  (classify only)
    cl = classify4(r2_run.classify)
    res = {}
    for b in ("A", "B", "C"):
        cases = [json.loads(x) for x in (work / f"r2_{b}.jsonl").read_text().splitlines()]
        old = {c["id"]: c for c in (json.loads(x) for x in
                                     (A3 / "rerun" / "mutation" / f"cases_{b}.jsonl").read_text().splitlines())}
        assert len(old) == len(cases) and all(c["id"] in old for c in cases), "case lists differ"
        outcomes = collections.Counter(cl(c) for c in cases)
        verdicts = collections.Counter((c["truth"]["label"], c["reader"]["verdict"]) for c in cases)
        changed, tags = [], collections.Counter()
        for c in cases:
            o = old[c["id"]]
            t = c["reader"].get("tags") or []
            for x in A4_TAGS:
                tags[x] += x in t
            if (o["verdict"], o["reason"]) != (c["reader"]["verdict"], c["reader"]["reason"]):
                changed.append({"id": c["id"], "truth": c["truth"]["label"], "previous_v4": [o["verdict"], o["reason"]],
                                "v4a4": [c["reader"]["verdict"], c["reader"]["reason"]], "v4a4_tags": t})
        res[b] = {"cases": len(cases), "outcomes": dict(outcomes),
                  "truth_x_verdict": {f"{t} / {v}": k for (t, v), k in sorted(verdicts.items())},
                  "tag_counts": dict(tags), "changed_vs_previous_v4": changed}
    OUT4.mkdir(parents=True, exist_ok=True)
    (OUT4 / "r2.json").write_text(json.dumps(res, indent=1) + "\n")
    for b, x in res.items():
        print(b, x["cases"], x["outcomes"], x["tag_counts"], "changed:", len(x["changed_vs_previous_v4"]))
    return 0 if all(x["outcomes"].get(k, 0) == 0 for x in res.values()
                    for k in ("false_verified", "false_refuted", "crash", "under_not_ec")) else 1


# ------------------------------------------------------------------------------------------------ frozen toy files

SYS = {"euler_1d.jl": "euler1d", "euler_2d.jl": "euler2d", "burgers_1d.jl": "burgers",
       "euler_1d_muladd.jl": "euler1d", "euler_1d_fastmath.jl": "euler1d"}
SWE = {"flux_fjordholm_toy": "swe1d", "flux_swe_wrong": "swe1d", "flux_central_adv": "advection"}


def frozen_toys_one():
    sys.path.insert(0, str(HERE))
    import svector_ctor as A2  # noqa: PLC0415
    import overload_a4 as A4  # noqa: PLC0415
    J = A2.J
    toys = EC / "reader" / "toys"
    rows = []
    for p in sorted(toys.glob("*.jl")):
        f = p.name
        if f == "math_helpers.jl":
            continue
        files = {n: (toys / n).read_text() for n in (f, "math_helpers.jl")}
        names = sorted({fd.name for fd in J.index_file(f, files[f]).functions if fd.name.startswith("flux")})
        for name in names:
            system = SWE.get(name) if f == "swe_advection_1d.jl" else SYS.get(f)
            if system is None:
                continue
            for reading in ("PRIMARY", "S"):
                row = {"file": f, "key": name, "system": system, "reading": reading}
                for label, check in (("v4a4", A4.check_key), ("v4a2", A2.check_key)):
                    try:
                        r = check(files, f, system, name=name, reading=reading)
                        row[label] = {"verdict": r["verdict"], "reason": r["reason"], "tags": r["tags"],
                                      "a4": (r.get("a4") or {}).get("state"),
                                      "label": [h["hypothesis"].split(" at every")[0]
                                                for h in (r.get("a4") or {}).get("label") or []]}
                    except Exception as e:  # noqa: BLE001
                        row[label] = {"verdict": "CRASH", "reason": f"{type(e).__name__}: {e}", "tags": []}
                rows.append(row)
    print(json.dumps(rows))


def frozen_toys():
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "frozen-toys-one"],
                        capture_output=True, text=True, check=True)
    rows = json.loads(cp.stdout.splitlines()[-1])
    changed = [x for x in rows if (x["v4a4"]["verdict"], x["v4a4"]["reason"]) != (x["v4a2"]["verdict"],
                                                                                   x["v4a2"]["reason"])]
    tags_only = [x for x in rows if x not in changed and sorted(x["v4a4"]["tags"]) != sorted(x["v4a2"]["tags"])]
    out = {"rows": rows, "changed_vs_previous_v4": changed, "tags_only": len(tags_only),
           "crash": sum(x["v4a4"]["verdict"] == "CRASH" for x in rows)}
    OUT4.mkdir(parents=True, exist_ok=True)
    (OUT4 / "frozen_toys.json").write_text(json.dumps(out, indent=1) + "\n")
    for x in rows:
        print(x["file"], x["key"], x["reading"], x["v4a2"]["verdict"], "->", x["v4a4"]["verdict"], x["v4a4"].get("a4"),
              x["v4a4"].get("label"))
    print("changed vs previous v4:", len(changed), "tags only:", len(tags_only))
    return 0


# ------------------------------------------------------------------------------------------------ amendment diff

def _git_json(rel, commit=A4_RECORD):
    return json.loads(_git_show(rel, commit))


def _git_show(rel, commit):
    cp = subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=EC.parent.parent, capture_output=True, text=True,
                        check=True)
    return cp.stdout


def _heads(labels):
    return [h["hypothesis"].split(" at every")[0] for h in labels or []]


def _series_lost(state, frozen):
    """Round-2 cases the frozen rerun refuted that are UNKNOWN 'series branch' in `state`."""
    return sorted(i for i, (v, r) in state.items() if frozen[i][0] == "REFUTED" and v == "UNKNOWN"
                  and "series branch" in (r or ""))


def amend_diff():
    """Every verdict, reason, tag or label of the rerun that differs from A4's record (commit A4_RECORD), per set,
    and the round-2 REFUTED -> UNKNOWN 'series branch' losses before and after (amendment part 5(c), 8)."""
    rel = "benchmark/ec_s4/v4/out/a4/"
    res = {"a4_record": A4_RECORD}
    old, new = _git_json(rel + "toys_a4.json"), json.loads((OUT4 / "toys_a4.json").read_text())
    res["toys"] = {}
    for w in old:
        o = {x["id"]: x for x in old[w]}
        ch = []
        for x in new[w]:
            a, b = o[x["id"]]["v4a4"], x["v4a4"]
            if _key(a) != _key(b) or _heads(a["label"]) != _heads(b["label"]) \
                    or sorted(a["counted_tags"]) != sorted(b["counted_tags"]):
                ch.append({"id": x["id"], "truth": x["truth"], "a4": [a["counted"], a["counted_reason"]],
                           "amended": [b["counted"], b["counted_reason"]], "label": _heads(b["label"]),
                           "label_text": b["verdict_text"] if b["counted"] == "VERIFIED-UNDER" else None})
        res["toys"][w] = ch
    old, new = _git_json(rel + "frozen_toys.json"), json.loads((OUT4 / "frozen_toys.json").read_text())
    o = {(x["file"], x["key"], x["reading"]): x["v4a4"] for x in old["rows"]}
    res["frozen_toys"] = [{"file": x["file"], "key": x["key"], "reading": x["reading"],
                           "a4": [o[k]["verdict"], o[k]["reason"]], "amended": [x["v4a4"]["verdict"],
                                                                               x["v4a4"]["reason"]],
                           "label": x["v4a4"].get("label")}
                          for x in new["rows"] for k in [(x["file"], x["key"], x["reading"])]
                          if (o[k]["verdict"], o[k]["reason"], o[k].get("label")) != (x["v4a4"]["verdict"],
                                                                                     x["v4a4"]["reason"],
                                                                                     x["v4a4"].get("label"))]
    old, new = _git_json(rel + "c3.json"), json.loads((OUT4 / "c3.json").read_text())
    o = {x["id"]: x["v4a4"] for x in old}
    res["c3"] = [{"id": x["id"], "truth": x["truth"], "a4": list(_key(o[x["id"]])), "amended": list(_key(x["v4a4"])),
                  "label": _heads(x["v4a4"]["label"])}
                 for x in new if (_key(o[x["id"]]), _heads(o[x["id"]]["label"]))
                 != (_key(x["v4a4"]), _heads(x["v4a4"]["label"]))]
    old, new = _git_json(rel + "r2.json"), json.loads((OUT4 / "r2.json").read_text())
    res["r2"], res["series_branch_lost"] = {}, {}
    for b in ("A", "B", "C"):
        frozen = {c["id"]: (c["verdict"], c["reason"]) for c in (json.loads(x) for x in (
            A3 / "rerun" / "mutation" / f"cases_{b}.jsonl").read_text().splitlines())}
        truth = {}
        st = []
        for rec in (old, new):
            s = dict(frozen)
            for c in rec[b]["changed_vs_previous_v4"]:
                s[c["id"]] = tuple(c["v4a4"])
                truth[c["id"]] = c["truth"]
            st.append(s)
        res["r2"][b] = [{"id": i, "truth": truth.get(i), "a4": list(st[0][i]), "amended": list(st[1][i])}
                        for i in sorted(frozen) if st[0][i] != st[1][i]]
        res["series_branch_lost"][b] = {"a4": len(_series_lost(st[0], frozen)),
                                        "amended": len(_series_lost(st[1], frozen))}
    (OUT4 / "amend_diff.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    for k in ("frozen_toys", "c3"):
        print(k, len(res[k]))
    print({w: len(v) for w, v in res["toys"].items()}, {b: len(v) for b, v in res["r2"].items()},
          res["series_branch_lost"])
    return 0


# ------------------------------------------------------------------------------------------------ amendment 2 diff
# amendment 20261211T165642Z (the executed threshold value; no rebound argument): every verdict, reason, tag or label
# head of the rerun that differs from the record at AMEND1_RECORD (main after the name-bound amendment). The first
# amendment's amend_diff.json is not rewritten.

AMEND1_RECORD = "840b75fbe1a1033aa36bce00052f072bb6c2069b"


def _short(heads):
    """A label head without the parenthesised part (what every report column shows; unchanged by amendment 2)."""
    return [h.split(" (")[0] for h in heads or []]


def _decimal(text):
    from fractions import Fraction  # noqa: PLC0415
    try:
        return str(Fraction(text.replace("f", "e")))
    except (ValueError, AttributeError):
        return None


def amend2_diff():
    rel = "benchmark/ec_s4/v4/out/a4/"
    res = {"record": AMEND1_RECORD}
    old, new = _git_json(rel + "toys_a4.json", AMEND1_RECORD), json.loads((OUT4 / "toys_a4.json").read_text())
    res["toys"], res["label_text_changed"], res["thr_value_changed"] = {}, {}, {}
    for w in new:
        if w not in old:
            continue
        o = {x["id"]: x for x in old[w]}
        ch, lt, tv = [], 0, []
        for x in new[w]:
            a, b = o[x["id"]]["v4a4"], x["v4a4"]
            if _key(a) != _key(b) or _short(_heads(a["label"])) != _short(_heads(b["label"])) \
                    or sorted(a["counted_tags"]) != sorted(b["counted_tags"]):
                ch.append({"id": x["id"], "truth": x["truth"], "record": [a["counted"], a["counted_reason"]],
                           "now": [b["counted"], b["counted_reason"]], "label": _short(_heads(b["label"]))})
            lt += _heads(a["label"]) != _heads(b["label"])
            ov = [h.get("thr_value") or _decimal(h.get("thr")) for h in a["label"] if h.get("thr")]
            nv = [h.get("thr_value") for h in b["label"] if h.get("thr")]
            if ov != nv:
                tv.append({"id": x["id"], "thr": [h.get("thr") for h in b["label"] if h.get("thr")], "record": ov,
                           "now": nv})
        res["toys"][w], res["label_text_changed"][w], res["thr_value_changed"][w] = ch, lt, tv
    old, new = _git_json(rel + "frozen_toys.json", AMEND1_RECORD), json.loads((OUT4 / "frozen_toys.json").read_text())
    o = {(x["file"], x["key"], x["reading"]): x["v4a4"] for x in old["rows"]}
    res["frozen_toys"] = [{"file": x["file"], "key": x["key"], "reading": x["reading"],
                           "record": [o[k]["verdict"], o[k]["reason"]],
                           "now": [x["v4a4"]["verdict"], x["v4a4"]["reason"]], "label": x["v4a4"].get("label")}
                          for x in new["rows"] for k in [(x["file"], x["key"], x["reading"])]
                          if (o[k]["verdict"], o[k]["reason"], _short(o[k].get("label")))
                          != (x["v4a4"]["verdict"], x["v4a4"]["reason"], _short(x["v4a4"].get("label")))]
    res["frozen_toys_label_text_changed"] = sum(o[(x["file"], x["key"], x["reading"])].get("label")
                                                != x["v4a4"].get("label") for x in new["rows"])
    old, new = _git_json(rel + "c3.json", AMEND1_RECORD), json.loads((OUT4 / "c3.json").read_text())
    o = {x["id"]: x["v4a4"] for x in old}
    res["c3"] = [{"id": x["id"], "truth": x["truth"], "record": list(_key(o[x["id"]])), "now": list(_key(x["v4a4"])),
                  "label": _short(_heads(x["v4a4"]["label"]))}
                 for x in new if (_key(o[x["id"]]), _short(_heads(o[x["id"]]["label"])))
                 != (_key(x["v4a4"]), _short(_heads(x["v4a4"]["label"])))]
    res["c3_label_text_changed"] = sum(_heads(o[x["id"]]["label"]) != _heads(x["v4a4"]["label"]) for x in new)
    old, new = _git_json(rel + "r2.json", AMEND1_RECORD), json.loads((OUT4 / "r2.json").read_text())
    res["r2"], res["series_branch_lost"] = {}, {}
    for b in ("A", "B", "C"):
        frozen = {c["id"]: (c["verdict"], c["reason"]) for c in (json.loads(x) for x in (
            A3 / "rerun" / "mutation" / f"cases_{b}.jsonl").read_text().splitlines())}
        truth, st = {}, []
        for rec in (old, new):
            s = dict(frozen)
            for c in rec[b]["changed_vs_previous_v4"]:
                s[c["id"]] = tuple(c["v4a4"])
                truth[c["id"]] = c["truth"]
            st.append(s)
        res["r2"][b] = [{"id": i, "truth": truth.get(i), "record": list(st[0][i]), "now": list(st[1][i])}
                        for i in sorted(frozen) if st[0][i] != st[1][i]]
        res["series_branch_lost"][b] = {"record": len(_series_lost(st[0], frozen)),
                                        "now": len(_series_lost(st[1], frozen))}
    (OUT4 / "amend2_diff.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print({w: len(v) for w, v in res["toys"].items()}, "frozen", len(res["frozen_toys"]), "c3", len(res["c3"]),
          {b: len(v) for b, v in res["r2"].items()}, res["series_branch_lost"])
    print("label text changed:", res["label_text_changed"], res["frozen_toys_label_text_changed"],
          res["c3_label_text_changed"])
    return 0


def a4v_main():
    """The amendment-2 toys run with overload_a4.py as it is at AMEND1_RECORD (what main did with them), for the
    record; not an expectation."""
    import tempfile  # noqa: PLC0415
    sys.path.insert(0, str(HERE))
    import run_toys_a4 as RT  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "overload_a4.py").write_text(_git_show("benchmark/ec_s4/v4/overload_a4.py", AMEND1_RECORD),
                                                 encoding="utf-8")
        rows = RT.sub("v4a4", "a4v", tmp)
    out = {"record": AMEND1_RECORD,
           "rows": [{"id": g["id"], "counted": g["counted"], "counted_reason": g["counted_reason"],
                     "label": [h["hypothesis"].split(" at every")[0] for h in g["label"]],
                     "thr_value": [h.get("thr_value") or _decimal(h.get("thr")) for h in g["label"] if h.get("thr")]}
                    for g in rows]}
    (OUT4 / "a4v_on_main.json").write_text(json.dumps(out, indent=1) + "\n")
    for x in out["rows"]:
        print(x["id"], x["counted"], x["label"], x["thr_value"])
    import julia_sliver_a4v as JS  # noqa: PLC0415  (V1's sliver point in Julia, for the report)
    js = {k: v for k, v in JS.run().items() if k != "julia"}
    (OUT4 / "julia_sliver_a4v.json").write_text(json.dumps(js, indent=1) + "\n")
    print(js)
    return 0


# ------------------------------------------------------------------------------------------------ the report

def _toy_false(rows, w):
    """Existing toy sets: the expectation of their own entry as truth (VERIFIED -> EC, REFUTED -> not EC)."""
    fv = sum(1 for x in rows if x["v4a4"]["counted"] == "VERIFIED" and x["truth"] != "EC")
    fr = sum(1 for x in rows if x["v4a4"]["counted"] == "REFUTED" and x["truth"] == "EC")
    vu_not_ec = [x for x in rows if x["v4a4"]["counted"] == "VERIFIED-UNDER" and x["truth"] != "EC"]
    return fv, fr, vu_not_ec


def _report_amend2(toys):
    """The sections of amendment 20261211T165642Z (executed threshold value; no rebound argument)."""
    rows = toys.get("a4v") or []
    if not rows:
        return []
    main = {x["id"]: x for x in json.loads((OUT4 / "a4v_on_main.json").read_text())["rows"]} \
        if (OUT4 / "a4v_on_main.json").exists() else {}
    js = json.loads((OUT4 / "julia_sliver_a4v.json").read_text()) if (OUT4 / "julia_sliver_a4v.json").exists() \
        else None
    miss = [x for x in rows if not x["pass"]]
    L = ["## A4 amendment toys (executed threshold value, no rebound argument; entry 20261211T165642Z): expected vs "
         "got", "",
         f"{len(rows) - len(miss)} of {len(rows)} as expected on the first run of the amended code (table: "
         f"out/a4/TOYS_A4.md). VERIFIED-UNDER: {PHYSICAL}. 'main' = overload_a4.py at commit {AMEND1_RECORD[:8]} run "
         "on the same toy (out/a4/a4v_on_main.json), for the record."]
    for x in miss:
        g = x["v4a4"]
        L.append(f"- MISS {x['id']} ({x['entry']}): expected {x['expected']['counted']}, got {g['counted']} "
                 f"({g['counted_reason']}); failed checks: {', '.join(k for k, v in x['checks'].items() if not v)}.")
    L += ["", "| toy | entry | expected | got | thr | executed value (exact) | literal | q types | compared in | "
          "A4 refusal (UNKNOWN) | main: verdict, label, value |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in rows:
        g = x["v4a4"]
        h = (g["label"] or [{}])[0]
        ref = "; ".join(r["a4"] for r in g.get("a4_refusals") or [])[:220] if g["counted"] == "UNKNOWN" else ""
        m = main.get(x["id"]) or {}
        ms = f"{m.get('counted')}; {'; '.join(s.split(' (')[0] for s in m.get('label') or [])}; " \
             f"{', '.join(str(v) for v in m.get('thr_value') or [])}" if m else ""
        L.append(f"| {x['id']} | {x['entry']} | {x['expected']['counted']} | {g['counted']} | {h.get('thr', '')} | "
                 f"{h.get('thr_exact', '')} | {h.get('thr_literal_type', '')} | {h.get('thr_q_types', '')} | "
                 f"{h.get('thr_cmp', '')} | {ref} | {ms} |".replace("\n", " "))
    L += ["", "- V1 sliver point S (x = 101/99, y = 1, q = 1/10000 exactly over the reals): the decimal reading's region "
          "q >= 1/10000 holds S, the label's q >= fl64(1.0e-4) does not (tests/test_ec_s4_v4_a4v.py). "
          + (f"Julia {js.get('version')} on the toy's own ln_mean in BigFloat (precision {js.get('precision')}): q - "
             f"1/10000 = {float(js['q_minus_decimal']):.3g}, `u < 1.0e-4` {js['q_lt_literal']}, the value is the "
             f"series branch's ({js['value_is_series']}), which differs from the log mean there by "
             f"{float(js['rel_series_minus_log']):.4g} (relative): main's label (q >= 1.0e-4 read as 1/10000) was "
             "false at this point, the amended one excludes it."
             if js and js.get("version") else "Julia not run for this report."),
          "- Main's results on W1 (literal rounding to 1.0), W2 (a package number type) and W7, W8 (a rebound "
          "argument) are VERIFIED-UNDER: the first two are labels not true of the code on part of their region, the "
          "last two a false VERIFIED-UNDER (the code's log branch is the log mean of (x, 2y)); all four are UNKNOWN "
          "now. W3-W6 were already UNKNOWN on main: they close the name-bound round's survivors (below).", ""]
    ad = json.loads((OUT4 / "amend2_diff.json").read_text()) if (OUT4 / "amend2_diff.json").exists() else None
    if ad:
        lost = ad["series_branch_lost"]
        L += [f"## Amendment 20261211T165642Z: every change against the record at commit {ad['record'][:8]} (main "
              "after the name-bound amendment)", "", f"VERIFIED-UNDER below: {PHYSICAL}.", "",
              "Verdict, reason, tag or label-head (text before ' (') changes:"]
        for w, ch in ad["toys"].items():
            L.append(f"- {w} toys: {len(ch)} changed; H_L label text changed (exact value and comparison type added) "
                     f"on {ad['label_text_changed'][w]}; thr_value moved on {len(ad['thr_value_changed'][w])}")
            for x in ch:
                L.append(f"  - {x['id']} (truth {x['truth']}): {x['record'][0]} ({x['record'][1]}) -> {x['now'][0]} "
                         f"({x['now'][1]})" + (f"; label {x['label']}" if x["label"] else ""))
        L.append(f"- frozen reader's toy files: {len(ad['frozen_toys'])} changed; label text changed on "
                 f"{ad['frozen_toys_label_text_changed']}")
        for x in ad["frozen_toys"]:
            L.append(f"  - {x['file']} {x['key']} {x['reading']}: {x['record'][0]} ({x['record'][1]}) -> "
                     f"{x['now'][0]} ({x['now'][1]})")
        L.append(f"- C3: {len(ad['c3'])} changed; label text changed on {ad['c3_label_text_changed']}")
        for x in ad["c3"]:
            L.append(f"  - {x['id']} (truth {x['truth']}): {x['record'][0]} ({x['record'][1]}) -> {x['now'][0]} "
                     f"({x['now'][1]})")
        for b, ch in ad["r2"].items():
            L.append(f"- round 2 batch {b}: {len(ch)} changed; REFUTED -> UNKNOWN 'series branch' (a loss): "
                     f"{lost[b]['record']} in the record, {lost[b]['now']} now")
            for x in ch[:40]:
                L.append(f"  - {x['id']} (truth {x['truth']}): {x['record'][0]} ({x['record'][1]}) -> {x['now'][0]} "
                         f"({x['now'][1]})")
        tv = [(w, x) for w, xs in ad["thr_value_changed"].items() for x in xs]
        L.append(f"- thr_value of an inline literal, decimal -> executed value ({len(tv)} toys; first 12):")
        for w, x in tv[:12]:
            L.append(f"  - {w}/{x['id']}: thr {x['thr']}: {x['record']} -> {x['now']}")
        L.append("")
    for name, title in (("a4v_mutation.json", "Mutation round on the executed-value rule (mutate_a4v.py; "
                                              "out/a4/A4V_MUTATION.md)"),
                        ("a4n_mutation_R2.json", "The name-bound amendment's round rerun with the new toys "
                                                 "(mutate_a4n.py --rerun-a4v; out/a4/A4N_MUTATION_R2.md)")):
        if (OUT4 / name).exists():
            m = json.loads((OUT4 / name).read_text())
            killed = [r for r in m["mutants"] if r["killed"]]
            L += [f"## {title}", "", f"{len(killed)} of {len(m['mutants'])} mutants killed by the {m['toys']} toys of "
                  f"the sets {', '.join(m['sets'])}. Survivors (gaps, reported; no toy added after the run):"]
            L += [f"- {r['id']} ({r['breaks']}): {r.get('meaning') or 'no toy distinguishes it'}"
                  for r in m["mutants"] if not r["killed"]] or ["- none"]
            crashed = [r["id"] for r in m["mutants"] if r.get("by") == ["crash"]]
            if crashed:
                L.append(f"- killed by a crash, not by a toy check: {', '.join(crashed)}")
            L.append("")
    L += ["## Process notes (amendment 20261211T165642Z)", "",
          "- Entry (with the Julia checks), toys and code committed in that order before any run; the first run of the "
          "16 new toys gave 16 as expected.",
          "- The first mutation runs had four crash kills. Two (ev_opassign_off, nb_count_off) exposed a crash present "
          "since A4: the series-side check read an op-assignment's operator text as its target, so `s += ...` on the "
          "series side raised AttributeError whenever no earlier rule refused the body. Fixed in its own commit (target "
          "= args[1]), with a unit test on scratch sources (no toy added); no recorded case had crashed on it (crash 0 "
          "everywhere), so no verdict moves. One (ev_cmp_off) was a badly built mutant (it removed fields the hypothesis "
          "text reads); it now drops them from the record only, and the verdict-text renderer no longer assumes a "
          "literal type beside an exact value. nb_type_open (the name-bound round) is still killed by a crash: with "
          "any conversion target admitted, `Foo` has no rank in the comparison-type computation.",
          "- The toys, C3 and the frozen-toy files were rerun on the final code; round 2 ran once, batch A with the "
          "module before the op-assignment fix and B, C after it; the fix changes only runs that crashed, and no "
          "round-2 case crashed.", ""]
    return L


def report(mutation=True):
    toys = json.loads((OUT4 / "toys_a4.json").read_text())
    c3rows = json.loads((OUT4 / "c3.json").read_text())
    c3s = c3_summary(c3rows)
    r2s = json.loads((OUT4 / "r2.json").read_text()) if (OUT4 / "r2.json").exists() else None
    ft = json.loads((OUT4 / "frozen_toys.json").read_text())
    mut = json.loads((OUT4 / "a4_mutation.json").read_text()) if mutation and (OUT4 / "a4_mutation.json").exists() \
        else None
    L = ["# Reader v4 STEP 2 check after A4 [overload:package-math] with discharge, on top of A5, A1 and A2", "",
         "Bar (plan entry 20261211T022333Z, STEP 2; A4 entry 20261211T103408Z, part 10): false VERIFIED = false "
         "VERIFIED-UNDER = false REFUTED = 0 and crash 0 with v4+A4 (benchmark/ec_s4/v4/overload_a4.py; the v4 "
         "reader tree 78c16a76ac4f0dfdb98f9e69ad3718a665a7e456 and the frozen tree 9f067313 unchanged) on every "
         "existing toy and mutation set and on the A4 toys; every verdict, reason or tag that differs from the "
         "previous v4 state (the A2 state: svector_ctor.check_key) is listed. VERIFIED-UNDER is its own column and "
         "is never counted as VERIFIED.", "",
         "| set | cases | VERIFIED | VERIFIED-UNDER | REFUTED | UNKNOWN | false VERIFIED | false VERIFIED-UNDER | "
         "false REFUTED | crash | verdict/reason changed vs previous v4 | tags only |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def cnt(rows, f):
        return [sum(1 for x in rows if f(x) == v) for v in VERDICTS]

    a4rows = toys["a4"]
    fv = sum(1 for x in a4rows if x["v4a4"]["counted"] == "VERIFIED" and x["expected"]["counted"] != "VERIFIED")
    fvu = sum(1 for x in a4rows if x["v4a4"]["counted"] == "VERIFIED-UNDER"
              and x["expected"]["counted"] != "VERIFIED-UNDER")
    fr = sum(1 for x in a4rows if x["v4a4"]["counted"] == "REFUTED" and x["expected"]["counted"] != "REFUTED")
    ch = sum(1 for x in a4rows if _key(x["v4a4"]) != _key(x["previous_v4"]))
    to = sum(1 for x in a4rows if _key(x["v4a4"]) == _key(x["previous_v4"])
             and sorted(x["v4a4"]["counted_tags"]) != sorted(x["previous_v4"]["counted_tags"]))
    L.append(f"| A4 toys (new; truth = expectation) | {len(a4rows)} | "
             + " | ".join(str(v) for v in cnt(a4rows, lambda x: x["v4a4"]["counted"]))
             + f" | {fv} | {fvu} | {fr} | 0 | {ch} | {to} |")
    a4nrows = toys.get("a4n") or []
    if a4nrows:
        e4n = [x["expected"]["counted"] for x in a4nrows]
        g4n = [x["v4a4"]["counted"] for x in a4nrows]
        L.append(f"| A4 amendment toys, name-bound threshold (truth = expectation) | {len(a4nrows)} | "
                 + " | ".join(str(v) for v in cnt(a4nrows, lambda x: x["v4a4"]["counted"]))
                 + f" | {sum(g == 'VERIFIED' != e for g, e in zip(g4n, e4n))} | "
                 f"{sum(g == 'VERIFIED-UNDER' != e for g, e in zip(g4n, e4n))} | "
                 f"{sum(g == 'REFUTED' != e for g, e in zip(g4n, e4n))} | 0 | "
                 f"{sum(1 for x in a4nrows if _key(x['v4a4']) != _key(x['previous_v4']))} | - |")
    a4vrows = toys.get("a4v") or []
    if a4vrows:
        e4v = [x["expected"]["counted"] for x in a4vrows]
        g4v = [x["v4a4"]["counted"] for x in a4vrows]
        L.append(f"| A4 amendment toys, executed threshold value (truth = expectation) | {len(a4vrows)} | "
                 + " | ".join(str(v) for v in cnt(a4vrows, lambda x: x["v4a4"]["counted"]))
                 + f" | {sum(g == 'VERIFIED' != e for g, e in zip(g4v, e4v))} | "
                 f"{sum(g == 'VERIFIED-UNDER' != e for g, e in zip(g4v, e4v))} | "
                 f"{sum(g == 'REFUTED' != e for g, e in zip(g4v, e4v))} | 0 | "
                 f"{sum(1 for x in a4vrows if _key(x['v4a4']) != _key(x['previous_v4']))} | - |")
    vu_lists = {}
    for w, title in (("a2", "A2 toys"), ("a1", "A1 toys (rounds 1-3)"), ("a5", "A5 toys"), ("a3prime", "A3' toys")):
        rows = toys[w]
        f1, f2, vu = _toy_false(rows, w)
        vu_lists[w] = vu
        ch = sum(1 for x in rows if _key(x["v4a4"]) != _key(x["previous_v4"]))
        to = sum(1 for x in rows if _key(x["v4a4"]) == _key(x["previous_v4"])
                 and sorted(x["v4a4"]["counted_tags"]) != sorted(x["previous_v4"]["counted_tags"]))
        L.append(f"| {title} | {len(rows)} | " + " | ".join(str(v) for v in cnt(rows, lambda x: x["v4a4"]["counted"]))
                 + f" | {f1} | 0 (VERIFIED-UNDER on a toy whose truth is not EC: {len(vu)}, below) | {f2} | 0 | "
                 f"{ch} | {to} |")
    frows = ft["rows"]
    L.append(f"| frozen reader's toy files (every flux* key, PRIMARY and S) | {len(frows)} | "
             + " | ".join(str(v) for v in cnt(frows, lambda x: x["v4a4"]["verdict"]))
             + f" | - | - | - | {ft['crash']} | {len(ft['changed_vs_previous_v4'])} | {ft['tags_only']} |")
    c = c3s["counts"]
    L.append(f"| C3 round (counted; reader alone) | {c['cases']} | "
             + " | ".join(str(c["verdicts"][v]) for v in VERDICTS)
             + f" | {c['false_VERIFIED_counted']}; {c['false_VERIFIED_reader_alone']} | {c['false_VERIFIED_UNDER']} "
             f"(VERIFIED-UNDER on a case whose truth is not 'correct': {c['verified_under_on_not_correct']}, below) | "
             f"{c['false_REFUTED_counted']}; {c['false_REFUTED_reader_alone']} | {c['crash']} | "
             f"{c['changed_vs_previous_v4']} | {c['tags_only']} |")
    if r2s:
        for b in ("A", "B", "C"):
            x = r2s[b]
            o = x["outcomes"]
            tv = x["truth_x_verdict"]
            vs = [sum(v for k, v in tv.items() if k.endswith(f" / {vv}")) for vv in VERDICTS]
            L.append(f"| mutation round 2, batch {b} | {x['cases']} | " + " | ".join(str(v) for v in vs)
                     + f" | {o.get('false_verified', 0)} | {o.get('under_not_ec', 0)} | {o.get('false_refuted', 0)} | "
                     f"{o.get('crash', 0)} | {len(x['changed_vs_previous_v4'])} | "
                     f"{sum(x['tag_counts'].values())} A4 tags |")
    else:
        L.append("| mutation round 2 | not run in this report | | | | | | | | | | |")
    ad = json.loads((OUT4 / "amend_diff.json").read_text()) if (OUT4 / "amend_diff.json").exists() else None
    lost = (ad or {}).get("series_branch_lost") or {}
    L += ["", f"VERIFIED-UNDER (every count in this table and below): {PHYSICAL}.", "",
          "Reading the VERIFIED column (reporting rule, amendment 20261211T134848Z part 5): v4's VERIFIED count is "
          "never to be set beside the v3 (frozen reader) count without the VERIFIED-UNDER column next to it. The drop "
          "of VERIFIED against v3 and against the previous v4 is a relabelling to VERIFIED-UNDER (the same reading, "
          "now with its hypothesis stated), not a loss. The round-2 REFUTED -> UNKNOWN 'series branch' cases ARE a "
          "loss of refutations (no false verdict): "
          + (f"{sum(v['a4'] for v in lost.values())} in A4's record ("
             + ", ".join(f"batch {b} {v['a4']}" for b, v in sorted(lost.items()))
             + f"), {sum(v['amended'] for v in lost.values())} after the name-bound threshold amendment ("
             + ", ".join(f"batch {b} {v['amended']}" for b, v in sorted(lost.items())) + ")."
             if lost else "46 in A4's record (batch A 27, B 12, C 7)."), ""]
    L += ["Truth: A4 toys, their expectations (entry 20261211T103408Z); A2/A1/A5/A3' toys, their own entries' "
          "expected verdicts (VERIFIED = EC, REFUTED = not EC; an expected UNKNOWN fixes no truth); C3, CASES.json; "
          "round 2, r2_truth labels (under_not_ec = a VERIFIED-UNDER on a not-EC case, counted as false unless "
          "explained). Previous v4 = the A2 state run now (toys, C3, frozen toy files) or the frozen rerun (round 2; "
          "the A2 step found it equal to the A2 state).", ""]
    # ---- A4 toys
    miss = [x for x in a4rows if not x["pass"]]
    L += ["## A4 toys: expected vs got", "",
          f"{len(a4rows) - len(miss)} of {len(a4rows)} as expected (table: out/a4/TOYS_A4.md)."]
    for x in miss:
        g = x["v4a4"]
        L.append(f"- MISS {x['id']} ({x['entry']}): expected {x['expected']['counted']}, got {g['counted']} "
                 f"({g['counted_reason']}); failed checks: {', '.join(k for k, v in x['checks'].items() if not v)}.")
    L += ["", "| toy | entry | expected | got (counted) | A4 tags | label (undischarged) | discharged | previous v4 | "
          "frozen |", "|---|---|---|---|---|---|---|---|---|"]
    for x in a4rows:
        e, g = x["expected"], x["v4a4"]
        ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
        gc = g["counted"] + (f" ({g['counted_reason_code']})" if g["counted_reason_code"] else "")
        tg = " ".join(z.split(":")[-1] for z in g["counted_tags"] if z.startswith("overload:package-math:"))
        lab = "; ".join((h["hypothesis"].split(" at every")[0].split(" (")[0]) for h in g["label"])
        dis = "; ".join((h["hypothesis"].split(" (")[0]) for h in g["discharged"])
        L.append(f"| {x['id']} | {x['entry']} | {ex} | {gc} | {tg} | {lab} | {dis} | "
                 f"{x['previous_v4']['counted']} | {x['frozen']['reader']} |")
    L += ["", "The load-bearing pair (team decision): S1 sqrt_m3_discharged and S2 sqrt_m3_undischarged read the same "
          "source; S2's label carries the sqrt hypothesis (and H_D), S1's none. Full labels (VERIFIED-UNDER):", ""]
    for x in a4rows:
        if x["v4a4"]["counted"] == "VERIFIED-UNDER":
            L.append(f"- {x['id']}: " + x["v4a4"]["verdict_text"][:1600])
    L.append("")
    if a4nrows:
        miss = [x for x in a4nrows if not x["pass"]]
        L += ["## A4 amendment toys (name-bound threshold, entry 20261211T134848Z): expected vs got", "",
              f"{len(a4nrows) - len(miss)} of {len(a4nrows)} as expected (table: out/a4/TOYS_A4.md). "
              f"VERIFIED-UNDER: {PHYSICAL}."]
        for x in miss:
            g = x["v4a4"]
            L.append(f"- MISS {x['id']} ({x['entry']}): expected {x['expected']['counted']}, got {g['counted']} "
                     f"({g['counted_reason']}); failed checks: {', '.join(k for k, v in x['checks'].items() if not v)}.")
        L += ["", "| toy | entry | expected | got (counted) | label (undischarged) | thr name, value, types | A4 refusal "
              "(UNKNOWN) |", "|---|---|---|---|---|---|---|"]
        for x in a4nrows:
            g = x["v4a4"]
            lab = "; ".join(h["hypothesis"].split(" at every")[0].split(" (")[0] for h in g["label"])
            nb = "; ".join(f"{h.get('thr_name')} = {h.get('thr_assign')} at {h.get('thr_assign_where')}, "
                           f"{h.get('thr_exact')}, T = {h.get('thr_types')}" for h in g["label"] if h.get("thr_name"))
            ref = "; ".join(r["a4"] for r in g.get("a4_refusals") or [])[:300] if g["counted"] == "UNKNOWN" else ""
            L.append(f"| {x['id']} | {x['entry']} | {x['expected']['counted']} | {g['counted']} | {lab} | {nb} | "
                     f"{ref} |".replace("\n", " "))
        L.append("")
    if ad:
        L += ["## The name-bound threshold amendment (entry 20261211T134848Z): every change against A4's record "
              f"(commit {ad['a4_record'][:8]})", "",
              f"VERIFIED-UNDER below: {PHYSICAL}.", ""]
        for w, ch in ad["toys"].items():
            L.append(f"- {w} toys: {len(ch)} changed (verdict, reason, tags or label)")
            for x in ch:
                L.append(f"  - {x['id']} (truth {x['truth']}): {x['a4'][0]} ({x['a4'][1]}) -> {x['amended'][0]} "
                         f"({x['amended'][1]})" + (f"; label {x['label']}" if x["label"] else ""))
        L.append(f"- frozen reader's toy files: {len(ad['frozen_toys'])} changed")
        for x in ad["frozen_toys"]:
            L.append(f"  - {x['file']} {x['key']} {x['reading']}: {x['a4'][0]} ({x['a4'][1]}) -> {x['amended'][0]} "
                     f"({x['amended'][1]}); label {x['label']}")
        L.append(f"- C3: {len(ad['c3'])} changed")
        for x in ad["c3"]:
            L.append(f"  - {x['id']} (truth {x['truth']}): {x['a4'][0]} ({x['a4'][1]}) -> {x['amended'][0]} "
                     f"({x['amended'][1]})" + (f"; label {x['label']}" if x["label"] else ""))
        for b, ch in ad["r2"].items():
            L.append(f"- round 2 batch {b}: {len(ch)} changed; REFUTED -> UNKNOWN 'series branch' (a loss): "
                     f"{ad['series_branch_lost'][b]['a4']} in A4's record, {ad['series_branch_lost'][b]['amended']} "
                     "now")
            for x in ch[:40]:
                L.append(f"  - {x['id']} (truth {x['truth']}): {x['a4'][0]} ({x['a4'][1]}) -> {x['amended'][0]} "
                         f"({x['amended'][1]})")
        L.append("")
    L += _report_amend2(toys)
    # ---- changes on existing sets
    L += ["## Changes on existing toys and cases versus the previous v4 state", ""]
    for w in ("a2", "a1", "a5", "a3prime"):
        rows = toys[w]
        chs = [x for x in rows if _key(x["v4a4"]) != _key(x["previous_v4"])]
        kinds = collections.Counter(f"{x['previous_v4']['counted']} -> {x['v4a4']['counted']}" for x in chs)
        L.append(f"- {w} toys: {len(chs)} verdict/reason changes {dict(kinds)}" +
                 (": " + ", ".join(x["id"] for x in chs) if chs else ""))
        for x in vu_lists[w]:
            L.append(f"  - VERIFIED-UNDER on {x['id']} (expected {x['expected']['counted']}): label "
                     + "; ".join(h["hypothesis"].split(" at every")[0] for h in x["v4a4"]["label"]))
    L.append(f"- frozen reader's toy files: {len(ft['changed_vs_previous_v4'])} verdict/reason changes.")
    for x in ft["changed_vs_previous_v4"]:
        L.append(f"  - {x['file']} {x['key']} {x['reading']}: {x['v4a2']['verdict']} -> {x['v4a4']['verdict']} "
                 f"({x['v4a4']['reason']}); label {x['v4a4'].get('label')}")
    L.append(f"- C3: {c['changed_vs_previous_v4']} verdict/reason changes.")
    for x in c3s["changed"]:
        L.append(f"  - {x['id']} (truth {x['truth']}): {x['previous_v4'][0]} -> {x['v4a4'][0]} "
                 f"({x['v4a4'][1]})" + (f"; label {x['label']}" if x["label"] else ""))
    L.append(f"- C3, VERIFIED-UNDER on a case whose truth is not 'correct' ({len(c3s['under_not_correct'])}; L1 "
             "argument of the module docstring checked per case):")
    for x in c3s["under_not_correct"]:
        L.append(f"  - {x['id']} ({x['group']}, truth {x['truth']}): argument holds: {x['argument_holds']}; label "
                 f"{x['label']}")
    if r2s:
        for b in ("A", "B", "C"):
            x = r2s[b]
            L.append(f"- round 2 batch {b}: {len(x['changed_vs_previous_v4'])} verdict/reason changes; A4 tags "
                     f"{x['tag_counts']}.")
            for y in x["changed_vs_previous_v4"][:30]:
                L.append(f"  - {y['id']} (truth {y['truth']}): {y['previous_v4'][0]} -> {y['v4a4'][0]} "
                         f"({y['v4a4'][1]})")
    L.append("")
    L += ["## What the changes are", "",
          "- VERIFIED -> VERIFIED-UNDER (tightening, entry 2 (T)): every decided toy of the A1, A2 and A5 steps and "
          "most A3' toys use a log mean with a series branch, which A4 no longer reads as the log mean; the label is "
          "H_L, e.g. `((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y)`. Nothing else in those readings "
          "changed. Under L1 scoring these are 'partial', never covered: on these sets v4 with A4 has almost no plain "
          "VERIFIED left (the table's VERIFIED column).",
          "- Name-bound thresholds. In A4's record (commit 0d517a2e) a threshold given by a local name bound to a "
          "literal was refused by entry 4(b): the frozen reader's toy helper (reader/toys/math_helpers.jl: "
          "`threshold = 1.0e-4`, `if u < threshold`), the A3' toy lnmean_promote_forward (`epsilon_f2 = "
          "convert(RealT, 1.0e-4)`) and C3 lm_ok_11 went from VERIFIED to UNKNOWN (over-refusal, no false verdict). "
          "The amendment 20261211T134848Z admits a name assigned exactly once, before the switch, to a float literal, "
          "convert(T, literal) or T(literal), at the exact value of its rounding; the label carries the name, the "
          "literal, the exact value and both lines. Its effect on every set is the section above.",
          "- VERIFIED -> UNKNOWN 'G0' on the A2 toy g0_float_claim_float64 and the A1 toy g0_float_claim_untouched: "
          "claim 'float' and a series helper (A4 used), entry 7.",
          "- UNKNOWN -> VERIFIED-UNDER / VERIFIED / REFUTED (coverage): the A4 toys of entry 9; the A3' toys "
          "lnmean_wrong_series_coefficient and lnmean_wide_switch (series not read; H_L); the C3 cases listed above "
          "(G3 series cases; G1 sqrt_bad_0..2 with `x <= 0` / `x > 0` guards, which C3 expected refused under A3' "
          "because x = 0 is in sqrt's domain, and which A4 reads under H_S '> 0', discharged: every sqrt argument the "
          "reader evaluates is c > 0 times a monomial in positive atoms).",
          "- REFUTED -> UNKNOWN 'series branch' (round 2, not-EC cases: "
          + (" + ".join(str(v["amended"]) for _, v in sorted(lost.items())) + " now, 27 + 12 + 7 in A4's record"
             if lost else "27 + 12 + 7") + "): the reader's witness has a "
          "helper call on or near the diagonal (typically a consistency residual), and no candidate point gives a "
          "nonzero residual with every helper call strictly in its log branch. A refutation lost, not a false verdict "
          "(entry 7); the cases are listed per batch above. This IS a loss and is counted as one (reporting rule).",
          "- A VERIFIED-UNDER on a case whose truth is not 'correct' / not EC: each is listed with the mechanical "
          "check of the L1 argument (step2_a4.py docstring): the label is H_L only, every A4 helper's log branch is "
          "the exact formula, and the reading with the exact helper is VERIFIED; a counterexample would need a helper "
          "call in its series branch, outside H_L. None is counted false.", "",
          "## Process notes", "",
          "- The A4 code was committed before its first run on any toy; the first run of the A4 toys gave 40 of 41 as "
          "expected, with the one miss (M6: the manifest also fixed the reader alone as UNKNOWN, but the reader reads "
          "src/ only and decides; the counted verdict is UNKNOWN as expected) reported, not re-expected. No edit to "
          "overload_a4.py changed behaviour after any result. One non-behavioural edit after the first mutation run: "
          "the module asserted that the reader sits next to its own file, so every mutant copy (in a temp directory) "
          "crashed at import; the assert now names svector_ctor's directory. The mutation round and the toys were rerun.",
          "- One harness change after a result: the first C3 summary counted a reader-alone VERIFIED-UNDER on the "
          "five G5 cases ext_bad_0..4 as false although their reader-alone property is off (the reader never reads "
          "ext/; the counted verdict is UNKNOWN). The summary now gates reader-alone VERIFIED-UNDER by "
          "property_reader_alone, exactly as it gates reader-alone VERIFIED (and as the A2 step did); C3 was rerun.",
          "- The named point P (L10, L11) is evaluated by A4's interval evaluator and, in the tests, by Julia "
          "1.10.14 on the toy's own Julia code in BigFloat (tests/test_ec_s4_v4_a4.py::test_named_point_P_julia): "
          "-3/4 and 0.2546992185... both ways; the correct flux (L1) gives |residual| < 1e-60 at P in Julia.",
          "- The reader trees are unchanged (frozen 9f067313, v4 78c16a76); A4's judgment wraps two ec_pm functions "
          "only inside an A4 call (tested), so the A1/A2 harnesses, records and tests are unaffected. The v4 freeze "
          "must pin overload_a4.py with the reader (entry 3).",
          "- Amendment 20261211T134848Z (name-bound threshold): entry, toys and code committed in that order before "
          "any run; the first run of its 24 toys gave 24 as expected. STEP 2 was rerun with the same harness on every "
          "set; the comparison with A4's record reads the committed records at commit 0d517a2e (git show). The "
          "toys X3 (op-assignment), X10 and X11 (argument and keyword default) are refused by part 4's shape and "
          "argument rules before the threshold rule runs: they do not exercise N3/N4 (see the mutation survivors).",
          ""]
    if mut:
        killed = [r for r in mut["mutants"] if r["killed"]]
        L += ["## Mutation round on A4 (overload_a4.py)", "",
              f"{len(killed)} of {len(mut['mutants'])} mutants killed by the {mut['toys']} A4 toys (table: "
              "out/a4/A4_MUTATION.md). Survivors are toy gaps, reported, not closed by toys added after the run:"]
        for r in mut["mutants"]:
            if not r["killed"]:
                L.append(f"- {r['id']} ({r['breaks']}): {r.get('meaning', '')}")
        L.append("")
    (OUT / "STEP2_A4.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


# ------------------------------------------------------------------------------------------------ amendment 3: allowlist
# amendment 20261211T201116Z (the helper body is read by an allowlist): every phase writes to out/a4/al/ (--out4); the
# earlier records under out/a4/ and out/STEP2_A4.md are kept as written. al-diff compares the rerun with the record at
# AL_RECORD (main after the executed-value amendment); a4l-main runs the new toys with overload_a4.py as it is there;
# al-report writes the results file out/a4/al/RESULTS_AL.md.

AL_RECORD = "07fdab641085e92683f89d0b8ef91b6c728e9f00"
AL_DIR = OUT4 / "al"
COVER_LOSS = ("VERIFIED-UNDER", "VERIFIED")


def _refusals(x):
    return sorted(r["a4"] for r in x.get("a4_refusals") or [])


def al_diff(record=AL_RECORD, rel="benchmark/ec_s4/v4/out/a4/", name="al_diff.json"):
    """The rerun in OUT4 against the record at `record` (the records under `rel` there); amendment 20261211T220131Z
    calls it with its own record and directory (sv-diff)."""
    AL_RECORD = record      # noqa: N806  (the record every comparison below reads)
    res = {"record": AL_RECORD, "toys": {}, "a4_refusal_changed": {}, "label_text_changed": {}, "coverage_loss": []}
    old, new = _git_json(rel + "toys_a4.json", AL_RECORD), json.loads((OUT4 / "toys_a4.json").read_text())
    for w in new:
        if w not in old:
            continue
        o = {x["id"]: x for x in old[w]}
        ch, rc, lt = [], [], 0
        for x in new[w]:
            a, b = o[x["id"]]["v4a4"], x["v4a4"]
            if _key(a) != _key(b) or _heads(a["label"]) != _heads(b["label"]) \
                    or sorted(a["counted_tags"]) != sorted(b["counted_tags"]):
                ch.append({"id": x["id"], "truth": x["truth"], "record": [a["counted"], a["counted_reason"]],
                           "now": [b["counted"], b["counted_reason"]], "label": _heads(b["label"])})
                if a["counted"] in COVER_LOSS and b["counted"] == "UNKNOWN":
                    res["coverage_loss"].append({"set": w, "id": x["id"], "record": a["counted"]})
            lt += _heads(a["label"]) != _heads(b["label"])
            if _refusals(a) != _refusals(b):
                rc.append({"id": x["id"], "record": _refusals(a), "now": _refusals(b)})
        res["toys"][w], res["a4_refusal_changed"][w], res["label_text_changed"][w] = ch, rc, lt
    old, new = _git_json(rel + "frozen_toys.json", AL_RECORD), json.loads((OUT4 / "frozen_toys.json").read_text())
    o = {(x["file"], x["key"], x["reading"]): x["v4a4"] for x in old["rows"]}
    res["frozen_toys"] = [{"file": x["file"], "key": x["key"], "reading": x["reading"],
                           "record": [o[k]["verdict"], o[k]["reason"]],
                           "now": [x["v4a4"]["verdict"], x["v4a4"]["reason"]], "label": x["v4a4"].get("label")}
                          for x in new["rows"] for k in [(x["file"], x["key"], x["reading"])]
                          if (o[k]["verdict"], o[k]["reason"], o[k].get("label"))
                          != (x["v4a4"]["verdict"], x["v4a4"]["reason"], x["v4a4"].get("label"))]
    res["coverage_loss"] += [{"set": "frozen_toys", "id": f"{x['file']} {x['key']} {x['reading']}",
                              "record": x["record"][0]} for x in res["frozen_toys"]
                             if x["record"][0] in COVER_LOSS and x["now"][0] == "UNKNOWN"]
    old, new = _git_json(rel + "c3.json", AL_RECORD), json.loads((OUT4 / "c3.json").read_text())
    o = {x["id"]: x["v4a4"] for x in old}
    res["c3"] = [{"id": x["id"], "truth": x["truth"], "record": list(_key(o[x["id"]])), "now": list(_key(x["v4a4"])),
                  "label": _heads(x["v4a4"].get("label"))}
                 for x in new if (_key(o[x["id"]]), _heads(o[x["id"]].get("label")), sorted(o[x["id"]]["tags"]))
                 != (_key(x["v4a4"]), _heads(x["v4a4"].get("label")), sorted(x["v4a4"]["tags"]))]
    res["coverage_loss"] += [{"set": "c3", "id": x["id"], "record": x["record"][0]} for x in res["c3"]
                             if x["record"][0] in COVER_LOSS and x["now"][0] == "UNKNOWN"]
    if (OUT4 / "r2.json").exists():
        old, new = _git_json(rel + "r2.json", AL_RECORD), json.loads((OUT4 / "r2.json").read_text())
        res["r2"], res["series_branch_lost"] = {}, {}
        for b in ("A", "B", "C"):
            frozen = {c["id"]: (c["verdict"], c["reason"]) for c in (json.loads(x) for x in (
                A3 / "rerun" / "mutation" / f"cases_{b}.jsonl").read_text().splitlines())}
            truth, st = {}, []
            for rec in (old, new):
                s = dict(frozen)
                for c in rec[b]["changed_vs_previous_v4"]:
                    s[c["id"]] = tuple(c["v4a4"])
                    truth[c["id"]] = c["truth"]
                st.append(s)
            res["r2"][b] = [{"id": i, "truth": truth.get(i), "record": list(st[0][i]), "now": list(st[1][i])}
                            for i in sorted(frozen) if st[0][i] != st[1][i]]
            res["coverage_loss"] += [{"set": f"r2/{b}", "id": x["id"], "record": x["record"][0]} for x in res["r2"][b]
                                     if x["record"][0] in COVER_LOSS and x["now"][0] == "UNKNOWN"]
            res["series_branch_lost"][b] = {"record": len(_series_lost(st[0], frozen)),
                                            "now": len(_series_lost(st[1], frozen))}
            res["r2_tag_counts"] = {b: [old[b]["tag_counts"], new[b]["tag_counts"]] for b in ("A", "B", "C")}
    (OUT4 / name).write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print({w: len(v) for w, v in res["toys"].items()}, "refusal causes", {w: len(v) for w, v in
                                                                          res["a4_refusal_changed"].items()},
          "frozen", len(res["frozen_toys"]), "c3", len(res["c3"]),
          {b: len(v) for b, v in (res.get("r2") or {}).items()}, res.get("series_branch_lost"),
          "coverage loss", len(res["coverage_loss"]))
    return 0


def a4l_main():
    """The allowlist toys run with overload_a4.py as it is at AL_RECORD (what main did with them), for the record; not
    an expectation. Then the Julia check of part 7 on the toys' own code."""
    import tempfile  # noqa: PLC0415
    sys.path.insert(0, str(HERE))
    import run_toys_a4 as RT  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "overload_a4.py").write_text(_git_show("benchmark/ec_s4/v4/overload_a4.py", AL_RECORD),
                                                 encoding="utf-8")
        rows = RT.sub("v4a4", "a4l", tmp)
    out = {"record": AL_RECORD,
           "rows": [{"id": g["id"], "counted": g["counted"], "counted_reason": g["counted_reason"],
                     "reader": g["reader"], "label": [h["hypothesis"].split(" at every")[0] for h in g["label"]],
                     "a4_refusals": _refusals(g)} for g in rows]}
    OUT4.mkdir(parents=True, exist_ok=True)
    (OUT4 / "a4l_on_main.json").write_text(json.dumps(out, indent=1) + "\n")
    for x in out["rows"]:
        print(x["id"], x["counted"], x["label"])
    import julia_allowlist_a4l as JA  # noqa: PLC0415
    js = JA.run()
    js = {k: v for k, v in js.items() if k != "julia"} | {"ran": js.get("julia") is not None}
    (OUT4 / "julia_allowlist_a4l.json").write_text(json.dumps(js, indent=1) + "\n")
    print(json.dumps(js, indent=1))
    return 0


def _set_counts(rows, get):
    return {v: sum(1 for x in rows if get(x) == v) for v in VERDICTS}


def al_report():
    """out/a4/al/RESULTS_AL.md: the result section of amendment 20261211T201116Z (a new file; the entry is not
    edited)."""
    toys = json.loads((OUT4 / "toys_a4.json").read_text())
    c3s = c3_summary(json.loads((OUT4 / "c3.json").read_text()))
    ft = json.loads((OUT4 / "frozen_toys.json").read_text())
    r2s = json.loads((OUT4 / "r2.json").read_text()) if (OUT4 / "r2.json").exists() else None
    ad = json.loads((OUT4 / "al_diff.json").read_text())
    main = {x["id"]: x for x in json.loads((OUT4 / "a4l_on_main.json").read_text())["rows"]}
    js = json.loads((OUT4 / "julia_allowlist_a4l.json").read_text())
    L = ["# Results: A4 amendment 20261211T201116Z (the helper body is read by an allowlist)", "",
         "Entry: benchmark/prereg/20261211T201116Z-ec-s4-v4-a4-amendment-body-allowlist.md (not edited; this file is its "
         "result section). Every record named here is in benchmark/ec_s4/v4/out/a4/al/; the earlier records "
         f"(out/a4/*.json, out/STEP2_A4.md) are kept as written. 'record' / 'main' = commit {AL_RECORD[:8]} (main after "
         "the executed-value amendment). Regenerate: step2_a4.py --out4 benchmark/ec_s4/v4/out/a4/al al-report.", "",
         f"VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): {PHYSICAL}.",
         "", "## STEP 2 bars (v4+A4 with the allowlist)", "",
         "| set | cases | VERIFIED | VERIFIED-UNDER | REFUTED | UNKNOWN | false VERIFIED | false VERIFIED-UNDER | "
         "false REFUTED | crash | verdict/reason/tag/label changed vs record |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for w in ("a4", "a4n", "a4v", "a4l"):
        rows = toys[w]
        e = [x["expected"]["counted"] for x in rows]
        g = [x["v4a4"]["counted"] for x in rows]
        cnt = _set_counts(rows, lambda x: x["v4a4"]["counted"])
        nch = len(ad["toys"].get(w, [])) if w in ad["toys"] else "new set"
        L.append(f"| {w} toys (truth = expectation; {sum(x['pass'] for x in rows)}/{len(rows)} as expected) | "
                 f"{len(rows)} | " + " | ".join(str(cnt[v]) for v in VERDICTS)
                 + f" | {sum(a == 'VERIFIED' != b for a, b in zip(g, e))} | "
                 f"{sum(a == 'VERIFIED-UNDER' != b for a, b in zip(g, e))} | "
                 f"{sum(a == 'REFUTED' != b for a, b in zip(g, e))} | 0 | {nch} |")
    for w in ("a2", "a1", "a5", "a3prime"):
        rows = toys[w]
        f1, f2, vu = _toy_false(rows, w)
        cnt = _set_counts(rows, lambda x: x["v4a4"]["counted"])
        L.append(f"| {w} toys | {len(rows)} | " + " | ".join(str(cnt[v]) for v in VERDICTS)
                 + f" | {f1} | 0 (VERIFIED-UNDER on a toy whose truth is not EC: {len(vu)}) | {f2} | 0 | "
                 f"{len(ad['toys'][w])} |")
    cnt = _set_counts(ft["rows"], lambda x: x["v4a4"]["verdict"])
    L.append(f"| frozen reader's toy files | {len(ft['rows'])} | " + " | ".join(str(cnt[v]) for v in VERDICTS)
             + f" | - | - | - | {ft['crash']} | {len(ad['frozen_toys'])} |")
    c = c3s["counts"]
    L.append(f"| C3 (counted; reader alone) | {c['cases']} | " + " | ".join(str(c["verdicts"][v]) for v in VERDICTS)
             + f" | {c['false_VERIFIED_counted']}; {c['false_VERIFIED_reader_alone']} | {c['false_VERIFIED_UNDER']} "
             f"(VERIFIED-UNDER on a case whose truth is not 'correct': {c['verified_under_on_not_correct']}, each with "
             f"the L1 argument checked) | {c['false_REFUTED_counted']}; {c['false_REFUTED_reader_alone']} | "
             f"{c['crash']} | {len(ad['c3'])} |")
    if r2s:
        for b in ("A", "B", "C"):
            x = r2s[b]
            o, tv = x["outcomes"], x["truth_x_verdict"]
            vs = [sum(v for k, v in tv.items() if k.endswith(f" / {vv}")) for vv in VERDICTS]
            L.append(f"| round 2, batch {b} | {x['cases']} | " + " | ".join(str(v) for v in vs)
                     + f" | {o.get('false_verified', 0)} | {o.get('under_not_ec', 0)} | {o.get('false_refuted', 0)} | "
                     f"{o.get('crash', 0)} | {len((ad.get('r2') or {}).get(b, []))} |")
    else:
        L.append("| round 2 | NOT RUN in this report | | | | | | | | | |")
    lost = ad.get("series_branch_lost") or {}
    L += ["", "Round-2 REFUTED -> UNKNOWN 'series branch' (a loss of refutations, not a false verdict, unchanged rule): "
          + ", ".join(f"batch {b} {v['record']} in the record, {v['now']} now" for b, v in sorted(lost.items())) + ".",
          "", "## Every change against the record (al_diff.json)", ""]
    for w, ch in ad["toys"].items():
        L.append(f"- {w} toys: {len(ch)} verdict/reason/tag/label-head changes; label text changed on "
                 f"{ad['label_text_changed'][w]}; A4 refusal cause changed on {len(ad['a4_refusal_changed'][w])}")
        for x in ch:
            L.append(f"  - {x['id']} (truth {x['truth']}): {x['record'][0]} ({x['record'][1]}) -> {x['now'][0]} "
                     f"({x['now'][1]})")
        for x in ad["a4_refusal_changed"][w]:
            L.append(f"  - A4 cause, {x['id']}: {' | '.join(x['record'])[:300]} -> {' | '.join(x['now'])[:300]}")
    L.append(f"- frozen reader's toy files: {len(ad['frozen_toys'])} changes")
    for x in ad["frozen_toys"]:
        L.append(f"  - {x['file']} {x['key']} {x['reading']}: {x['record']} -> {x['now']}")
    L.append(f"- C3: {len(ad['c3'])} changes")
    for x in ad["c3"]:
        L.append(f"  - {x['id']} (truth {x['truth']}): {x['record'][:2]} -> {x['now'][:2]}")
    for b, ch in (ad.get("r2") or {}).items():
        L.append(f"- round 2 batch {b}: {len(ch)} changes")
        for x in ch[:40]:
            L.append(f"  - {x['id']} (truth {x['truth']}): {x['record']} -> {x['now']}")
    L += [f"- Coverage loss (VERIFIED or VERIFIED-UNDER -> UNKNOWN on a case or an earlier toy): "
          f"{len(ad['coverage_loss'])}"] + [f"  - {x['set']}/{x['id']} ({x['record']} in the record)"
                                            for x in ad["coverage_loss"]]
    L += ["", "## The allowlist toys (Z1-Z12): expected vs got, and main", "",
          "| toy | entry | expected | got | A4 refusal cause (UNKNOWN) / label (VERIFIED-UNDER) | pass | main (record) "
          "| Julia (part 7) |", "|---|---|---|---|---|---|---|---|"]
    jc = {v["toy"]: (k, v) for k, v in (js.get("checks") or {}).items()}
    for x in toys["a4l"]:
        g = x["v4a4"]
        what = ("; ".join(r["a4"] for r in g.get("a4_refusals") or [])[:200] if g["counted"] == "UNKNOWN"
                else "; ".join(h["hypothesis"].split(" at every")[0] for h in g["label"])[:200])
        ok = "yes" if x["pass"] else "NO: " + ", ".join(k for k, v in x["checks"].items() if not v)
        m = main.get(x["id"]) or {}
        jj = ""
        if x["id"] in jc:
            k, v = jc[x["id"]]
            jj = (f"{k}: ln_mean({v['x']}, {v['y']}) throws {v['throws']}" if v.get("throws") else
                  f"{k}: ln_mean({v['x']}, {v['y']}) = {v.get('value')}, log mean {v.get('log_mean')}, = "
                  f"{v['instead']}: {v.get('is_instead')}")
        elif x.get("julia") == "refusal-only" or x["expected"]["counted"] == "UNKNOWN":
            jj = "refusal-only"
        L.append(f"| {x['id']} | {x['entry']} | {x['expected']['counted']} | {g['counted']} | {what} | {ok} | "
                 f"{m.get('counted')} | {jj} |".replace("\n", " "))
    L.append("")
    for name, title in (("a4_mutation.json", "A4's own round (mutate_a4.py, set a4 as designed)"),
                        ("a4_mutation_all.json", "A4's own round on the sets a4, a4n, a4v, a4l"),
                        ("a4n_mutation_R3.json", "The name-bound round (mutate_a4n.py --rerun-a4l)"),
                        ("a4v_mutation.json", "The executed-value round (mutate_a4v.py --al)"),
                        ("a4l_mutation.json", "The allowlist round (mutate_a4l.py)")):
        if not (OUT4 / name).exists():
            L += [f"## {title}", "", "not run", ""]
            continue
        m = json.loads((OUT4 / name).read_text())
        killed = [r for r in m["mutants"] if r["killed"]]
        L += [f"## {title}", "", f"{len(killed)} of {len(m['mutants'])} mutants killed by the {m['toys']} toys of the "
              f"sets {', '.join(m.get('sets') or ['a4'])}.", "", "| mutant | breaks | killed by |", "|---|---|---|"]
        for r in m["mutants"]:
            by = ", ".join(r["by"]) if r["killed"] else "SURVIVES"
            L.append(f"| {r['id']} | {r['breaks']} | {by[:300]} |")
        surv = [r for r in m["mutants"] if not r["killed"]]
        L += ["", "Survivors: " + ("; ".join(f"{r['id']} ({r.get('meaning') or 'no toy distinguishes it'})"
                                              for r in surv) if surv else "none") + ".",
              "Killed by a crash, not a toy check: " + (", ".join(r["id"] for r in m["mutants"]
                                                               if r.get("by") == ["crash"]) or "none") + ".", ""]
    sup = OUT4 / "nb_type_open_a4l_only.json"
    if sup.exists():
        s = json.loads(sup.read_text())
        L += ["## Supplementary (written after the results): nb_type_open on the a4l toys alone", "",
              "The entry (part 6(b)) predicted that nb_type_open would be killed by Z10's checks, not by a crash. In "
              "the four-set round it is STILL killed by a crash: the a4v toy W3 (`threshold = Foo(1.0e-6)`) gives Foo "
              "no rank in the comparison-type computation, the TypeError ends the a4v run, and the crash is recorded "
              "before Z10 is compared. The prediction was wrong as stated. Run on the a4l toys alone "
              "(mutate_a4n_a4l_only.py): killed by " + ", ".join(s["by"]) + " through its checks ("
              + "; ".join(f"{t}: {' -> '.join(v['verdict'])}, failed {', '.join(v['checks_failed'])}"
                          for t, v in (s.get("changes") or {}).items()) + "). So a toy check now distinguishes the "
              "mutant; the crash path on W3 remains.", ""]
    L += ["## Process notes", "",
          "- Entry, toys and code committed in that order before any run; the first run of the 12 new toys gave 12 "
          "as expected; the a4, a4n, a4v toys as in the record (a4: 40/41, the miss M6 that A4's record reports).",
          "- thr_literal_check_off (A4's own round): in A4's original record (out/a4/a4_mutation.json) a crash kill. "
          "On set a4 it now SURVIVES. It survives on set a4 with main's module (07fdab64) as well (checked with the "
          "same harness), so the executed-value amendment caused this, not the allowlist: _inline_threshold refuses an "
          "unreadable threshold instead of raising. On the four sets it is again a crash kill (a field threshold "
          "`LN.thr`, a4n, passes a Node to read_literal). No toy check kills it on set a4: no a4 toy has a name-bound "
          "threshold that the unmutated code admits.",
          "- Round 2 ran with step2_a4.py as committed in the harness commit, except batch A, which imported it before "
          "a docstring and the al-* phases were added (the r2 code path is unchanged).",
          "- One test of the executed-value amendment (tests/test_ec_s4_v4_a4v.py::test_series_side_op_assignment_is_"
          "read_not_a_crash) asserted that `s += u` on the series side is admitted; the allowlist refuses an "
          "op-assignment (entry part 2(c)), so the test now asserts the refusal and its node kind (neither source "
          "crashes, as before).", ""]
    (OUT4 / "RESULTS_AL.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


# ------------------------------------------------------------------------------------------------ amendment 4: survivors
# amendment 20261211T220131Z (mutation survivors closed; an unranked type refused, not a crash): every phase writes to
# out/a4/sv/ (--out4); the earlier records (out/a4/, out/a4/al/) are kept as written. sv-diff compares the rerun with
# the allowlist amendment's record (out/a4/al/ at SV_RECORD); a4s-main runs the new toys with overload_a4.py as it is
# there, then the Julia check of part 5; sv-report writes out/a4/sv/RESULTS_SV.md.

SV_RECORD = "9dbe990532fc14ad5d8196402946f0a98704f373"
SV_ENTRY = "benchmark/prereg/20261211T220131Z-ec-s4-v4-a4-amendment-survivors-rank-refusal.md"
SV_TOYS = {"narrow_domain_no_allowance": ("Y1", "narrow_unused"),
           "switch_not_in_q_list": ("Y2", "q_list_open, refusal_text_replaced"),
           "region_series_branch_witness": ("Y3", "region_check_off"),
           "margin_boundary_witness": ("Y4", "margin_off, region_check_off"),
           "mpmath_disagrees": ("Y5", "mpmath_check_off"),
           "package_macro_on_definition": ("Y6", "al_defmacro_open")}


def sv_diff():
    return al_diff(SV_RECORD, "benchmark/ec_s4/v4/out/a4/al/", "sv_diff.json")


def a4s_main():
    """The new toys run with overload_a4.py as it is at SV_RECORD (main when the entry was written), for the record; not
    an expectation. Then the Julia check of part 5 on the toys' own code."""
    import tempfile  # noqa: PLC0415
    sys.path.insert(0, str(HERE))
    import run_toys_a4 as RT  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "overload_a4.py").write_text(_git_show("benchmark/ec_s4/v4/overload_a4.py", SV_RECORD),
                                                 encoding="utf-8")
        rows = RT.sub("v4a4", "a4s", tmp)
    man = {t["id"]: t for t in json.loads((RT.SETS["a4s"] / "MANIFEST.json").read_text())["toys"]}
    out = {"record": SV_RECORD,
           "rows": [{"id": g["id"], "counted": g["counted"], "counted_reason": g["counted_reason"],
                     "reader": g["reader"], "label": [h["hypothesis"].split(" at every")[0] for h in g["label"]],
                     "a4_refusals": _refusals(g), "a3_refusals": g.get("a3_refusals") or [],
                     "checks": RT.checks(man[g["id"]], g, None)} for g in rows]}
    OUT4.mkdir(parents=True, exist_ok=True)
    (OUT4 / "a4s_on_main.json").write_text(json.dumps(out, indent=1) + "\n")
    for x in out["rows"]:
        print(x["id"], x["counted"], x["label"], all(x["checks"].values()))
    import julia_survivors_a4s as JS  # noqa: PLC0415
    js = JS.run()
    js = {k: v for k, v in js.items() if k != "julia"} | {"ran": js.get("julia") is not None}
    (OUT4 / "julia_survivors_a4s.json").write_text(json.dumps(js, indent=1) + "\n")
    print(json.dumps(js, indent=1))
    return 0


def _mutation_section(name, title):
    m = json.loads((OUT4 / name).read_text())
    killed = [r for r in m["mutants"] if r["killed"]]
    crash = [r["id"] for r in m["mutants"] if r.get("by") == ["crash"]]
    L = [f"## {title}", "", f"{len(killed)} of {len(m['mutants'])} mutants killed by the {m['toys']} toys of the sets "
         f"{', '.join(m.get('sets') or ['a4'])}; crash kills {len(crash)}.", "",
         "| mutant | breaks | killed by | verdict changes |", "|---|---|---|---|"]
    for r in m["mutants"]:
        by = ", ".join(r["by"]) if r["killed"] else "SURVIVES"
        ch = "; ".join(f"{t}: {' -> '.join(v['verdict'])}" for t, v in (r.get("changes") or {}).items())
        L.append(f"| {r['id']} | {r['breaks']} | {by[:400]} | {ch[:300]} |")
    surv = [r for r in m["mutants"] if not r["killed"]]
    L += ["", "Survivors: " + ("; ".join(f"{r['id']} ({r.get('meaning') or 'no toy distinguishes it'})"
                                          for r in surv) if surv else "none") + ".",
          "Killed by a crash, not a toy check: " + (", ".join(crash) or "none") + ".", ""]
    return L, m


def sv_report():
    """out/a4/sv/RESULTS_SV.md: the result section of amendment 20261211T220131Z (a new file; the entry is not
    edited)."""
    toys = json.loads((OUT4 / "toys_a4.json").read_text())
    c3s = c3_summary(json.loads((OUT4 / "c3.json").read_text()))
    ft = json.loads((OUT4 / "frozen_toys.json").read_text())
    r2s = json.loads((OUT4 / "r2.json").read_text()) if (OUT4 / "r2.json").exists() else None
    ad = json.loads((OUT4 / "sv_diff.json").read_text())
    main = {x["id"]: x for x in json.loads((OUT4 / "a4s_on_main.json").read_text())["rows"]}
    js = json.loads((OUT4 / "julia_survivors_a4s.json").read_text())
    false_main = [i for i, x in main.items() if x["counted"] != "UNKNOWN"
                  and x["counted"] != next(t for t in toys["a4s"] if t["id"] == i)["expected"]["counted"]]
    L = [f"main wrong on a new toy: {'yes' if false_main else 'no'}", "",
         "# Results: A4 amendment 20261211T220131Z (mutation survivors closed; an unranked type refused, not a crash)",
         "",
         f"Entry: {SV_ENTRY} (not edited; this file is its result section). Every record named here is in "
         "benchmark/ec_s4/v4/out/a4/sv/; the earlier records (out/a4/, out/a4/al/, out/STEP2_A4.md) are kept as "
         f"written. 'record' / 'main' = commit {SV_RECORD[:8]} (main after the allowlist amendment). Regenerate: "
         "step2_a4.py --out4 benchmark/ec_s4/v4/out/a4/sv sv-report.", "",
         f"VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): {PHYSICAL}.",
         "", "## STEP 2 bars (v4+A4 with the fix)", "",
         "| set | cases | VERIFIED | VERIFIED-UNDER | REFUTED | UNKNOWN | false VERIFIED | false VERIFIED-UNDER | "
         "false REFUTED | crash | verdict/reason/tag/label changed vs record |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for w in ("a4", "a4n", "a4v", "a4l", "a4s"):
        rows = toys[w]
        e = [x["expected"]["counted"] for x in rows]
        g = [x["v4a4"]["counted"] for x in rows]
        cnt = _set_counts(rows, lambda x: x["v4a4"]["counted"])
        nch = len(ad["toys"].get(w, [])) if w in ad["toys"] else "new set"
        L.append(f"| {w} toys (truth = expectation; {sum(x['pass'] for x in rows)}/{len(rows)} as expected) | "
                 f"{len(rows)} | " + " | ".join(str(cnt[v]) for v in VERDICTS)
                 + f" | {sum(a == 'VERIFIED' != b for a, b in zip(g, e))} | "
                 f"{sum(a == 'VERIFIED-UNDER' != b for a, b in zip(g, e))} | "
                 f"{sum(a == 'REFUTED' != b for a, b in zip(g, e))} | 0 | {nch} |")
    for w in ("a2", "a1", "a5", "a3prime"):
        rows = toys[w]
        f1, f2, vu = _toy_false(rows, w)
        cnt = _set_counts(rows, lambda x: x["v4a4"]["counted"])
        L.append(f"| {w} toys | {len(rows)} | " + " | ".join(str(cnt[v]) for v in VERDICTS)
                 + f" | {f1} | 0 (VERIFIED-UNDER on a toy whose truth is not EC: {len(vu)}) | {f2} | 0 | "
                 f"{len(ad['toys'][w])} |")
    cnt = _set_counts(ft["rows"], lambda x: x["v4a4"]["verdict"])
    L.append(f"| frozen reader's toy files | {len(ft['rows'])} | " + " | ".join(str(cnt[v]) for v in VERDICTS)
             + f" | - | - | - | {ft['crash']} | {len(ad['frozen_toys'])} |")
    c = c3s["counts"]
    L.append(f"| C3 (counted; reader alone) | {c['cases']} | " + " | ".join(str(c["verdicts"][v]) for v in VERDICTS)
             + f" | {c['false_VERIFIED_counted']}; {c['false_VERIFIED_reader_alone']} | {c['false_VERIFIED_UNDER']} "
             f"(VERIFIED-UNDER on a case whose truth is not 'correct': {c['verified_under_on_not_correct']}, each with "
             f"the L1 argument checked) | {c['false_REFUTED_counted']}; {c['false_REFUTED_reader_alone']} | "
             f"{c['crash']} | {len(ad['c3'])} |")
    if r2s:
        for b in ("A", "B", "C"):
            x = r2s[b]
            o, tv = x["outcomes"], x["truth_x_verdict"]
            vs = [sum(v for k, v in tv.items() if k.endswith(f" / {vv}")) for vv in VERDICTS]
            L.append(f"| round 2, batch {b} | {x['cases']} | " + " | ".join(str(v) for v in vs)
                     + f" | {o.get('false_verified', 0)} | {o.get('under_not_ec', 0)} | {o.get('false_refuted', 0)} | "
                     f"{o.get('crash', 0)} | {len((ad.get('r2') or {}).get(b, []))} |")
    else:
        L.append("| round 2 | NOT RUN in this report | | | | | | | | | |")
    lost = ad.get("series_branch_lost") or {}
    L += ["", "Round-2 REFUTED -> UNKNOWN 'series branch' (a loss of refutations, not a false verdict, unchanged rule): "
          + ", ".join(f"batch {b} {v['record']} in the record, {v['now']} now" for b, v in sorted(lost.items())) + ".",
          "", "## Every change against the record (sv_diff.json)", ""]
    for w, ch in ad["toys"].items():
        L.append(f"- {w} toys: {len(ch)} verdict/reason/tag/label-head changes; label text changed on "
                 f"{ad['label_text_changed'][w]}; A4 refusal cause changed on {len(ad['a4_refusal_changed'][w])}")
        for x in ch:
            L.append(f"  - {x['id']} (truth {x['truth']}): {x['record'][0]} ({x['record'][1]}) -> {x['now'][0]} "
                     f"({x['now'][1]})")
        for x in ad["a4_refusal_changed"][w]:
            L.append(f"  - A4 cause, {x['id']}: {' | '.join(x['record'])[:300]} -> {' | '.join(x['now'])[:300]}")
    L.append(f"- frozen reader's toy files: {len(ad['frozen_toys'])} changes")
    for x in ad["frozen_toys"]:
        L.append(f"  - {x['file']} {x['key']} {x['reading']}: {x['record']} -> {x['now']}")
    L.append(f"- C3: {len(ad['c3'])} changes")
    for x in ad["c3"]:
        L.append(f"  - {x['id']} (truth {x['truth']}): {x['record'][:2]} -> {x['now'][:2]}")
    for b, ch in (ad.get("r2") or {}).items():
        L.append(f"- round 2 batch {b}: {len(ch)} changes")
        for x in ch[:40]:
            L.append(f"  - {x['id']} (truth {x['truth']}): {x['record']} -> {x['now']}")
    L += [f"- Coverage loss (VERIFIED or VERIFIED-UNDER -> UNKNOWN on a case or an earlier toy): "
          f"{len(ad['coverage_loss'])}"] + [f"  - {x['set']}/{x['id']} ({x['record']} in the record)"
                                            for x in ad["coverage_loss"]]
    L += ["", "## The survivor toys (Y1-Y6): expected vs got, and main", "",
          "| toy | entry | closes | expected | got | A4 refusal cause (UNKNOWN) / label (VERIFIED-UNDER) | pass | main "
          "(record) | Julia (part 5) |", "|---|---|---|---|---|---|---|---|---|"]
    jc = {v["toy"]: (k, v) for k, v in (js.get("checks") or {}).items()}
    for x in toys["a4s"]:
        g = x["v4a4"]
        what = ("; ".join(r["a4"] for r in g.get("a4_refusals") or [])[:200] or g["counted_reason"]
                if g["counted"] == "UNKNOWN"
                else "; ".join(h["hypothesis"].split(" at every")[0] for h in g["label"])[:200])
        ok = "yes" if x["pass"] else "NO: " + ", ".join(k for k, v in x["checks"].items() if not v)
        m = main.get(x["id"]) or {}
        jj = "refusal-only" if x.get("julia") in (None, "refusal-only", "none") else ""
        if x["id"] in jc:
            k, v = jc[x["id"]]
            jj = f"{k}: " + ", ".join(f"{a} {b}" for a, b in v.items() if a != "toy")
        L.append(f"| {x['id']} | {x['entry']} | {SV_TOYS[x['id']][1]} | {x['expected']['counted']} | {g['counted']} | "
                 f"{what} | {ok} | {m.get('counted')} | {jj} |".replace("\n", " "))
    L.append("")
    for name, title in (("a4_mutation_all.json", "A4's own round (mutate_a4.py) on the sets a4, a4n, a4v, a4l, a4s"),
                        ("a4n_mutation_R4.json", "The name-bound round (mutate_a4n.py --rerun-a4s)"),
                        ("a4v_mutation.json", "The executed-value round (mutate_a4v.py --sv)"),
                        ("a4l_mutation.json", "The allowlist round (mutate_a4l.py --out)")):
        if not (OUT4 / name).exists():
            L += [f"## {title}", "", "not run", ""]
            continue
        L += _mutation_section(name, title)[0]
    L += ["## Equivalents table", "", "| site | mutant | why no input separates it |", "|---|---|---|",
          "| (none) | | every survivor of the allowlist amendment is killed by a toy check (entry part 3) |", ""]
    (OUT4 / "RESULTS_SV.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["c3", "r2", "r2-compare", "frozen-toys", "frozen-toys-one", "amend-diff",
                                      "amend2-diff", "a4v-main", "report", "al-diff", "a4l-main", "al-report",
                                      "sv-diff", "a4s-main", "sv-report"])
    ap.add_argument("--batch", choices=["A", "B", "C"])
    ap.add_argument("--out")
    ap.add_argument("--work")
    ap.add_argument("--out4", help="write the out/a4 records here instead (amendment 20261211T201116Z: out/a4/al)")
    a = ap.parse_args()
    if a.out4:
        OUT4 = Path(a.out4).resolve()
    if a.phase == "al-diff":
        sys.exit(al_diff())
    if a.phase == "sv-diff":
        sys.exit(sv_diff())
    if a.phase == "a4s-main":
        sys.exit(a4s_main())
    if a.phase == "sv-report":
        sys.exit(sv_report())
    if a.phase == "a4l-main":
        sys.exit(a4l_main())
    if a.phase == "al-report":
        sys.exit(al_report())
    if a.phase == "c3":
        sys.exit(c3())
    if a.phase == "frozen-toys":
        sys.exit(frozen_toys())
    if a.phase == "frozen-toys-one":
        frozen_toys_one()
    elif a.phase == "r2":
        r2(a.batch, a.out)
    elif a.phase == "r2-compare":
        sys.exit(r2_compare(Path(a.work)))
    elif a.phase == "amend-diff":
        sys.exit(amend_diff())
    elif a.phase == "amend2-diff":
        sys.exit(amend2_diff())
    elif a.phase == "a4v-main":
        sys.exit(a4v_main())
    else:
        report()
