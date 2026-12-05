"""s13.5 (iii) Julia mutant generator: token edits on a COPY of real Julia step code, keys computed statically
(keys_jl.py), never by running a mutant. Usage: uv run python mutate_jl.py CTS_SRC OUTDIR
(CTS_SRC = the route (b) archive of ClimaTimeSteppers.jl at 70702b21; writes OUTDIR/<id>.jl, not committed:
third-party code) and mutants_jl.json next to this file (committed: every mutant, its edit, maps, sha256, whether
Meta.parse accepts it, and its keys).

BASE COPY (the smallest real Julia step in the population sources that takes our f: ClimaTimeSteppers' 2N
low-storage step). Lines copied VERBATIM, in this order:
* src/ClimaTimeSteppers.jl:70 `abstract type TimeSteppingAlgorithm end` and :197 the NTuple `n_stages_ntuple` method;
* src/solvers/lsrk.jl:15 (abstract type LowStorageRungeKutta2N), 28-33 (the tableau struct and its n_stages), 44-47
  (the cache struct), 54 (n_stages of the cache), 56-67 (step_u!: the destructuring, the stage loop with its
  comment, `stage_time = t + C[stage] * dt`, `int.sol.prob.f(du, u, p, stage_time, 1, A[stage])`,
  `u .+= (dt * B[stage]) .* du`), 115-143 (LSRK54CarpenterKennedy and its tableau) and 216-217 (LSRKEulerMethod and
  its tableau).
Stubbed, not copied (julia/run_mutants.jl): the integrator `int` (a NamedTuple with u, p, t, dt and sol.prob.f) and the
cache constructor (the cache struct is called with tableau(alg, Float64) and zero(u), what init_cache does for a
Float64 problem); `int.sol.prob.f` is the repository's incrementing call f(du, u, p, t, alpha, beta) =
(du .= alpha .* f(t, u) .+ beta .* du), with the probe's f.
Maps: step_u! with LSRK54CarpenterKennedy (5 stages) and with LSRKEulerMethod (1 stage). The 14-stage
LSRK144NiegemannDiehlBusch tableau is not copied (size).

Operators (every site enumerated, no sampling):
* M1 coefficient: (a) every numeric literal v of a mapped tableau entry and of the stage loop's statements becomes
  `(v + 1 // 7)` (exact in Julia's Rational{Int64}, so the edit is the brief's +1/7); (b) every quotient p // q of a
  mapped tableau entry becomes p // (q - 1).
* M2 time argument: `t + C[stage] * dt` -> `t` (one code edit, both maps).
* M3 swap two consecutive statements of the stage loop (two swaps, both maps). A swap whose key reader meets a name
  used before its definition (stage_time) is INVALID.
* M4 delete one additive term: in `u .+= (dt * B[stage]) .* du` the u term (-> `u .= (dt * B[stage]) .* du`) or the
  increment (-> `u .= u`); in the incrementing call, the beta term `A[stage] .* du` of the du recurrence (A[stage] ->
  0) (each a code edit, both maps).
The list is shuffled with random.Random('20261205:mut3jl') and numbered J001...; every mutant is run."""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import keys as K  # noqa: E402
import keys_jl as KJ  # noqa: E402

SEED = "20261205:mut3jl"
CTS_COMMIT = "70702b2133e965d9c78f4d082e8b16a039b4efe1"
FILES = {"src/ClimaTimeSteppers.jl": "739e97a4d38c2f192bb1cbc1be3b7e77d372ad768443091a42a14ea8a1e52f24",
         "src/solvers/lsrk.jl": "00c9b120756bd5afcc1809343968d20a7951f4e0e752161bb7a410e673c24aff"}
SEGMENTS = (("src/ClimaTimeSteppers.jl", 70, 70), ("src/ClimaTimeSteppers.jl", 197, 197),
            ("src/solvers/lsrk.jl", 15, 15), ("src/solvers/lsrk.jl", 28, 33), ("src/solvers/lsrk.jl", 44, 47),
            ("src/solvers/lsrk.jl", 54, 54), ("src/solvers/lsrk.jl", 56, 67), ("src/solvers/lsrk.jl", 115, 143),
            ("src/solvers/lsrk.jl", 216, 217))
MAPS = ("LSRK54CarpenterKennedy", "LSRKEulerMethod")
JULIA = "/tmp/w0708/julia/bin/julia"


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def base_copy(src_root) -> str:
    raw = {}
    for f, sha in FILES.items():
        b = open(os.path.join(src_root, f), "rb").read()
        assert _sha(b) == sha, f"{f} is not the pinned file"
        raw[f] = b.decode().splitlines()
    out = ["# Base copy for the round-3 Julia mutants (benchmark/stepmap/mutants/mutate_jl.py): lines copied verbatim",
           f"# from ClimaTimeSteppers.jl at {CTS_COMMIT}; not committed (third-party code)."]
    for f, a, b in SEGMENTS:
        out.append(f"# {f}:{a}-{b}")
        out.extend(raw[f][a - 1:b])
    return "\n".join(out) + "\n"


def _line_of(src, pattern):
    lines = [i for i, ln in enumerate(src.splitlines()) if pattern in ln]
    assert len(lines) == 1, (pattern, lines)
    return lines[0]


def _edit_line(src, idx, old, new):
    lines = src.splitlines()
    assert lines[idx].count(old) >= 1, (lines[idx], old)
    lines[idx] = lines[idx].replace(old, new, 1)
    return "\n".join(lines) + "\n"


def _entry_lines(src, alg):
    """Indices of the lines holding the RT(...) entries of alg's tableau."""
    lines = src.splitlines()
    if alg == "LSRKEulerMethod":
        return [_line_of(src, "tableau(::LSRKEulerMethod, RT) =")]
    start = _line_of(src, f"function tableau(::{alg}, RT)")
    out = []
    for i in range(start + 1, len(lines)):
        if lines[i] == "end":
            break
        if lines[i].strip().startswith("RT("):
            out.append(i)
    return out


_NUM = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])")


def _literal_edits(src, idx, region=None):
    """M1(a) on every numeric literal of line idx (inside `region` of that line if given): (span, edited line)."""
    line = src.splitlines()[idx]
    lo, hi = region or (0, len(line))
    out = []
    for m in _NUM.finditer(line):
        if m.start() < lo or m.end() > hi:
            continue
        new = line[:m.start()] + f"({m.group(1)} + 1 // 7)" + line[m.end():]
        out.append((m.group(1), m.start(), new))
    return out


def _replace_line(src, idx, new_line):
    lines = src.splitlines()
    lines[idx] = new_line
    return "\n".join(lines) + "\n"


def mutants(base: str) -> list[dict]:
    out = []
    # M1 on tableau entries
    for alg in MAPS:
        for idx in _entry_lines(base, alg):
            line = base.splitlines()[idx]
            for m in re.finditer(r"RT\(([^()]*)\)", line):
                lo, hi = m.start(1), m.end(1)
                for lit, pos, new in _literal_edits(base, idx, (lo, hi)):
                    out.append(("M1", [alg], idx, f"{alg} entry RT({m.group(1)}): literal {lit} -> ({lit} + 1 // 7)",
                                _replace_line(base, idx, new)))
                q = re.fullmatch(r"(-?\d+) // (\d+)", m.group(1))
                if q and int(q.group(2)) - 1 != 0:
                    new = line[:lo] + f"{q.group(1)} // {int(q.group(2)) - 1}" + line[hi:]
                    out.append(("M1", [alg], idx, f"{alg} entry {m.group(1)} -> {q.group(1)} // {int(q.group(2)) - 1}",
                                _replace_line(base, idx, new)))
    # M1 on literals of the stage loop's statements
    for pat in ("stage_time = t + C[stage] * dt", "int.sol.prob.f(du, u, p, stage_time, 1, A[stage])",
                "u .+= (dt * B[stage]) .* du"):
        idx = _line_of(base, pat)
        line = base.splitlines()[idx]
        lo = line.index(pat)
        for lit, pos, new in _literal_edits(base, idx, (lo, lo + len(pat))):
            out.append(("M1", list(MAPS), idx, f"stage loop literal {lit} -> ({lit} + 1 // 7) in `{pat}`",
                        _replace_line(base, idx, new)))
    # M2
    idx = _line_of(base, "stage_time = t + C[stage] * dt")
    out.append(("M2", list(MAPS), idx, "t + C[stage] * dt -> t", _edit_line(base, idx, "t + C[stage] * dt", "t")))
    # M3: swap consecutive statements of the stage loop (the comment line stays in place)
    stmts = [_line_of(base, p) for p in ("stage_time = t + C[stage] * dt",
                                         "int.sol.prob.f(du, u, p, stage_time, 1, A[stage])",
                                         "u .+= (dt * B[stage]) .* du")]
    for a, b in zip(stmts, stmts[1:]):
        lines = base.splitlines()
        lines[a], lines[b] = lines[b], lines[a]
        out.append(("M3", list(MAPS), a, f"swap the stage-loop statements at base-copy lines {a + 1} and {b + 1}",
                    "\n".join(lines) + "\n"))
    # M4
    idx = _line_of(base, "u .+= (dt * B[stage]) .* du")
    out.append(("M4", list(MAPS), idx, "delete the u term: u .+= X -> u .= X",
                _edit_line(base, idx, "u .+= (dt * B[stage]) .* du", "u .= (dt * B[stage]) .* du")))
    out.append(("M4", list(MAPS), idx, "delete the increment: u .+= X -> u .= u",
                _edit_line(base, idx, "u .+= (dt * B[stage]) .* du", "u .= u")))
    idx = _line_of(base, "int.sol.prob.f(du, u, p, stage_time, 1, A[stage])")
    out.append(("M4", list(MAPS), idx, "delete the beta term A[stage] .* du of the du recurrence: A[stage] -> 0",
                _edit_line(base, idx, "stage_time, 1, A[stage])", "stage_time, 1, 0)")))
    return [{"base": "ClimaTimeSteppers", "operator": op, "maps": m, "line_in_base_copy": ln + 1, "edit": e,
             "src": s} for op, m, ln, e, s in out]


def key_for(src, alg):
    try:
        return KJ.key_lsrk(src, alg)
    except K.Invalid as e:
        return {"verdict": "INVALID", "reason": str(e)}
    except K.HDependent as e:
        return {"verdict": "REJECTED", "class": "h-dependent coefficients", "reason": str(e)}
    except K.NoKey as e:
        return {"verdict": "NO KEY", "reason": str(e)}


def parse_check(paths) -> dict:
    """{path: True/False}: Meta.parseall accepts the file (a static parse; nothing is run)."""
    script = ("for p in ARGS\n  ok = try\n    ex = Meta.parseall(read(p, String))\n"
              "    !Meta.isexpr(ex, :error) && !any(a -> Meta.isexpr(a, (:error, :incomplete)), ex.args)\n"
              "  catch\n    false\n  end\n  println(ok ? \"OK \" : \"BAD \", p)\nend\n")
    r = subprocess.run([JULIA, "--startup-file=no", "-e", script, *paths], capture_output=True, text=True,
                       check=True, timeout=600)
    res = {}
    for line in r.stdout.splitlines():
        tag, p = line.split(" ", 1)
        res[p] = tag == "OK"
    return res


def generate(cts_src, outdir, json_path=os.path.join(HERE, "mutants_jl.json"), check_parse=True):
    os.makedirs(outdir, exist_ok=True)
    base = base_copy(cts_src)
    muts = mutants(base)
    muts.sort(key=lambda m: (m["operator"], m["maps"], m["line_in_base_copy"], m["edit"]))
    random.Random(SEED).shuffle(muts)
    rows = [{"id": "BASE_CTS", "base": "ClimaTimeSteppers", "operator": "none", "maps": list(MAPS),
             "edit": "unmutated copy", "src": base}]
    for i, m in enumerate(muts, 1):
        rows.append({"id": f"J{i:03d}", **m})
    for r in rows:
        open(os.path.join(outdir, f"{r['id']}.jl"), "w").write(r["src"])
    parses = parse_check([os.path.join(outdir, f"{r['id']}.jl") for r in rows]) if check_parse else {}
    out = []
    for r in rows:
        p = os.path.join(outdir, f"{r['id']}.jl")
        ok = parses.get(p, True)
        keys = {mp: (key_for(r["src"], mp) if ok else {"verdict": "INVALID", "reason": "Meta.parse rejects it"})
                for mp in r["maps"]}
        row = {k: v for k, v in r.items() if k != "src"}
        row.update(sha256=_sha(r["src"].encode()), parses=ok, keys=keys)
        out.append(row)
    doc = {"seed": SEED, "source": {"repo": "CliMA/ClimaTimeSteppers.jl", "commit": CTS_COMMIT, "files": FILES,
                                    "segments": [list(s) for s in SEGMENTS]},
           "generator": "benchmark/stepmap/mutants/mutate_jl.py", "key_reader": "benchmark/stepmap/mutants/keys_jl.py",
           "mutants": out}
    with open(json_path, "w") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    return doc


if __name__ == "__main__":
    generate(*sys.argv[1:4])        # CTS_SRC OUTDIR [JSON_PATH]
