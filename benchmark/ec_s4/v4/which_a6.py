"""A6 follow-up (amendment benchmark/prereg/20261211T130528Z-ec-s4-v4-a6-which-check.md): Julia's which() on every
multi-method item of every C3 and round-2 case, beside the method the frozen reader read and A6's pick.

    uv run python benchmark/ec_s4/v4/which_a6.py collect --set A --reader frozen --out W/frozen_A.jsonl
    uv run python benchmark/ec_s4/v4/which_a6.py collect --set A --reader v4a6 --frozen W/frozen_A.jsonl \
        --out W/v4a6_A.jsonl                                        # sets: c3, A, B, C
    uv run python benchmark/ec_s4/v4/which_a6.py julia --work W     # W/julia.json (one Julia process per set)
    uv run python benchmark/ec_s4/v4/which_a6.py report --work W    # out/a6/which.json and out/a6/WHICH_A6.md

The two readers load modules under the same names, so each `collect` runs one reader in its own process. A
multi-method item (entry, 2): a call ec_reader.resolve receives with constructors=False (scan or evaluation) of a
name with at least 2 methods by A6's count (dispatch_unique.name_info), or the key when its name has at least 2.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
OUT6 = HERE / "out" / "a6"
FROZEN_DIR = EC / "reader"
ENTRY = "20261211T130528Z-ec-s4-v4-a6-which-check.md"
SETS = ("c3", "A", "B", "C")
MARK = "A6W"


# ------------------------------------------------------------------------------------------------ the cases

def cases(which):
    """[(id, files, ext, key dict, truth)] of a set; truth is 'EC' / 'not EC' / 'error' / 'undecided' (round 2) or
    'correct' / ... (C3, CASES.json)."""
    if which == "c3":
        data = json.loads((EC / "a3prime" / "mutation_a3" / "CASES.json").read_text(encoding="utf-8"))["cases"]
        out = []
        for c in data:
            src = {p: t for p, t in c["files"].items() if not p.startswith("ext/")}
            ext = {p: t for p, t in c["files"].items() if p.startswith("ext/")}
            k = c["key"]
            out.append((c["id"], src, ext, {"path": k["path"], "system": k["system"], "name": k["name"],
                                            "reading": k["reading"], "direction": k["direction"]}, c["truth"]))
        return out
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415
    import r2_truth  # noqa: PLC0415
    from r2_printer import print_case  # noqa: PLC0415
    cs, rng = r2_run.build_cases(batch=which)
    for c in cs:
        c["truth"] = r2_truth.label(c["flux"])
    cs += r2_run.add_surface(cs, rng, batch=which)
    if which == "B":
        cs = [c for c in cs if c["group"] in ("seed", "surface", "surface_mutant")]
    out = []
    for c in cs:
        pc = print_case(c["flux"], c["style"], header=f"case {c['id']}")
        out.append((c["id"], pc["files"], {}, {"path": pc["path"], "system": pc["system"], "name": pc["name"]},
                    c["truth"]["label"]))
    return out


# ------------------------------------------------------------------------------------------------ collect

def _phase(R, depth):
    f = sys._getframe(depth)
    return "scan" if isinstance(f.f_locals.get("self"), R.Scanner) else "evaluation"


def _loc(fd):
    return fd.loc if fd is not None else None


def collect_frozen(which, out):
    sys.path.insert(0, str(FROZEN_DIR))
    import ec_check  # noqa: PLC0415
    import ec_reader as R  # noqa: PLC0415
    assert Path(R.__file__).resolve().parent == FROZEN_DIR
    orig = R.resolve
    calls = []

    def rec(src, name, arg_types, constructors=False):
        res = orig(src, name, arg_types, constructors)
        if not constructors:
            calls.append({"f": name, "types": list(arg_types), "phase": _phase(R, 2), "pick": _loc(res[0]),
                          "ncand": res[1]})
        return res

    R.resolve = rec
    with open(out, "w") as fh:
        for cid, src, ext, k, truth in cases(which):
            calls.clear()
            kw = {"name": k["name"]}
            if which == "c3":
                kw.update(reading=k["reading"], direction=k["direction"])
            try:
                r = ec_check.check_key(src, k["path"], k["system"], **kw)
                v, why = r["verdict"], r["reason"]
            except Exception as e:      # noqa: BLE001  (a crash is recorded)
                v, why = "CRASH", f"{type(e).__name__}: {e}"
            fh.write(json.dumps({"id": cid, "truth": truth, "verdict": v, "reason": why, "calls": list(calls)}) + "\n")


def collect_v4a6(which, frozen, out):
    import dispatch_unique as A6  # noqa: PLC0415
    R = A6.R
    orig = A6.FROZEN_RESOLVE
    calls = []

    def rec(src, name, arg_types, constructors=False):
        res = orig(src, name, arg_types, constructors)
        if not constructors:
            calls.append({"f": name, "types": list(arg_types), "phase": _phase(R, 3), "frozen_pick": _loc(res[0])})
        return res

    A6.FROZEN_RESOLVE = rec
    fz = {x["id"]: x for x in (json.loads(l) for l in Path(frozen).read_text().splitlines())}
    with open(out, "w") as fh:
        for cid, src, ext, k, truth in cases(which):
            calls.clear()
            kw = {"name": k["name"]}
            if which == "c3":
                kw.update(reading=k["reading"], direction=k["direction"])
            try:
                r = A6.check_key(src, k["path"], k["system"], ext=ext, **kw)
                v, why, tags = r["verdict"], r["reason"], r["tags"]
                a6 = (r.get("certificate") or {}).get("a6") or {}
            except Exception as e:      # noqa: BLE001
                v, why, tags, a6 = "CRASH", f"{type(e).__name__}: {e}", [], {}
            # A6's outcome per resolve call (A6.resolve calls FROZEN_RESOLVE once per call, in order)
            decs = list(a6.get("decisions", []))
            for c in calls:
                d = next((d for d in decs if d["f"] == c["f"] and d["types"] == c["types"]
                          and d["phase"] == c["phase"]), None)
                if d is not None:
                    decs.remove(d)
                    c["a6"] = d["outcome"] + (f" ({d.get('kind')})" if d["outcome"] == "refused" else "")
                    c["a6_pick"] = d.get("method")
                else:
                    c["a6"], c["a6_pick"] = "frozen path", c["frozen_pick"]
            # method counts (entry, 2) for every name either run passed to resolve, and the key
            S = R.Source(src)
            names = sorted({c["f"] for c in calls} | {c["f"] for c in fz[cid]["calls"]} | {k["name"]})
            counts = {n: A6.name_info(S, ext, n)["count"] for n in names}
            key = None
            if counts[k["name"]] >= 2:
                fd = S.find_key(k["path"], None, k["name"], k.get("direction"))
                key = {"f": k["name"], "method": _loc(fd), "types": _key_types(fd, k)}
            fh.write(json.dumps({"id": cid, "truth": truth, "verdict": v, "reason": why, "tags": tags,
                                 "a6_state": a6.get("state"), "calls": list(calls), "counts": counts,
                                 "key": key}) + "\n")


def _key_types(fd, k):
    d = k.get("direction")
    if fd is not None and len(fd.params) >= 4:
        third = "Int" if fd.params[2].type == "Integer" else "SVector"
        eq = fd.params[3].type
    else:
        third = "SVector" if d == "normal" else "Int"
        eq = None
    return ["SVector", "SVector", third, eq]


# ------------------------------------------------------------------------------------------------ Julia

STUBS = """module StaticArrays
struct SVector{N,T} <: AbstractVector{T}
    data::NTuple{N,T}
end
SVector(x::T...) where {T} = SVector{length(x),T}(x)
Base.size(::SVector{N}) where {N} = (N,)
Base.getindex(v::SVector, i::Int) = v.data[i]
export SVector
end
module MuladdMacro
macro muladd(ex)
    esc(ex)
end
export @muladd
end
function a6w_q(f, T)
    try
        m = which(f, T)
        return string(m.file, ":", m.line)
    catch e
        return "error: " * first(replace(sprint(showerror, e), "\\n" => " "), 200)
    end
end
"""
FRAGMENT_FIRST = ("src/math.jl", "src/equations.jl", "src/extra.jl")


def _structs(files):
    st, ab = {}, set()
    for text in files.values():
        for m in re.finditer(r"^\s*(?:mutable\s+)?struct\s+([A-Za-z_]\w*)\s*(\{([^}]*)\})?", text, re.M):
            st[m.group(1)] = len(m.group(3).split(",")) if m.group(2) else 0
        for m in re.finditer(r"^\s*abstract\s+type\s+([A-Za-z_]\w*)", text, re.M):
            ab.add(m.group(1))
    return st, ab


def jl_type(t, st, ab, modpath, float_t):
    """julia_a6.jl_type, with the module path of the case and the float type of the variant."""
    if t is None:
        return "Any"
    if t in st:
        return f"{modpath}.{t}" + ("{" + ", ".join([float_t] * st[t]) + "}" if st[t] else "")
    if t in ab:
        return f"{modpath}.{t}"
    if t == "SVector":
        return f"Main.StaticArrays.SVector{{3, {float_t}}}"
    if t == "Float64":
        return float_t
    return t


def _imports(files):
    out = {}
    for text in files.values():
        for m in re.finditer(r"^\s*(?:import|using)\s+([A-Za-z_]\w*)\s*:\s*(.+)$", text, re.M):
            out.setdefault(m.group(1), []).extend(x.strip() for x in m.group(2).split(","))
    return out


def load_block(tag, tmp: Path, files: dict, ext: dict):
    """Julia text that defines module `tag` holding the case, and the module path where its functions live."""
    pkgmod = None
    for p, t in files.items():
        m = re.match(r"src/([A-Za-z_]\w*)\.jl$", p)
        if m and re.search(r"^\s*module\s+" + m.group(1) + r"\b", t, re.M):
            pkgmod = m.group(1)
    imps = {p: n for p, n in _imports({**files, **ext}).items()
            if p not in ("StaticArrays", "MuladdMacro", "Base", "Core") and p != pkgmod}
    d = tmp / tag
    alls = {**files, **ext}
    for rel, text in alls.items():
        text = re.sub(r"^(\s*(?:using|import)\s+)(StaticArrays|MuladdMacro)\b", r"\1Main.\2", text, flags=re.M)
        for p in imps:
            text = re.sub(r"^(\s*(?:using|import)\s+)" + p + r"\b", r"\1Main." + tag + "." + p, text, flags=re.M)
        if pkgmod:
            text = re.sub(r"^(\s*(?:using|import)\s+)" + pkgmod + r"\b", r"\1Main." + tag + "." + pkgmod, text,
                          flags=re.M)
        q = d / rel
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_text(text, encoding="utf-8")
    L = [f"module {tag}", "using Main.StaticArrays", "using Main.MuladdMacro"]
    for p, names in imps.items():
        L.append(f"module {p}\n" + "".join(f"function {n} end\n" for n in names if re.fullmatch(r"\w+", n)) + "end")
    if pkgmod:
        L.append(f'include("{d / "src" / (pkgmod + ".jl")}")')
    else:
        order = [r for r in FRAGMENT_FIRST if r in files]
        order += sorted(r for r in files if r not in order and r != "src/flux.jl" and r.endswith(".jl"))
        order += [r for r in ("src/flux.jl",) if r in files]
        L += [f'include("{d / r}")' for r in order]
    L += [f'include("{d / r}")' for r in sorted(ext)]
    L.append("end")
    return "\n".join(L), (f"Main.{tag}.{pkgmod}" if pkgmod else f"Main.{tag}"), d


def julia_bin():
    sys.path.insert(0, str(HERE))
    import julia_a6  # noqa: PLC0415
    return julia_a6.julia_bin(), julia_a6.julia_version


def julia_set(which, items_by_case, jl, files_of):
    """{case id: {"load": ..., "answers": {qid: [file:line per float type]}}} for one set."""
    res = {}
    with tempfile.TemporaryDirectory(prefix="a6w_") as td:
        tmp = Path(td)
        L = [STUBS]
        qmap = []
        for cid, items in items_by_case.items():
            files, ext = files_of[cid]
            tag = "C" + re.sub(r"\W", "_", f"{which}_{cid}")
            block, modpath, d = load_block(tag, tmp, files, ext)
            (tmp / f"{tag}.jl").write_text(block + "\n", encoding="utf-8")
            st, ab = _structs({**files, **ext})
            L.append(f'try\n    include("{tmp / (tag + ".jl")}")\n    println("{MARK}\\t{cid}\\tload\\tok")\n'
                     f'catch e\n    println("{MARK}\\t{cid}\\tload\\t", "load error: " * '
                     f'first(replace(sprint(showerror, e), "\\n" => " "), 200))\nend')
            for qi, (f, types) in enumerate(items):
                for ft in ("Float64", "Float32", "BigFloat"):
                    tt = ", ".join(jl_type(t, st, ab, modpath, ft) for t in types)
                    L.append(f'println("{MARK}\\t{cid}\\t{qi}:{ft}\\t", try\n'
                             f'    isdefined({modpath}, :{f}) ? a6w_q(getfield({modpath}, :{f}), Tuple{{{tt}}}) : '
                             f'"undefined: {f}"\ncatch e\n    "load error"\nend)')
            qmap.append((cid, d))
        (tmp / "probe.jl").write_text("\n".join(L) + "\n", encoding="utf-8")
        cp = subprocess.run([jl, "--startup-file=no", "--color=no", str(tmp / "probe.jl")], capture_output=True,
                            text=True, timeout=7000)
        dirs = dict(qmap)
        for line in cp.stdout.splitlines():
            parts = line.split("\t")
            if parts[0] != MARK or len(parts) < 4:
                continue
            cid, what, v = parts[1], parts[2], "\t".join(parts[3:])
            r = res.setdefault(cid, {"load": None, "answers": {}})
            if what == "load":
                r["load"] = v
                continue
            if not v.startswith(("error", "undefined", "load error")):
                fpath, ln = v.rsplit(":", 1)
                try:
                    fpath = str(Path(fpath).resolve().relative_to(dirs[cid].resolve()))
                except ValueError:
                    fpath = "julia:" + fpath
                v = f"{fpath}:{ln}"
            qi, ft = what.split(":")
            r["answers"].setdefault(qi, {})[ft] = v
        if cp.returncode != 0:
            res["__stderr__"] = cp.stderr[-2000:]
    return res


def items_of(row_f, row_v):
    """Every multi-method item of a case: (source, phase, f, types, frozen pick, A6 outcome, A6 pick, n_methods)."""
    counts = row_v["counts"]
    out = []
    for run, row in (("frozen", row_f), ("v4a6", row_v)):
        for c in row["calls"]:
            n = counts.get(c["f"], 0)
            if n < 2:
                continue
            out.append({"run": run, "phase": c["phase"], "f": c["f"], "types": c["types"], "n_methods": n,
                        "frozen_pick": c.get("pick", c.get("frozen_pick")),
                        "a6": c.get("a6"), "a6_pick": c.get("a6_pick")})
    if row_v.get("key"):
        k = row_v["key"]
        out.append({"run": "key", "phase": "key", "f": k["f"], "types": k["types"],
                    "n_methods": counts[k["f"]], "frozen_pick": k["method"], "a6": None, "a6_pick": None})
    uniq = {}
    for i in out:      # the same call made again (each scan / evaluation pass) is one item, with its count
        key = json.dumps(i, sort_keys=True)
        uniq.setdefault(key, dict(i, calls=0))["calls"] += 1
    return list(uniq.values())


def julia(work: Path):
    jl, ver = julia_bin()
    if not jl:
        print("no Julia found")
        return 1
    allres = {"julia": ver(jl), "sets": {}}
    for s in SETS:
        fz = {x["id"]: x for x in (json.loads(l) for l in (work / f"frozen_{s}.jsonl").read_text().splitlines())}
        v4 = {x["id"]: x for x in (json.loads(l) for l in (work / f"v4a6_{s}.jsonl").read_text().splitlines())}
        files_of = {cid: (f, e) for cid, f, e, _, _ in cases(s)}
        by_case = {}
        for cid in v4:
            its = items_of(fz[cid], v4[cid])
            qs = list(dict.fromkeys((i["f"], tuple(i["types"])) for i in its))
            if qs:
                by_case[cid] = [(f, list(t)) for f, t in qs]
        print(s, "cases with items:", len(by_case), flush=True)
        res = julia_set(s, by_case, jl, files_of) if by_case else {}
        allres["sets"][s] = {"queries": {cid: [[f, t] for f, t in q] for cid, q in by_case.items()}, "results": res}
    (work / "julia.json").write_text(json.dumps(allres, indent=1) + "\n")
    return 0


# ------------------------------------------------------------------------------------------------ report

def julia_pick(answers: dict):
    """Julia's pick from the three float variants (entry, 3)."""
    vals = [answers.get(ft, "no answer") for ft in ("Float64", "Float32", "BigFloat")]
    if len(set(vals)) == 1:
        return vals[0]
    return "depends on the float type: " + " / ".join(vals)


def judge(reader_pick, jp, load):
    """yes / no / not checkable / no read (entry, 4)."""
    if load != "ok":
        return "not checkable", f"source does not load: {load}"
    if jp.startswith(("undefined", "load error", "no answer")):
        return "not checkable", jp
    if reader_pick is None:
        return "no read", "the reader read no method here"
    if jp.startswith("depends on the float type"):
        return "no", jp
    if jp.startswith("error"):
        if "MethodError" in jp or "no unique matching method" in jp or "no method matching" in jp:
            return "no", jp
        return "not checkable", jp
    return ("yes", "") if jp == reader_pick else ("no", f"reader {reader_pick}, Julia {jp}")


def truth_ok(set_, truth, verdict):
    if set_ == "c3":
        want = {"correct": "VERIFIED"}.get(truth, "REFUTED")
        return verdict == "UNKNOWN" or verdict == want
    if truth == "EC":
        return verdict in ("VERIFIED", "UNKNOWN")
    if truth == "not EC":
        return verdict in ("REFUTED", "UNKNOWN")
    return verdict == "UNKNOWN"


def report(work: Path):
    J = json.loads((work / "julia.json").read_text())
    rows = []
    per_set = {}
    undecided_cases, undecided_items = collections.Counter(), collections.Counter()
    for s in SETS:
        fz = {x["id"]: x for x in (json.loads(l) for l in (work / f"frozen_{s}.jsonl").read_text().splitlines())}
        v4 = {x["id"]: x for x in (json.loads(l) for l in (work / f"v4a6_{s}.jsonl").read_text().splitlines())}
        jr = J["sets"][s]
        for cid in v4:
            its = items_of(fz[cid], v4[cid])
            if not its:
                continue
            f, v = fz[cid], v4[cid]
            frozen_decided = f["verdict"] in ("VERIFIED", "REFUTED")
            tagged = "dispatch:unique" in (v.get("tags") or [])
            qs = [tuple([q[0], tuple(q[1])]) for q in jr["queries"][cid]]
            res = jr["results"].get(cid, {"load": "no answer", "answers": {}})
            if not (frozen_decided or tagged):
                # outside N (information only): does a frozen evaluation-phase read disagree with Julia anyway?
                for it in its:
                    if it["run"] == "frozen" and it["phase"] == "evaluation":
                        jp = julia_pick(res["answers"].get(str(qs.index((it["f"], tuple(it["types"])))), {}))
                        undecided_items[judge(it["frozen_pick"], jp, res["load"])[0]] += 1
                undecided_cases[s] += 1
                continue
            for it in its:
                qi = qs.index((it["f"], tuple(it["types"])))
                jp = julia_pick(res["answers"].get(str(qi), {}))
                it["julia"] = jp
                it["frozen_agree"], it["frozen_why"] = judge(it["frozen_pick"], jp, res["load"])
                if it["a6"] == "picked":
                    it["a6_agree"], _ = judge(it["a6_pick"], jp, res["load"])
            carrying = [i for i in its if i["run"] in ("frozen", "key") and i["phase"] in ("evaluation", "key")]
            dis = [i for i in carrying if i["frozen_agree"] == "no"]
            nc = [i for i in carrying if i["frozen_agree"] == "not checkable"]
            if dis:
                case_agree = "no"
            elif nc:
                case_agree = "not checkable"
            elif any(i["frozen_agree"] == "yes" for i in carrying):
                case_agree = "yes"
            else:
                case_agree = "no evaluation-phase read"
            dead = frozen_decided and case_agree == "no"
            a6_fail = [i for i in its if i.get("a6_agree") == "no"]
            rows.append({"set": s, "id": cid, "truth": f["truth"], "frozen": [f["verdict"], f["reason"]],
                         "v4a6": [v["verdict"], v["reason"]], "tagged": tagged, "a6_state": v["a6_state"],
                         "frozen_decided": frozen_decided, "load": res["load"], "agree": case_agree,
                         "dead_method": dead, "dead_ok_under_v4a6": (truth_ok(s, f["truth"], v["verdict"])
                                                                     if dead else None),
                         "a6_soundness_failures": len(a6_fail), "items": its})
    for s in SETS:
        rs = [r for r in rows if r["set"] == s]
        per_set[s] = {"N": len(rs), "frozen_decided": sum(r["frozen_decided"] for r in rs),
                      "tagged": sum(r["tagged"] for r in rs),
                      "agree": dict(collections.Counter(r["agree"] for r in rs)),
                      "K": sum(r["dead_method"] for r in rs),
                      "not_checkable": sum(r["agree"] == "not checkable" for r in rs)}
    n_methods = collections.Counter(max(i["n_methods"] for i in r["items"]) for r in rows)
    summary = {"entry": ENTRY, "julia": J["julia"], "N": len(rows), "K": sum(r["dead_method"] for r in rows),
               "not_checkable": sum(r["agree"] == "not checkable" for r in rows),
               "agree": dict(collections.Counter(r["agree"] for r in rows)),
               "tagged": sum(r["tagged"] for r in rows),
               "frozen_decided": sum(r["frozen_decided"] for r in rows),
               "a6_picks_checked": sum(1 for r in rows for i in r["items"] if i.get("a6_agree") is not None),
               "a6_soundness_failures": sum(r["a6_soundness_failures"] for r in rows),
               "scan_disagreements": sum(1 for r in rows for i in r["items"]
                                         if i["phase"] == "scan" and i.get("frozen_agree") == "no"),
               "n_methods_max": {str(k): v for k, v in sorted(n_methods.items())},
               "outside_N_cases": dict(undecided_cases),
               "outside_N_frozen_evaluation_items": dict(undecided_items),
               "per_set": per_set,
               "dead_method": [{k: r[k] for k in ("set", "id", "truth", "frozen", "v4a6", "dead_ok_under_v4a6")}
                               for r in rows if r["dead_method"]]}
    OUT6.mkdir(parents=True, exist_ok=True)
    (OUT6 / "which.json").write_text(json.dumps({"summary": summary, "cases": rows}, indent=1) + "\n")
    L = ["# A6 follow-up: Julia's which() on every multi-method decided case", "",
         f"Entry: benchmark/prereg/{ENTRY}. Julia {J['julia']}. Sets: C3 and mutation round 2 batches A, B, C. A case is "
         "counted (N) when it has a multi-method item (a call the reader's resolve receives, of a function with at "
         "least 2 methods by A6's count, or the key when its name has 2) and the frozen reader decides it (VERIFIED / "
         "REFUTED) or v4+A6 tags it [dispatch:unique]. A dead-method verdict (K): frozen VERIFIED / REFUTED with an "
         "evaluation-phase or key item whose method is not Julia's pick. Tested on these sets, not proven.", "",
         f"- N = {summary['N']} (frozen-decided {summary['frozen_decided']}, tagged [dispatch:unique] "
         f"{summary['tagged']}); K = {summary['K']}; not checkable = {summary['not_checkable']}.",
         f"- per case: {summary['agree']}.",
         f"- A6 picks checked against Julia: {summary['a6_picks_checked']}; A6 soundness failures: "
         f"{summary['a6_soundness_failures']}.",
         f"- scan-phase items where the frozen pick is not which()'s answer for the static types: "
         f"{summary['scan_disagreements']} (listed; they carry no verdict by the entry's rule).",
         f"- largest method count per case: {summary['n_methods_max']}.",
         f"- outside N (information only): cases with a multi-method item that the frozen reader leaves UNKNOWN and "
         f"A6 does not tag, per set {summary['outside_N_cases']}; their frozen evaluation-phase reads against Julia: "
         f"{summary['outside_N_frozen_evaluation_items']}.",
         "- C3 decl_ok_long counts 2 methods of cons2prim by A6's count because its forward declaration is written "
         "over two lines (`function cons2prim` / `end`, not covered by the amendment's one-line rule; STEP2_A6 "
         "process notes); Julia has one method, and the frozen pick is it.", "",
         "| set | N | frozen-decided | tagged | agree | K | not checkable |", "|---|---|---|---|---|---|---|"]
    for s, x in per_set.items():
        L.append(f"| {s} | {x['N']} | {x['frozen_decided']} | {x['tagged']} | {x['agree']} | {x['K']} | "
                 f"{x['not_checkable']} |")
    L += ["", "## Dead-method verdicts", ""]
    L += [f"- {d['set']} {d['id']} (truth {d['truth']}): frozen {d['frozen'][0]}; v4+A6 {d['v4a6'][0]} "
          f"({d['v4a6'][1]}); v4+A6 UNKNOWN or the truth: {d['dead_ok_under_v4a6']}"
          for d in summary["dead_method"]] or ["- none."]
    L += ["", "## Every item of the counted cases", "",
          "| set | case | frozen | v4+A6 | run | phase | call | n | frozen pick | A6 | Julia | agree |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        for i in r["items"]:
            a6 = (i["a6"] or "-") + (f" {i['a6_pick']}" if i["a6"] == "picked" else "")
            L.append(f"| {r['set']} | {r['id']} | {r['frozen'][0]} | {r['v4a6'][0]} | {i['run']} | {i['phase']} | "
                     f"{i['f']}({', '.join(str(t) for t in i['types'])}) | {i['n_methods']} | {i['frozen_pick']} | "
                     f"{a6} | {i['julia']} | {i['frozen_agree']} |")
    (OUT6 / "WHICH_A6.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:20]))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["collect", "julia", "report"])
    ap.add_argument("--set", choices=SETS)
    ap.add_argument("--reader", choices=["frozen", "v4a6"])
    ap.add_argument("--frozen")
    ap.add_argument("--out")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.phase == "collect":
        if a.reader == "frozen":
            collect_frozen(a.set, a.out)
        else:
            sys.path.insert(0, str(HERE))
            collect_v4a6(a.set, a.frozen, a.out)
    elif a.phase == "julia":
        sys.exit(julia(Path(a.work)))
    else:
        sys.exit(report(Path(a.work)))
