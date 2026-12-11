"""A1 @muladd scopes against Julia's own parser (entry benchmark/prereg/20261211T094846Z-ec-s4-v4-a1-julia-scope-diff-entry.md).

For every .jl file of the A1 toys (toys/a1/, T1-T29 and M1-M24, src/ and ext/) and of the edge snippets
(toys/a1_julia_edge/, S1-S7): Julia 1.10's parser (julia_scope_diff.jl: JuliaSyntax byte spans, Meta.parseall
LineNumberNode bounds as a cross-check; no package loaded, nothing evaluated) gives each `@muladd` macrocall's first
and last line; muladd_prepass.scan_file gives the pre-pass's scope (line, last_line) or refusal for each application.
Pairs are classed EQUAL / WIDER (pre-pass reaches further: safe) / NARROWER (a failure) / REFUSED (no scope used);
an unpaired item on either side is a COUNT mismatch. Kill rule (A1 toys): any NARROWER or COUNT reopens round 3.

    uv run python benchmark/ec_s4/v4/julia_scope_diff.py [--outdir DIR]    # writes JULIA_SCOPE_DIFF.md + .json

Julia: $JULIA_BIN, else ~/office-persist/julia/bin/julia (as benchmark/ec_s4/a3prime/rerun_differential.py), else
`julia` on PATH. Exits 2 when there is none.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import muladd_prepass as P  # noqa: E402

J = P.J
TOYS = HERE / "toys" / "a1"
EDGE = HERE / "toys" / "a1_julia_edge"
HELPER = HERE / "julia_scope_diff.jl"
OUT = HERE / "out"
ENTRY = "20261211T094846Z-ec-s4-v4-a1-julia-scope-diff-entry.md"
OFFICE_JULIA = Path.home() / "office-persist" / "julia" / "bin" / "julia"

# scan_file's application-loop refusals (the application gets no scope); every other refusal is about the scope's
# contents ((iii), explicit calls) and comes after the scope was made
LOOP_REFUSALS = ("a qualified @muladd", "@muladd applied to nothing", "@muladd before `",
                 "the statement-end scope of an annotation-prefixed function")

# entry item 5: (line of the @muladd, Julia last line, pre-pass last line, class), written before the run
EDGE_EXPECTED = {
    "s1_colon_plus.jl": ("S1", 2, 2, 3, "WIDER"),
    "s2_colon_star_in_function.jl": ("S2", 3, 3, 4, "WIDER"),
    "s3_colon_plus_blank_line.jl": ("S3", 2, 2, 4, "WIDER"),
    "s4_colon_star_comment_line.jl": ("S4", 2, 2, 4, "WIDER"),
    "s5_colon_plus_semicolon.jl": ("S5", 2, 2, 2, "EQUAL"),
    "s6_symbol_tuple_control.jl": ("S6", 2, 2, 2, "EQUAL"),
    "s7_trailing_in.jl": ("S7", 2, 3, 2, "NARROWER"),
}


def julia_bin() -> Path | None:
    for c in (os.environ.get("JULIA_BIN"), OFFICE_JULIA, shutil.which("julia")):
        if c and Path(c).exists():
            return Path(c)
    return None


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inputs() -> list[Path]:
    return sorted(TOYS.rglob("*.jl")) + sorted(EDGE.glob("*.jl"))


def rel(p: Path) -> str:
    return p.relative_to(HERE).as_posix()


def run_julia(jl: Path, files: list[Path]):
    r = subprocess.run([str(jl), "--startup-file=no", "--history-file=no", str(HELPER)] + [str(f) for f in files],
                       capture_output=True, text=True, timeout=600, check=True)
    version, js, ex, err = None, {}, {}, {}
    for line in r.stdout.splitlines():
        f = line.split("\t")
        if f[0] == "V":
            version = f[1]
        elif f[0] == "J":
            js.setdefault(f[1], []).append({"qualified": f[2] == "1", "line": int(f[3]), "last_line": int(f[4])})
        elif f[0] == "E":
            ex.setdefault(f[1], []).append({"qualified": f[2] == "1", "line": int(f[3]), "L": int(f[4]),
                                            "U": int(f[5])})
        elif f[0] == "X":
            err[f[1]] = f[2]
    return version, js, ex, err


def prepass_side(path: str, text: str) -> list[dict]:
    """The pre-pass's applications in token order, each with its outcome: a scope or a loop refusal."""
    try:
        toks = J.tokenize(text)
    except J.JuliaParseError as e:
        return [{"line": None, "outcome": "refused", "why": f"file does not tokenize ({e})"}]
    apps = [toks[i].line for i in P.applications(toks)]
    if not apps:
        return []
    try:
        scopes, _, _, refused = P.scan_file(path, text)
    except (J.JuliaParseError, P.AlignError) as e:
        return [{"line": ln, "outcome": "refused", "why": f"file not read ({e})"} for ln in apps]
    loop = [r for r in refused if r["why"].startswith(LOOP_REFUSALS)]
    out, si, ri = [], 0, 0
    for ln in apps:
        if si < len(scopes) and scopes[si]["line"] == ln:
            s = scopes[si]
            si += 1
            out.append({"line": ln, "outcome": "scope", "last_line": s["last_line"], "form": s["form"]})
        elif ri < len(loop) and loop[ri]["where"] == f"{path}:{ln}":
            out.append({"line": ln, "outcome": "refused", "why": loop[ri]["why"]})
            ri += 1
        else:
            out.append({"line": ln, "outcome": "unaccounted"})
    assert si == len(scopes) and ri == len(loop), (path, scopes, loop)
    return out


def by_line(items: list[dict]) -> dict:
    d = {}
    for it in items:
        d.setdefault(it["line"], []).append(it)
    return d


def compare(files: list[Path], js: dict, ex: dict, err: dict, labels: dict) -> list[dict]:
    rows = []
    for p in files:
        key, text = str(p), p.read_text(encoding="utf-8")
        name = rel(p)
        base = {"file": name, **labels[name]}
        if key in err:
            rows.append({**base, "class": "JULIA PARSE ERROR", "why": err[key]})
            continue
        jl, el = js.get(key, []), ex.get(key, [])
        cross_ok = len(jl) == len(el) and all(a["line"] == b["line"] and a["qualified"] == b["qualified"]
                                              and b["L"] <= a["last_line"] <= b["U"] for a, b in zip(jl, el))
        for a, b in zip(jl, el):
            a["L"], a["U"] = b["L"], b["U"]
        pp = prepass_side(name.split("/", 3)[-1] if name.startswith("toys/a1/") else p.name, text)
        jb, pb = by_line(jl), by_line(pp)
        for ln in sorted(set(jb) | set(pb), key=lambda x: (x is None, x or 0)):
            ja, pa = jb.get(ln, []), pb.get(ln, [])
            for k in range(max(len(ja), len(pa))):
                a = ja[k] if k < len(ja) else None
                b = pa[k] if k < len(pa) else None
                row = {**base, "line": ln}
                if a is not None:
                    row |= {"julia_last_line": a["last_line"], "qualified": a["qualified"], "L": a["L"], "U": a["U"]}
                if b is not None:
                    row["prepass"] = b["outcome"]
                    if b["outcome"] == "scope":
                        row |= {"prepass_last_line": b["last_line"], "form": b["form"]}
                    elif "why" in b:
                        row["why"] = b["why"]
                if a is None or b is None or b["outcome"] == "unaccounted":
                    row["class"] = "COUNT"
                elif b["outcome"] == "refused":
                    row["class"] = "REFUSED"
                else:
                    d = b["last_line"] - a["last_line"]
                    row["class"] = "EQUAL" if d == 0 else "WIDER" if d > 0 else "NARROWER"
                if not cross_ok:
                    row["cross_check"] = "differential inconclusive"
                rows.append(row)
    return rows


def labels_for(files: list[Path]) -> dict:
    man = json.loads((TOYS / "MANIFEST.json").read_text())
    toy = {t["id"]: t["entry"] for t in man["toys"]}
    out = {}
    for p in files:
        name = rel(p)
        if p.parent == EDGE:
            out[name] = {"set": "edge", "id": EDGE_EXPECTED[p.name][0]}
        else:
            tid = p.relative_to(TOYS).parts[0]
            out[name] = {"set": "a1", "id": toy[tid], "toy": tid}
    return out


def summarise(rows: list[dict]) -> dict:
    s = {}
    for st in ("a1", "edge"):
        rs = [r for r in rows if r["set"] == st]
        c = {k: sum(r["class"] == k for r in rs) for k in
             ("EQUAL", "WIDER", "NARROWER", "REFUSED", "COUNT", "JULIA PARSE ERROR")}
        s[st] = {"rows": len(rs), "julia_macrocalls": sum("julia_last_line" in r for r in rs),
                 "prepass_applications": sum("prepass" in r for r in rs),
                 "scopes_compared": sum(r["class"] in ("EQUAL", "WIDER", "NARROWER") for r in rs),
                 "classes": c, "inconclusive": sum("cross_check" in r for r in rs),
                 "files_with_muladd": len({r["file"] for r in rs})}
    a = s["a1"]["classes"]
    s["kill"] = "REOPENS ROUND 3" if a["NARROWER"] or a["COUNT"] or a["JULIA PARSE ERROR"] else "round 3 stands"
    return s


def edge_check(rows: list[dict]) -> list[dict]:
    out = []
    for fn, (sid, ln, jl, pl, cls) in EDGE_EXPECTED.items():
        got = [r for r in rows if r["set"] == "edge" and r["file"].endswith("/" + fn)]
        g = got[0] if len(got) == 1 else {}
        out.append({"id": sid, "file": fn, "expected": [ln, jl, pl, cls],
                    "got": [g.get("line"), g.get("julia_last_line"), g.get("prepass_last_line"), g.get("class")],
                    "as_expected": len(got) == 1 and [g.get("line"), g.get("julia_last_line"),
                                                      g.get("prepass_last_line"), g.get("class")] == [ln, jl, pl, cls]})
    return out


def markdown(res: dict) -> str:
    s = res["summary"]
    a, e = s["a1"], s["edge"]
    L = ["# A1 @muladd scopes vs Julia's parser", "",
         f"Entry `benchmark/prereg/{ENTRY}`. Julia {res['julia_version']} (`--startup-file=no`, no package loaded, "
         "nothing evaluated): JuliaSyntax byte spans give each `@muladd` macrocall's first and last line; "
         "Meta.parseall LineNumberNodes give the cross-check bounds L <= last <= U. Pre-pass: "
         f"`muladd_prepass.scan_file` (sha256 `{res['prepass_sha256']}`). Lines only: a difference within the last "
         "line is not visible here.", "",
         "## A1 toys (T1-T29, M1-M24)", "",
         f"- .jl files scanned: {res['files_scanned']['a1']}, with a @muladd: {a['files_with_muladd']}; "
         f"Julia @muladd macrocalls: {a['julia_macrocalls']}; pre-pass applications: {a['prepass_applications']}; scopes compared: {a['scopes_compared']}",
         "- " + ", ".join(f"{k}: {v}" for k, v in a["classes"].items()),
         f"- cross-check failures (differential inconclusive): {a['inconclusive']}",
         f"- kill rule: **{s['kill']}**", ""]
    odd = [r for r in res["rows"] if r["set"] == "a1" and r["class"] != "EQUAL"]
    L += ["Not EQUAL:", ""] if odd else ["Every A1 pair not listed below is EQUAL.", ""]
    L += [f"- {r['id']} {r['toy']} `{r['file']}`:{r['line']}: {r['class']}"
          + (f" (pre-pass: {r.get('why')})" if r.get("why") else "")
          + (f"; Julia {r['line']}-{r['julia_last_line']}" if "julia_last_line" in r else "")
          + (f"; pre-pass {r['line']}-{r['prepass_last_line']}" if "prepass_last_line" in r else "; no pre-pass scope")
          for r in odd]
    L += ["", "## Edge snippets (entry item 5; not under the kill rule)", "",
          f"- " + ", ".join(f"{k}: {v}" for k, v in e["classes"].items()), "",
          "| id | file | expected (line, Julia last, pre-pass last, class) | got | as expected |",
          "|---|---|---|---|---|"]
    L += [f"| {x['id']} | `{x['file']}` | {x['expected']} | {x['got']} | {'yes' if x['as_expected'] else 'NO'} |"
          for x in res["edge"]]
    L += ["", "## Every pair", "", "| set | id | file | line | Julia last | L..U | pre-pass | pre-pass last | class |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in res["rows"]:
        lu = f"{r['L']}..{r['U']}" if "L" in r else ""
        L.append(f"| {r['set']} | {r['id']} | `{r['file']}` | {r['line']} | {r.get('julia_last_line', '')} | {lu} | "
                 f"{r.get('prepass', '')} | {r.get('prepass_last_line', '')} | {r['class']} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", type=Path, default=OUT)
    args = ap.parse_args(argv)
    jl = julia_bin()
    if jl is None:
        print("no Julia binary", file=sys.stderr)
        return 2
    files = inputs()
    version, js, ex, err = run_julia(jl, files)
    rows = compare(files, js, ex, err, labels_for(files))
    res = {"entry": ENTRY, "julia_version": version, "prepass_sha256": sha(HERE / "muladd_prepass.py"),
           "helper_sha256": sha(HELPER), "inputs": {rel(p): sha(p) for p in files},
           "files_scanned": {"a1": sum(p.parent != EDGE for p in files), "edge": sum(p.parent == EDGE for p in files)}}
    res["summary"] = summarise(rows)
    res["edge"] = edge_check(rows)
    res["rows"] = rows
    args.outdir.mkdir(parents=True, exist_ok=True)
    (args.outdir / "julia_scope_diff.json").write_text(json.dumps(res, indent=1) + "\n")
    (args.outdir / "JULIA_SCOPE_DIFF.md").write_text(markdown(res))
    print(json.dumps(res["summary"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
