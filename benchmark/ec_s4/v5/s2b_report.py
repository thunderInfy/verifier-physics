"""Renders dev113/S2B.md from dev113/s2b_trixi.json and dev113/s2b_dev.json (s2b.py). Pure."""
from __future__ import annotations

from collections import Counter

import hyp as H
import s2_report as SR

VERDICTS = ("VERIFIED", "VERIFIED-UNDER", "REFUTED", "UNKNOWN")
PREREG = "benchmark/prereg/20261212T120849Z-ec-s4-v5-s2b-branch-hypotheses.md"


def _c(s) -> str:
    return SR._cell(s)


def _sites(v: dict) -> list[str]:
    out = []
    for rh in v.get("hypothesis", {}).get("readings", []):
        for lit in rh["literals"]:
            for s in lit["sites"]:
                t = H.site_text(s)
                if t not in out:
                    out.append(t)
    return out


def _minimal(v: dict) -> str:
    rs = v.get("hypothesis", {}).get("readings", [])
    forms = sorted({r["minimal"] or r["verbatim"] for r in rs})
    return " ; ".join(forms)


def _pts(v: dict) -> str:
    d = v.get("differential") or {}
    if "counted" not in d:
        return ""
    s = f"{d['counted']['points']} counted"
    if "excluded" in d:
        s += f", {d['excluded']['points']} excluded"
    return s


def _res(x) -> str:
    return "" if x is None else f"{x:.2e}"


def trixi_section(t: dict) -> list[str]:
    rows = t["rows"]
    c = Counter(r["verdict"]["verdict"] for r in rows)
    out = ["## The 13 in-stage Trixi keys", "",
           "Verdict counts: " + ", ".join(f"{k} {c[k]}" for k in VERDICTS) + f". VERIFIED-UNDER: {H.COUNT_SENTENCE}.",
           "", "| key | v5 S2b verdict | hypothesis H (minimal form; verbatim below) | points (Float64, Julia 1.13.4) "
           "| worst counted residual | worst excluded residual (not counted) | v4+A4 (reading S) | agree |",
           "|---|---|---|---|---:|---:|---|---|"]
    for r in rows:
        v = r["verdict"]
        d = v.get("differential") or {}
        a4 = r.get("v4a4") or {}
        a4t = f"{a4.get('verdict')} ({a4.get('reason')})" if a4 else "not run"
        out.append(f"| `{r['key']}` | {v['verdict']}{' ' + _c(v['reason']) if v.get('reason') else ''} | "
                   f"{_c(_minimal(v))[:400]} | {_pts(v)} | {_res((d.get('counted') or {}).get('max_residual'))} | "
                   f"{_res((d.get('excluded') or {}).get('max_residual'))} | {_c(a4t)[:200]} | "
                   f"{'' if r.get('agree') is None else ('yes' if r['agree'] else 'no')} |")
    out += ["", "### Hypotheses verbatim, with call sites", ""]
    for r in rows:
        v = r["verdict"]
        if "hypothesis" not in v:
            continue
        out += [f"**`{r['key']}`** ({v['verdict']})", "", "```"] + v["hypothesis"]["text"] + ["```", ""]
    dis = [r for r in rows if r.get("agree") is False]
    if dis:
        out += ["### Disagreements with v4+A4", ""]
        for r in dis:
            a4 = r["v4a4"]
            out.append(f"- `{r['key']}`: v5 {r['verdict']['verdict']}, v4+A4 {a4['verdict']} ({_c(a4.get('reason'))}; "
                       f"A4 state {a4.get('a4_state')})")
        out.append("")
    return out


def _counts(rows, sfx) -> list[str]:
    labels = sorted({str(r["julia_label_110"]) for r in rows})
    out = ["| verdict | toys | " + " | ".join(f"Julia: {x}" for x in labels) + " |",
           "|---|---:|" + "---:|" * len(labels)]
    for v in VERDICTS:
        ro = [r for r in rows if r["verdict" + sfx]["verdict"] == v]
        cc = Counter(str(r["julia_label_110"]) for r in ro)
        out.append(f"| {v} | {len(ro)} | " + " | ".join(str(cc[x]) for x in labels) + " |")
    return out


def dev_section(d: dict) -> list[str]:
    rows = d["rows"]
    out = ["## Dev toys (f5, a7, codex1)", "",
           "Julia label = the v4 harnesses' (Julia 1.10.14). Differential: J0's driver and point set P on Julia "
           "1.13.4. **off** = base_log_113 off (S2's default); **on** = the default now (Base.Math.log(::Float64) "
           "read as the real log only on an argument shown positive).", ""]
    for title, sfx in (("off", "_off"), ("on, the default now", "_on")):
        out += [f"### Translation outcome against the Julia label ({title})", ""] + SR._table(rows, sfx) + [""]
        out += [f"### Verdicts against the Julia label ({title})", ""] + _counts(rows, sfx)
        out += ["", f"VERIFIED-UNDER: {H.COUNT_SENTENCE}.", ""]
    bad = [(r["set"], r["id"], sfx) for r in rows for sfx, _ in (("_off", 0), ("_on", 1))
           if r["julia_label_110"] == "not EC" and r["verdict" + sfx]["verdict"] in ("VERIFIED", "VERIFIED-UNDER")]
    out += ["### Stop-and-report check: toys labelled not EC that get VERIFIED or VERIFIED-UNDER", "",
            ("none" if not bad else "\n".join(f"- {s} {i} ({x[1:]})" for s, i, x in bad)), ""]
    reasons = Counter(r["verdict_on"].get("reason") or r["verdict_on"]["verdict"] for r in rows)
    out += ["### UNKNOWN reasons (on)", "", "| reason | toys |", "|---|---:|"]
    for k, n in sorted(reasons.items(), key=lambda kv: (-kv[1], kv[0])):
        if k not in VERDICTS:
            out.append(f"| `{_c(k)[:160]}` | {n} |")
    out += ["", "### Per toy (on)", "", "| set | toy | Julia (1.10) | off | on | hypothesis (minimal form) |",
            "|---|---|---|---|---|---|"]
    for r in rows:
        vo, vn = r["verdict_off"], r["verdict_on"]
        out.append(f"| {r['set']} | {r['id']} | {r['julia_label_110']} | {vo['verdict']} {_c(vo.get('reason') or '')[:90]}"
                   f" | {vn['verdict']} {_c(vn.get('reason') or '')[:90]} | {_c(_minimal(vn))[:200]} |")
    return out


def render(t: dict, d: dict) -> str:
    out = ["# v5 S2b: branch predicates as VERIFIED-UNDER hypotheses; Base log on 1.13.4 by default", "",
           f"Generated by `benchmark/ec_s4/v5/s2b.py report`; do not edit by hand. Rule: `{PREREG}`. **Dev sets "
           "only: these numbers are not results** (every set here was seen while building v5; bars are set on blind "
           "sets later). IR: the committed `ir113/` (Julia 1.13.4).", "",
           "VERIFIED-UNDER is not VERIFIED. " + H.VU_SENTENCE.split(". ", 1)[1] + " For the log mean: "
           + H.LOG_MEAN_SENTENCE + " The series branch's residual is not read as exact and no bound on it is claimed.",
           ""]
    out += trixi_section(t) + [""] + dev_section(d)
    return "\n".join(out) + "\n"
