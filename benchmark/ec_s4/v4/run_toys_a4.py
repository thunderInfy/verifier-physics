"""Reader v4 toys after A4 [overload:package-math] with discharge (entry 20261211T103408Z): the A4 toys
(make_toys_a4.py) and every existing v4 toy set (A2, A1 all rounds, A5, A3'), each run three ways, each in its own
subprocess:

  v4a4   = overload_a4: the A3' tripwire and svector_ctor.check_key (A1 pre-pass, v4 reader, A2) under A4's judgment,
           then A4 on the result; counted by overload_a4.combine
  v4a2   = tripwire_v4 + svector_ctor.check_key (the previous v4 state, without A4)
  frozen = a3prime/tripwire_a3 + a3prime/reader (tree 9f067313, the frozen reader)

    uv run python benchmark/ec_s4/v4/run_toys_a4.py [--out DIR]    # DIR/a4/TOYS_A4.md and DIR/a4/toys_a4.json
    uv run python benchmark/ec_s4/v4/run_toys_a4.py --one READER SET [MODULE_DIR]   (internal: JSON rows)

MODULE_DIR (internal, the mutation round): a directory holding a mutated overload_a4.py used in place of this one.
VERIFIED-UNDER is its own verdict everywhere (never counted as VERIFIED).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
OUT = HERE / "out"
SETS = {"a4": HERE / "toys" / "a4", "a4n": HERE / "toys" / "a4n", "a4v": HERE / "toys" / "a4v",
        "a4l": HERE / "toys" / "a4l", "a4s": HERE / "toys" / "a4s",
        "a2": HERE / "toys" / "a2",
        "a1": HERE / "toys" / "a1",
        "a5": HERE / "toys" / "a5", "a3prime": EC / "reader" / "toys" / "a3prime"}
READERS = ("v4a4", "v4a2", "frozen")
A4_SETS = ("a4", "a4n", "a4v", "a4l", "a4s")      # toy sets with expectations of an A4 entry
VERDICTS = ("VERIFIED", "VERIFIED-UNDER", "REFUTED", "UNKNOWN")
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")


def load(toy_dir: Path):
    src, ext = {}, {}
    for p in sorted(toy_dir.rglob("*.jl")):
        rel = str(p.relative_to(toy_dir))
        (ext if rel.startswith("ext/") else src)[rel] = p.read_text(encoding="utf-8")
    return src, ext


def point_check(A4, r, pt):
    """Entry 9 (L10, L11): A4's evaluator at the named point P: the Tadmor residual's enclosure and each helper
    call's q enclosure (with the code's own log branch)."""
    cert = r["certificate"]
    helpers, _ = A4.a4_records(cert)
    if not cert.get("trace") or not cert.get("residuals"):
        return {"evaluated": False}
    p = {k: Fraction(v) for k, v in pt.items()} | {"g": Fraction(1), "a": Fraction(1)}
    res = [x for x in cert["residuals"] if x["check"] == "tadmor"]
    vals, hargs = A4.eval_nodes(cert["trace"], p, [x["node"] for x in res], helpers)
    out = []
    for x, iv in zip(res, vals):
        ok, recs = A4.in_log_branch(cert["trace"], x["node"], hargs, helpers)
        out.append({"direction": x["direction"], "enclosure": None if iv is None else [float(iv.lo), float(iv.hi)],
                    "excludes_zero": iv is not None and not iv.contains_zero(), "all_calls_in_log_branch": ok,
                    "calls": [{"q": c["q"], "q_lo": float(Fraction(c["q_lo"])), "thr": c["thr"]} for c in recs]})
    return {"evaluated": True, "tadmor": out}


def run_one(TW, check, combine, toy_dir: Path, t: dict, mode: str, A4=None) -> dict:
    src, ext = load(toy_dir / t["id"])
    k = t["key"]
    tw = TW.judge_package(src, ext)
    kw = {}
    if mode != "frozen":
        kw = {"claim": k.get("claim", "reals"), "ext": ext}
    if mode == "v4a4":
        kw["domain"] = k.get("domain")
    r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"], direction=k["direction"], **kw)
    got = combine(tw, r)
    a4 = (r.get("certificate") or {}).get("a4") or {}
    row = {"id": t["id"], "counted": got["verdict"], "counted_reason_code": got["reason_code"],
           "counted_reason": got["reason"], "counted_tags": got["tags"], "scope_line": got["scope_line"],
           "scope_assumptions": got["scope_assumptions"], "verdict_text": got["verdict_text"],
           "reader": r["verdict"], "reader_reason_code": r["certificate"].get("reason_code"),
           "reader_reason": r["reason"], "reader_tags": r["tags"],
           "a1": (r.get("a1") or {}).get("state"), "a2": (r.get("a2") or {}).get("state"),
           "a4": (r.get("a4") or {}).get("state"), "label": got.get("label") or [],
           "discharged": got.get("discharged") or [], "a4_refusals": a4.get("refusals") or [],
           "a4_witness": {kk: vv for kk, vv in (a4.get("witness") or {}).items() if kk != "enclosure"} or None,
           # amendment 20261211T220131Z: the A3' refusal text the certificate keeps (read by the a3_refusal check)
           "a3_refusals": [j.get("detail") or "" for j in ((r["certificate"].get("static") or {})
                                                            .get("package_math_refused") or [])]}
    pt = (t.get("expected") or {}).get("point")
    if pt and A4 is not None:
        row["point_check"] = point_check(A4, r, pt)
    return row


def one(reader: str, which: str, module_dir: str | None = None):
    """Run in a fresh process: the chosen reader's modules only."""
    A4 = None
    if reader == "frozen":
        sys.path.insert(0, str(EC / "a3prime"))
        import tripwire_a3 as TW  # noqa: PLC0415
        import ec_check as C  # noqa: PLC0415
        assert Path(C.__file__).resolve().parent == EC / "a3prime" / "reader", C.__file__
        check, combine = C.check_key, TW.combine
    else:
        sys.path.insert(0, str(HERE))
        if module_dir:
            sys.path.insert(0, module_dir)
        import tripwire_v4 as TW  # noqa: PLC0415
        import svector_ctor as A2  # noqa: PLC0415
        assert Path(A2.P.C.__file__).resolve().parent == HERE / "reader", A2.P.C.__file__
        if reader == "v4a4":
            import overload_a4 as A4  # noqa: PLC0415
            assert A4.A2 is A2
            assert module_dir is None or Path(A4.__file__).resolve().parent == Path(module_dir).resolve()
            TW = A4
            check, combine = A4.check_key, A4.combine
        else:
            check, combine = A2.check_key, TW.combine
    manifest = json.loads((SETS[which] / "MANIFEST.json").read_text())["toys"]
    print(json.dumps([run_one(TW, check, combine, SETS[which], t, reader, A4) for t in manifest]))


def sub(reader, which, module_dir=None):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader, which]
                        + ([str(module_dir)] if module_dir else []), capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def _match(h, e):
    """One label / discharged record against its expectation (kind, substrings, function, file, thr, thr_where)."""
    if h["kind"] != e["kind"]:
        return False
    if not all(s in h["hypothesis"] for s in e.get("text") or []):
        return False
    for f in ("function", "thr", "thr_where", "thr_name", "thr_assign", "thr_assign_where", "thr_value",
              "thr_types", "thr_exact", "thr_literal_type", "thr_q_types", "thr_cmp"):
        # thr_name .. thr_types: amendment 20261211T134848Z; thr_exact .. thr_cmp: amendment 20261211T165642Z;
        # compared when the expectation names them
        if e.get(f) is not None and h.get(f) != e[f]:
            return False
    if e.get("file") is not None and e["file"] not in (h.get("file") or ""):
        return False
    if h["kind"] != "domain" and not h.get("file_sha256"):
        return False
    return True


def checks(t, g, frozen=None):
    """The A4 toy checks: verdicts, reason codes, tags, absent tags, the label and the discharged list, the frozen
    reader's verdict and reason when the manifest fixes them."""
    e = t["expected"]
    c = {
        "counted": g["counted"] == e["counted"],
        "counted_reason_code": e["counted_reason_code"] is None or g["counted_reason_code"] == e["counted_reason_code"],
        "reader": g["reader"] == e["reader"],
        "reader_reason_code": e["reader_reason_code"] is None or g["reader_reason_code"] == e["reader_reason_code"],
        "tags": set(e["tags"]) <= set(g["counted_tags"]),
        "tags_absent": not set(e.get("tags_absent") or []) & set(g["counted_tags"]),
        "label": all(any(_match(h, x) for h in g["label"]) for x in e.get("label") or []),
        "discharged": all(any(_match(h, x) for h in g["discharged"]) for x in e.get("discharged") or []),
    }
    if e.get("a4_refusal"):     # amendment 20261211T165642Z: a substring of the A4 refusal cause
        c["a4_refusal"] = any(e["a4_refusal"] in r["a4"] for r in g.get("a4_refusals") or [])
    if e.get("a3_refusal"):     # amendment 20261211T220131Z: a substring of the A3' refusal text the record keeps
        c["a3_refusal"] = any(e["a3_refusal"] in d for d in g.get("a3_refusals") or [])
    if e.get("label_exact") is not None:
        c["label_exact"] = len(g["label"]) == e["label_exact"]
    if frozen is not None:
        if e.get("frozen") is not None:
            c["frozen"] = frozen["reader"] == e["frozen"]
        if e.get("frozen_reason_kept"):
            c["frozen_reason_kept"] = g["counted_reason"] == frozen["counted_reason"]
    if e.get("point"):
        pc = g.get("point_check") or {}
        c["point"] = bool(pc.get("evaluated")) and any(x["excludes_zero"] and x["all_calls_in_log_branch"]
                                                       for x in pc.get("tadmor") or [])
    if e["counted"] == "REFUTED" and e.get("point") is not None:
        w = g.get("a4_witness") or {}
        c["witness_in_log_branch"] = bool(w) and all(x["in_log_branch"] for x in w.get("calls") or []) \
            and bool(w.get("calls"))
    return c


def truth_of(w, t):
    """For the existing sets: EC when the set's own expectation is VERIFIED, not EC when REFUTED, else None (the
    expectation does not fix it)."""
    if w in A4_SETS:
        return None
    return {"VERIFIED": "EC", "REFUTED": "not EC"}.get(t["expected"]["counted"])


def _vr(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


def run_all(module_dir=None, readers=READERS, sets=tuple(SETS)):
    return {(rd, w): sub(rd, w, module_dir if rd == "v4a4" else None) for rd in readers for w in sets}


def main(out: Path, d: Path | None = None) -> int:
    res = run_all()
    rows = {}
    L = ["# Reader v4 toys after A4 [overload:package-math] with discharge: expected vs got, and every change against "
         "the previous v4 state", "",
         "v4+A4 = overload_a4.py (the A3' tripwire, the A1 pre-pass, the v4 reader and A2 under A4's judgment, then "
         "A4); previous v4 = tripwire_v4.py + svector_ctor.py (the A2 state, run now); frozen = a3prime/tripwire_a3.py "
         "+ a3prime/reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad). Expectations: the A4 toys from entry "
         "20261211T103408Z; the A2, A1, A5 and A3' toys keep their own entries' expectations, which A4 is allowed to "
         "move (tightening): for them the table reports the change, not pass/fail. VERIFIED-UNDER is its own "
         "verdict. Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a4.py`.", "",
         f"VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): {PHYSICAL}. "
         "The drop of VERIFIED against the previous v4 and the frozen reader is a relabelling to VERIFIED-UNDER, not "
         "a loss.", ""]
    title = {"a4": "A4 toys (entry 20261211T103408Z)",
             "a4n": "A4 amendment toys, name-bound threshold (entry 20261211T134848Z)",
             "a4v": "A4 amendment toys, executed threshold value (entry 20261211T165642Z)",
             "a4l": "A4 amendment toys, body allowlist (entry 20261211T201116Z)",
             "a4s": "A4 amendment toys, mutation survivors closed (entry 20261211T220131Z)", "a2": "A2 toys",
             "a1": "A1 toys (rounds 1-3)",
             "a5": "A5 toys", "a3prime": "A3' toys (37)"}
    for w in SETS:
        manifest = json.loads((SETS[w] / "MANIFEST.json").read_text())["toys"]
        g4 = {x["id"]: x for x in res[("v4a4", w)]}
        pv = {x["id"]: x for x in res[("v4a2", w)]}
        fr = {x["id"]: x for x in res[("frozen", w)]}
        out_rows = []
        for t in manifest:
            g, p, f = g4[t["id"]], pv[t["id"]], fr[t["id"]]
            row = {"id": t["id"], "entry": t.get("entry"), "expected": t["expected"], "truth": truth_of(w, t),
                   "v4a4": g, "previous_v4": p, "frozen": f}
            if w in A4_SETS:
                c = checks(t, g, f)
                row["checks"], row["pass"] = c, all(c.values())
            out_rows.append(row)
        rows[w] = out_rows
        if w in A4_SETS:
            L += [f"## {title[w]}", "",
                  "| toy | entry | expected | v4+A4 counted | A4 tags | label | discharged | previous v4 | frozen | "
                  "pass |", "|---|---|---|---|---|---|---|---|---|---|"]
            for x in out_rows:
                e, g, p, f = x["expected"], x["v4a4"], x["previous_v4"], x["frozen"]
                ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
                gc = g["counted"] + (f" ({g['counted_reason_code']})" if g["counted_reason_code"] else "")
                tg = " ".join(z.split(":")[-1] for z in g["counted_tags"] if z.startswith("overload:package-math:"))
                lab = "; ".join(h["kind"] + (f" `{h['hypothesis'].split(' at every')[0].split(' (')[0]}`"
                                             if h["kind"] != "domain" else "") for h in g["label"])
                dis = "; ".join(h["kind"] for h in g["discharged"])
                ok = "yes" if x["pass"] else "NO: " + ", ".join(k for k, v in x["checks"].items() if not v)
                L.append(f"| {x['id']} | {x['entry']} | {ex} | {gc} | {tg} | {lab} | {dis} | {p['counted']} | "
                         f"{f['reader']} | {ok} |".replace("\n", " "))
            n = sum(x["pass"] for x in out_rows)
            L += ["", f"{n} / {len(out_rows)} as expected.", ""]
            for x in out_rows:
                if x["v4a4"].get("point_check"):
                    L.append(f"- {x['id']}: named point P: {json.dumps(x['v4a4']['point_check'])}")
                if x["v4a4"].get("a4_witness"):
                    wv = x["v4a4"]["a4_witness"]
                    L.append(f"- {x['id']}: witness pass {wv['pass']} index {wv['index']} point {wv['point']} "
                             f"residual {wv['residual']}; calls in log branch: "
                             f"{[c['in_log_branch'] for c in wv.get('calls') or []]}")
            L.append("")
        else:
            cnt = {v: sum(1 for x in out_rows if x["v4a4"]["counted"] == v) for v in VERDICTS}
            L += [f"## {title[w]}", "", f"v4+A4 counted: {cnt} (of {len(out_rows)}); VERIFIED-UNDER: {PHYSICAL}.",
                  ""]
        moved = [x for x in out_rows if _vr(x["v4a4"]) != _vr(x["previous_v4"])]
        tagged = [x for x in out_rows if _vr(x["v4a4"]) == _vr(x["previous_v4"])
                  and sorted(x["v4a4"]["counted_tags"]) != sorted(x["previous_v4"]["counted_tags"])]
        L += [f"Verdict or reason different from the previous v4 state: {len(moved)} of {len(out_rows)}; tags only: "
              f"{len(tagged)}.", ""]
        for x in moved:
            g, p = x["v4a4"], x["previous_v4"]
            lab = "; ".join(h["hypothesis"].split(" at every")[0].split(" (")[0] for h in g["label"])
            L.append(f"- {x['id']} (truth {x['truth']}): {p['counted']} ({p['counted_reason']}) -> {g['counted']} "
                     f"({g['counted_reason']})" + (f"; label: {lab}" if lab else ""))
        for x in tagged:
            add = sorted(set(x["v4a4"]["counted_tags"]) - set(x["previous_v4"]["counted_tags"]))
            rem = sorted(set(x["previous_v4"]["counted_tags"]) - set(x["v4a4"]["counted_tags"]))
            L.append(f"- {x['id']} (tags only): {x['v4a4']['counted']}, added {add}" + (f", removed {rem}" if rem
                                                                                       else ""))
        L.append("")
    d = d or out / "a4"
    d.mkdir(parents=True, exist_ok=True)
    (d / "toys_a4.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (d / "TOYS_A4.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if all(x["pass"] for x in rows["a4"]) else 1     # a4n / a4v misses are reported in the table


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--dir", help="write toys_a4.json and TOYS_A4.md here (default: OUT/a4)")
    ap.add_argument("--one", nargs="+", metavar="READER SET [MODULE_DIR]")
    a = ap.parse_args()
    if a.one:
        one(*a.one)
    else:
        sys.exit(main(Path(a.out), Path(a.dir) if a.dir else None))
