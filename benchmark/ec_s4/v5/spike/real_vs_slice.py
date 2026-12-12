"""v5 S1b: does the typed IR of our 13 Trixi keys, read from the spike's *slice* (ir_inventory.jl, kind trixi), match
the IR Julia gives for the real Trixi.jl package (kind trixi_real)? Inventory only: no translator, no verdict.

Three configurations, each key in its own fresh Julia process through ir_inventory.jl (the same walker; only the
loader differs) and ir_inventory.py's run_one / classify / boundary_walk:
  s110  slice, Julia 1.10.14 + StaticArrays 1.9.26 (the spike's own run, repeated here to get the IR text)
  s113  slice, Julia 1.13.4, from the h3 Trixi.jl environment (same Trixi source, same StaticArrays)
  r113  real Trixi.jl (`using Trixi`), Julia 1.13.4, the same environment
s113 vs r113 is "slice vs real"; s110 vs s113 is "1.10 vs 1.13". s113 and r113 run twice (stability).

    uv run python benchmark/ec_s4/v5/spike/real_vs_slice.py run [--raw DIR] [--configs s110,s113,r113] [--keys ID,..]
    uv run python benchmark/ec_s4/v5/spike/real_vs_slice.py report [--raw DIR]   # REAL_VS_SLICE.{json,md}

Julia 1.13.4 and the Trixi.jl environment are the h3 install (H3 below, read-only): its Manifest.toml is copied into
a temp project that also lists StaticArrays and MuladdMacro as direct dependencies (the walker and the slice's
preamble `using` them; both are already in that manifest, so nothing is resolved), with a fresh depot first in
JULIA_DEPOT_PATH so nothing in the h3 depots is written.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import tomllib
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ir_inventory as IRI  # noqa: E402

ROOT = IRI.ROOT
W0708_LINK = Path("/tmp/w0708")          # the h3 manifest names Trixi's source through this path
H3 = IRI.W0708 / "h3" / "r7" / "trixi-framework__Trixi.jl"
H3_SRC = W0708_LINK / "h3" / "r7" / "trixi-framework__Trixi.jl" / "src"
JULIA113 = IRI.W0708 / "julia" / "bin" / "julia"
RAW = Path("/tmp/ec_s4_v5_real_vs_slice_raw")
OUT_JSON = HERE / "real_vs_slice.json"
OUT_MD = HERE / "REAL_VS_SLICE.md"
PARALLEL = 2
CONFIGS = {
    "s110": {"what": "slice, Julia 1.10.14", "kind": "trixi", "julia": "1.10", "runs": ("1",)},
    "s113": {"what": "slice, Julia 1.13.4", "kind": "trixi", "julia": "1.13", "runs": ("1", "2")},
    "r113": {"what": "real Trixi.jl, Julia 1.13.4", "kind": "trixi_real", "julia": "1.13", "runs": ("1", "2")},
}
COUNT_FIELDS = ("kinds", "intrinsics", "builtins", "dynamic_calls", "invokes", "noreturn_invokes", "foreigncalls",
                "news", "float_literals")


# ---------------------------------------------------------------- environments
def env113(tmp: Path) -> dict:
    proj = tmp / "proj113"
    proj.mkdir(parents=True, exist_ok=True)
    src = (H3 / "jl" / "Project.toml").read_text()
    extra = ('MuladdMacro = "46d2c3a1-f734-5fdb-9937-b9b9aeba4221"\n'
             'StaticArrays = "90137ffa-7385-5640-81b9-e52037218182"\n')
    if "[deps]\n" not in src:
        raise SystemExit("h3 Project.toml has no [deps] section")
    (proj / "Project.toml").write_text(src.replace("[deps]\n", "[deps]\n" + extra, 1))
    (proj / "Manifest.toml").write_bytes((H3 / "jl" / "Manifest.toml").read_bytes())
    (tmp / "depot113").mkdir(exist_ok=True)
    env = dict(os.environ)
    env["JULIA_LOAD_PATH"] = f"{proj}:@stdlib"
    env["JULIA_DEPOT_PATH"] = ":".join([str(tmp / "depot113"), str(H3 / "depot"), str(IRI.W0708 / "depot")])
    env["JULIA_PKG_PRECOMPILE_AUTO"] = "0"
    return env


def available() -> str | None:
    """None when every configuration can run here, else why not."""
    if not IRI.julia_bin():
        return "no Julia 1.10.14"
    if not JULIA113.exists():
        return "no Julia 1.13.4 under the h3 install"
    if not (H3_SRC / "src" / "Trixi.jl").exists():
        return "no h3 Trixi.jl source (the /tmp/w0708 link is missing?)"
    if not IRI.CLONE.is_dir():
        return "no Trixi.jl clone"
    return None


def provenance() -> dict:
    def toml_field(text, field):
        m = re.search(rf'^{field} = "([^"]+)"', text, re.M)
        return m.group(1) if m else None

    clone_head = subprocess.run(["git", "-C", str(IRI.CLONE), "rev-parse", "HEAD"], capture_output=True,
                                text=True).stdout.strip()
    h3_id = (H3_SRC / ".h3_commit").read_text().strip()
    diff = subprocess.run(["diff", "-rq", str(H3_SRC / "src"), str(IRI.CLONE / "src")], capture_output=True,
                          text=True)
    man = tomllib.loads((H3 / "jl" / "Manifest.toml").read_text())["deps"]
    run14 = json.loads((IRI.EC / "run" / "out14_13" / "SUMMARY.json").read_text())
    return {
        "keys_md_trixi_id": IRI.CLONE_COMMIT,
        "run14_clone_id": run14.get("clone_commit"),
        "run14_clone_clean": run14.get("clone_clean"),
        "spike_clone_head": clone_head,
        "h3_source_id": h3_id,
        "h3_versions_json": json.loads((H3 / "versions.json").read_text()),
        "trixi_version_clone": toml_field((IRI.CLONE / "Project.toml").read_text(), "version"),
        "trixi_version_h3": toml_field((H3_SRC / "Project.toml").read_text(), "version"),
        "h3_src_equals_clone_src": diff.returncode == 0 and not diff.stdout,
        "h3_manifest_sha256": hashlib.sha256((H3 / "jl" / "Manifest.toml").read_bytes()).hexdigest(),
        "h3_manifest_staticarrays": man["StaticArrays"][0]["version"],
        "h3_manifest_muladdmacro": man["MuladdMacro"][0]["version"],
        "julia113_sha256": hashlib.sha256(JULIA113.read_bytes()).hexdigest(),
    }


# ---------------------------------------------------------------- run
def jobs_for(cfg: str, keys):
    c = CONFIGS[cfg]
    out = []
    for k in keys:
        j = dict(k, kind=c["kind"], path=str(IRI.CLONE if cfg == "s110" else H3_SRC))
        out.append(j)
    return out


def fname(j):
    return j["id"].replace("/", "_").replace(":", "_")


def cmd_run(raw: Path, configs, only):
    why = available()
    if why:
        print(f"skipped: {why}")
        return 0
    raw.mkdir(parents=True, exist_ok=True)
    keys = IRI.trixi_keys()
    head = subprocess.run(["git", "-C", str(IRI.CLONE), "rev-parse", "HEAD"], capture_output=True, text=True).stdout
    if head.strip() != IRI.CLONE_COMMIT:
        raise SystemExit(f"clone is at {head.strip()!r}, not {IRI.CLONE_COMMIT}")
    if only:
        keys = [k for k in keys if k["id"] in only]
    envs = {"1.10": IRI.julia_env(raw / "env110"), "1.13": env113(raw / "env113")}
    bins = {"1.10": IRI.julia_bin(), "1.13": str(JULIA113)}
    tasks = []
    for cfg in configs:
        for run in CONFIGS[cfg]["runs"]:
            d = raw / cfg / run
            d.mkdir(parents=True, exist_ok=True)
            for j in jobs_for(cfg, keys):
                o = d / f"{fname(j)}.json"
                if not o.exists():
                    tasks.append((cfg, j, o))
    print(f"{len(tasks)} Julia runs to do", flush=True)

    def one(cfg, j, o):
        v = CONFIGS[cfg]["julia"]
        env = dict(envs[v], IR_DUMP=str(o.with_suffix(".ir.txt")))
        IRI.run_one(bins[v], env, j, o)

    with cf.ThreadPoolExecutor(PARALLEL) as ex:
        futs = {ex.submit(one, *t): t for t in tasks}
        for i, f in enumerate(cf.as_completed(futs), 1):
            f.result()
            cfg, j, o = futs[f]
            rec = json.loads(o.read_text())
            print(f"[{i}/{len(tasks)}] {cfg}/{o.parent.name}/{o.name}: load={rec.get('load')} "
                  f"walk={rec.get('walk')} {rec.get('error') or ''}", flush=True)
    (raw / "provenance.json").write_text(json.dumps(provenance(), indent=1))
    return 0


# ---------------------------------------------------------------- compare (pure)
MODULE_NAMES = re.compile(r"\b(?:Main\.)?TrixiSlice\b")


def normalise_ir(text: str) -> str:
    """The canonical IR text with the defining module's name made the same for slice and real (the slice's module is
    `TrixiSlice`, the package's is `Trixi`); nothing else is changed."""
    return MODULE_NAMES.sub("Trixi", text)


STMT = re.compile(r"^(\d+) (.*) :: (.*)$")
BOUNDSCHECK_STMT = "$(Expr(:boundscheck, true))"
FOREIGN_TUPLE_TEXT = re.compile(r'Expr\(:foreigncall, :\(\("([^"]+)",\)\)')


def dataflow_text(text: str) -> str:
    """The canonical IR text reduced to its dataflow, for comparing across Julia versions: `goto %n` and `nothing`
    statements (the control-flow skeleton inlining leaves) and `:boundscheck` statements are dropped; value
    statements are renumbered in order; a reference to a dropped :boundscheck becomes `true` (its 1.10 spelling);
    jump targets and phi edges (which name statements, not values) become `%_`; the foreigncall name tuple
    ("x",) becomes "x". Approximation: two IRs with the same dataflow text compute the same values in the same order
    from the same operands, but may branch differently; GotoIfNot conditions and phi values are kept."""
    blocks, cur = [], None
    for line in normalise_ir(text).splitlines():
        m = STMT.match(line)
        if not m:
            cur = (line, [])
            blocks.append(cur)
        else:
            cur[1].append((int(m.group(1)), m.group(2), m.group(3)))
    out = []
    for head, stmts in blocks:
        out.append(head)
        keep, bc, kept = {}, set(), []
        for i, st, ty in stmts:
            if (st.startswith("goto %") and " if not " not in st) or st == "nothing":
                continue
            if st == BOUNDSCHECK_STMT:
                bc.add(i)
                continue
            keep[i] = len(kept) + 1
            kept.append((st, ty))

        def ref(mm, keep=keep, bc=bc):
            j = int(mm.group(1))
            return "true" if j in bc else (f"%{keep[j]}" if j in keep else "%_")

        for n, (st, ty) in enumerate(kept, 1):
            st = FOREIGN_TUPLE_TEXT.sub(r'Expr(:foreigncall, "\1"', st)
            st = re.sub(r"^goto %\d+", "goto %_", st)
            st = re.sub(r"%\d+ =>", "%_ =>", st)
            st = re.sub(r"%(\d+)", ref, st)
            out.append(f"{n} {st} :: {ty}")
    return "\n".join(out) + "\n"


def _norm(x):
    """normalise_ir on every string (keys and values) of a JSON-like value."""
    if isinstance(x, str):
        return normalise_ir(x)
    if isinstance(x, dict):
        return {_norm(k): _norm(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_norm(v) for v in x]
    return x


FOREIGN_TUPLE = re.compile(r'^\("([^"]+)",\) (\[\w+\])$')
GETFIELD_BOOL = re.compile(r"^getfield\((NTuple\{\d+, Float64\}|Tuple\{Float64(?:, Float64)*\}), (\d+), Bool\)$")


def respell_113(rec: dict) -> tuple[dict, list[str]]:
    """Julia 1.13's spellings of two things the spike's minimal allowlist names in their 1.10 form, mapped back:
      - a foreigncall whose name is the tuple ("llvm.log.f64",) -> the name llvm.log.f64;
      - getfield(<Float64 tuple>, <literal index>, %b) where %b = Expr(:boundscheck, true) -> getfield(..., true),
        and the :boundscheck statements themselves dropped -- only when the method's :boundscheck count equals its
        count of such getfields (each flag feeds one tuple read), so no :boundscheck is dropped that feeds anything
        else. Anything else is left as is and the spike's classifier runs unchanged on the result.
    Returns the respelled record and what was changed."""
    rec = json.loads(json.dumps(rec))
    done = Counter()
    for m in rec.get("methods", {}).values():
        fc = {}
        for k, n in m["foreigncalls"].items():
            mt = FOREIGN_TUPLE.match(k)
            if mt:
                done["foreigncall name tuple -> name"] += n
                k = f"{mt.group(1)} {mt.group(2)}"
            fc[k] = fc.get(k, 0) + n
        m["foreigncalls"] = fc
        nbool = sum(n for k, n in m["builtins"].items() if GETFIELD_BOOL.match(k))
        if nbool and m["boundscheck_exprs"] == nbool and m["kinds"].get("Expr:boundscheck") == nbool:
            b = {}
            for k, n in m["builtins"].items():
                mt = GETFIELD_BOOL.match(k)
                if mt:
                    k = f"getfield({mt.group(1)}, {mt.group(2)}, true)"
                b[k] = b.get(k, 0) + n
            m["builtins"] = b
            m["boundscheck_exprs"] = 0
            del m["kinds"]["Expr:boundscheck"]
            # the :boundscheck statement has type Bool (concrete): nothing to drop from nonconcrete
            done["getfield(tuple, i, %boundscheck) -> getfield(tuple, i, true)"] += nbool
    return rec, sorted(f"{k}: {v}" for k, v in done.items())


def summary(rec: dict, ir_text: str | None) -> dict:
    s = {"load": rec.get("load"), "construct": rec.get("construct"), "walk": rec.get("walk"),
         "error": rec.get("error"), "julia": rec.get("julia"), "staticarrays": rec.get("staticarrays"),
         "trixi_version": rec.get("trixi_version"), "trixi_preferences": rec.get("trixi_preferences"),
         "slice_stubs": rec.get("slice_stubs"), "method": rec.get("method"),
         "method_module": rec.get("method_module"), "method_is_key": rec.get("method_is_key"),
         "rettype": rec.get("rettype"), "equations": rec.get("equations"), "ir_sha256": rec.get("ir_sha256"),
         "ir_lines": rec.get("ir_lines")}
    if rec.get("walk") != "ok":
        return s
    order, _ = IRI.boundary_walk(rec["methods"])
    tot = {f: Counter() for f in COUNT_FIELDS}
    nonconc, unreach, thr, stmts = [], 0, 0, 0
    for k in order:
        m = rec["methods"][k]
        for f in COUNT_FIELDS:
            tot[f].update(m.get(f, {}))
        nonconc += m["nonconcrete"]
        unreach += m["unreachable"]
        thr += m["throw_builtin"]
        stmts += m["statements"]
    s["counts"] = {f: dict(sorted(v.items())) for f, v in tot.items()}
    s["counts"].update(nonconcrete=nonconc, unreachable=unreach, throw_builtin=thr, statements=stmts,
                       methods_read=len(order), methods_visited_all=len(rec["methods"]))
    s["intrinsic_names"] = sorted({IRI._operands(x)[0] for x in tot["intrinsics"]})
    c = IRI.classify(rec)
    s["coverage"] = {"status": c["status"], "reasons": c["reasons"], "throw_paths": c["throw_paths"],
                     "libm": c["libm"]}
    r2, changed = respell_113(rec)
    c2 = IRI.classify(r2)
    s["coverage_113_spellings"] = {"status": c2["status"], "reasons": c2["reasons"],
                                   "throw_paths": c2["throw_paths"], "libm": c2["libm"], "respelled": changed}
    if ir_text is not None:
        s["ir_text_sha256"] = hashlib.sha256(ir_text.encode()).hexdigest()
        s["ir_norm_sha256"] = hashlib.sha256(normalise_ir(ir_text).encode()).hexdigest()
        df = dataflow_text(ir_text)
        s["ir_dataflow_sha256"] = hashlib.sha256(df.encode()).hexdigest()
        s["ir_dataflow_lines"] = df.count("\n")
    keep = {k: s.pop(k) for k in ("method_module", "slice_stubs")}
    s = _norm(s)        # module names in signatures (TrixiSlice vs Trixi) do not count as a difference
    s.update(keep)
    return s


def count_diff(a: dict, b: dict) -> dict:
    """Per count field, the entries whose counts differ: {field: {entry: [a, b]}}; plus scalar fields that differ."""
    out = {}
    ca, cb = a.get("counts", {}), b.get("counts", {})
    for f in COUNT_FIELDS:
        x, y = ca.get(f, {}), cb.get(f, {})
        d = {k: [x.get(k, 0), y.get(k, 0)] for k in sorted(set(x) | set(y)) if x.get(k, 0) != y.get(k, 0)}
        if d:
            out[f] = d
    for f in ("nonconcrete", "unreachable", "throw_builtin", "statements", "methods_read"):
        if ca.get(f) != cb.get(f):
            out[f] = [ca.get(f), cb.get(f)]
    for f in ("rettype", "method", "method_is_key"):
        if a.get(f) != b.get(f):
            out[f] = [a.get(f), b.get(f)]
    for f in ("coverage", "coverage_113_spellings"):
        if a.get(f, {}).get("status") != b.get(f, {}).get("status"):
            out[f] = [a.get(f, {}).get("status"), b.get(f, {}).get("status")]
    return out


def text_diff(a: str | None, b: str | None, n: int = 60, dataflow: bool = False) -> list[str]:
    if a is None or b is None:
        return []
    f = dataflow_text if dataflow else normalise_ir
    d = list(difflib.unified_diff(f(a).splitlines(), f(b).splitlines(), "a", "b", n=0, lineterm=""))
    return d[:n] + ([f"... ({len(d) - n} more diff lines)"] if len(d) > n else [])


def _strip_paths(text: str, raw: Path) -> str:
    for p, rep in ((str(raw), "<raw>"), (str(H3_SRC), "<h3 Trixi.jl>"), (str(IRI.CLONE), "<Trixi.jl clone>"),
                   (str(ROOT), "<repo>"), (str(IRI.W0708), "<w0708>"), ("/tmp/w0708", "<w0708>"),
                   (str(Path.home()), "~"), ("/tmp/", "<tmp>/")):
        text = text.replace(p, rep)
    return text


def build(raw: Path) -> dict:
    recorded = {r["job"]["id"]: r for r in json.loads(IRI.OUT_JSON.read_text())["rows"]
                if r["job"]["set"] == "trixi"}
    rows = []
    for k in IRI.trixi_keys():
        row = {"id": k["id"], "key_id": k["key_id"], "name": k["name"], "system": k["system"],
               "direction": k["direction"], "configs": {}}
        texts = {}
        for cfg, c in CONFIGS.items():
            runs = {}
            for run in c["runs"]:
                o = raw / cfg / run / f"{fname(k)}.json"
                rec = json.loads(o.read_text()) if o.exists() else {"load": "not run"}
                t = o.with_suffix(".ir.txt")
                text = t.read_text() if t.exists() else None
                runs[run] = (rec, text)
            rec1, text1 = runs["1"]
            s = summary(rec1, text1)
            s["ir_sha256_runs"] = [runs[r][0].get("ir_sha256") for r in c["runs"]]
            # one run (s110): its check is against the spike's record (two runs there), not here
            s["stable"] = (len(set(s["ir_sha256_runs"])) == 1 and s["ir_sha256_runs"][0] is not None
                           if len(c["runs"]) > 1 else None)
            row["configs"][cfg] = s
            texts[cfg] = text1
        rec_row = recorded[k["id"]]
        row["s110_matches_recorded_sha"] = row["configs"]["s110"].get("ir_sha256") == rec_row["ir_sha256"]
        row["s110_matches_recorded_coverage"] = (row["configs"]["s110"].get("coverage", {}).get("status")
                                                 == rec_row["coverage"]["status"])
        s113, r113, s110 = (row["configs"][x] for x in ("s113", "r113", "s110"))
        for name, (x, y, a, b) in {"slice_vs_real": ("s113", "r113", s113, r113),
                                   "v110_vs_v113": ("s110", "s113", s110, s113)}.items():
            row[name] = {f"{h}_equal": a.get(h) is not None and a.get(h) == b.get(h)
                         for h in ("ir_sha256", "ir_norm_sha256", "ir_dataflow_sha256")}
            row[name]["count_diff"] = count_diff(a, b)
            row[name]["text_diff"] = text_diff(texts[x], texts[y])
            row[name]["dataflow_diff"] = text_diff(texts[x], texts[y], dataflow=True)
        rows.append(row)
    prov = provenance()       # read from the files at report time (needs the h3 install, as the raw runs do)
    data = {"what": "v5 S1b: typed IR of the 13 in-stage Trixi keys, slice (spike loader) vs the real Trixi.jl "
                    "package, on Julia 1.10.14 and 1.13.4. Generated by benchmark/ec_s4/v5/spike/real_vs_slice.py "
                    "report; do not edit by hand.",
            "configs": {k: v["what"] for k, v in CONFIGS.items()},
            "provenance": prov, "rows": rows,
            "totals": totals(rows), "explanations": EXPLANATIONS}
    text = _strip_paths(json.dumps(data, indent=1, sort_keys=True), raw) + "\n"
    return json.loads(text)


def totals(rows) -> dict:
    t = Counter()
    for r in rows:
        t["keys"] += 1
        for p in ("slice_vs_real", "v110_vs_v113"):
            for h in ("ir_sha256", "ir_norm_sha256", "ir_dataflow_sha256"):
                t[f"{p}_{h}_equal"] += r[p][f"{h}_equal"]
            t[f"{p}_counts_equal"] += not r[p]["count_diff"]
        t["s110_matches_recorded_sha"] += r["s110_matches_recorded_sha"]
        for cfg, s in r["configs"].items():
            t[f"{cfg}_walk_ok"] += s.get("walk") == "ok"
            if s.get("stable") is not None:
                t[f"{cfg}_stable_two_runs"] += s["stable"]
            t[f"{cfg}_covered"] += s.get("coverage", {}).get("status") == "covered"
            t[f"{cfg}_covered_113_spellings"] += s.get("coverage_113_spellings", {}).get("status") == "covered"
            t[f"{cfg}_method_is_key"] += bool(s.get("method_is_key"))
    return dict(sorted(t.items()))


# Hand-written readings of the differences the runs show (written after the runs; the report prints them, the test
# checks the JSON carries this text).
EXPLANATIONS: dict[str, str] = {
    "Which Trixi.jl": (
        "Both sides are the same upstream id: KEYS.md, run14.py and run 14's SUMMARY.json name it, the spike's "
        "clone is checked out at it, and the h3 install exported its source from it (`src/.h3_commit`, written by "
        "benchmark/claims_r7/rebuild_env_r7.sh from population_archives.json); `diff -rq` finds no difference "
        "between the two `src/` trees. Version string 0.18.7-DEV in both. The spike's FINDINGS.md called the h3 "
        "one a later version; it is not."),
    "Slice vs real": (
        "On Julia 1.13.4 the slice and `using Trixi` give the same canonical IR text, byte for byte, for all 13 "
        "keys (the raw sha256, not only the module-normalised one), the same counts of every statement kind, "
        "intrinsic, builtin, invoke, foreigncall, `new` and Float64 literal, the same method (the key's own file "
        "and line), return type and coverage. So nothing the full package adds outside math.jl and the "
        "equations files (its other files, its dependencies, the three extensions loaded, any method they add "
        "to Base) reaches the optimized IR of these keys at these argument types (Float64 SVector states, Int "
        "orientation or Float64 SVector normal, gamma 1.4), and none of the four stubbed names occurs. One "
        "condition: the real package reads its log/sqrt preferences from the environment, and here they are the "
        "defaults (log_Trixi_NaN, sqrt_Trixi_NaN, recorded per run), which are also what the slice hard-codes. "
        "With a non-default preference the real package's `log` would be spelled differently and the slice "
        "would not follow."),
    "Julia 1.10.14 vs 1.13.4": (
        "The canonical text differs on every key, in three ways only, and the dataflow text (control-flow "
        "skeleton dropped, SSA renumbered, (a) and (b) mapped back) is identical on all 13: the same Float64 "
        "operations, in the same order, on the same operands and literals; the multisets of intrinsics, invokes "
        "(none), throw paths (none), PhiNodes and GotoIfNots are unchanged. (a) Bounds-check flags: 1.10 writes "
        "a tuple read as `getfield(t, i, true)`; 1.13 writes `%b = $(Expr(:boundscheck, true))` then "
        "`getfield(t, i, %b)` (126 :boundscheck statements over the 13 keys, each feeding exactly one "
        "getfield on a Float64 tuple at an in-range literal index, so the flag decides nothing at run time). "
        "The spike's statement that optimized IR has zero :boundscheck expressions is a 1.10 fact. (b) The "
        "llvmcall name of Trixi's `log` (`llvm.log.f64`) is stored as the 1-tuple (\"llvm.log.f64\",) instead "
        "of a bare string; same callee (11 keys, 22 calls). (c) Inlining leaves a different skeleton: over the 13 keys "
        "`nothing` statements 472 -> 64 and GotoNodes 753 -> 743 (PhiNodes 40, GotoIfNots 28 in both), so "
        "statements total 2586 -> 2294 (with the 126 :boundscheck statements added on 1.13). We did "
        "not bisect which release between 1.10 and 1.13 made (a) and (b)."),
    "Allowlist": (
        "The minimal allowlist as FINDINGS.md states it (and ir_inventory.py's classify applies it) covers 13/13 "
        "keys on 1.10.14 and 0/13 on 1.13.4, for the slice and the real package alike; on 1.13 every refusal "
        "reason is (a) or (b) above: the `Expr:boundscheck` statement kind, `getfield(<Float64 tuple>, i, "
        "Bool)`, and the tuple-named foreigncall. With those two spellings mapped back to their 1.10 forms "
        "(respell_113: only where every :boundscheck of a method feeds one tuple getfield) the same classifier "
        "covers 13/13 on 1.13.4, slice and real, with no throw path and no non-concrete type. So a v5 built on "
        "1.13 needs two more spelling entries (a :boundscheck flag on an in-range literal tuple read; the "
        "1-tuple foreigncall name), and no new intrinsic, builtin, invoke or libm target, for these 13 keys."),
    "Not shown here": (
        "Only the 13 Trixi keys were rerun on 1.13.4; the f5, a7 and codex1 toys were not, and (a) and (b) will "
        "change their classification there too. Real Trixi.jl was not loaded on 1.10.14 (its dependencies are "
        "not in that depot), so slice = real on 1.10 is inferred (slice = real on 1.13, and the 1.10 slice has "
        "the 1.13 dataflow), not measured. One argument-type set per key, as in the spike."),
}


# ---------------------------------------------------------------- report
def render(d: dict) -> str:
    import real_vs_slice_report as R  # noqa: PLC0415
    return R.render(d)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "report"))
    ap.add_argument("--raw", type=Path, default=RAW)
    ap.add_argument("--configs", default=",".join(CONFIGS))
    ap.add_argument("--keys", default="")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        return cmd_run(a.raw, a.configs.split(","), set(filter(None, a.keys.split(","))))
    data = build(a.raw)
    OUT_JSON.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")
    OUT_MD.write_text(render(data))
    print(f"wrote {OUT_JSON.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
