"""Usage: python judge.py run INPUT.json --set A|B --out DIR --lean-packages=DIR
       python judge.py summary INPUT.json --set A|B --out DIR

INPUT is a list of {"name", "source", "author", "flux"}; generate.py adds "kind" and "size". For each string we run the
frozen command `python -m physverify SPEC.json --json` in its own process and then try to contradict its answer: three
readers must agree on values, exact Python must certify at the bound R and refute just above it, and an answer about
consistency must agree with F(u, u) at rational u. One contradiction makes the headline FAIL.

DIR/results has one file per string, written after each stage. A second `run` does only what is missing."""

import argparse
import collections
import concurrent.futures
import functools
import hashlib
import json
import os
import random
import re
import signal
import statistics
import subprocess
import sys
import time
from fractions import Fraction as Q
from pathlib import Path

import third_reader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools"), str(HERE.parent / "spec-to-bound")]

import parsers  # noqa: E402
import sharp_bound as tool  # noqa: E402
from physverify import expr  # noqa: E402
from physverify.schemes import checks  # noqa: E402

LIMIT = 300                                                         # seconds, for the command and for each Python question
WORKERS = 2                                                         # strings examined at the same time (after all Lean runs)
BATCH = 40                                                          # strings per Lean call that prints the trees
STEPS = (Q(101, 100), Q(11, 10))                                    # where exact Python must refute, as multiples of R
FIRST = Q(1, 100)                                                   # the same when R = 0
DIAGONAL = [Q(u) for u in ("1", "-1", "2", "-2", "1/2", "-1/3", "7/5", "-9/4", "0")]
MONOTONE = ("M", "S")                                               # kinds with R > 0 by construction


def states() -> list[tuple]:
    """Both axes, the diagonal, the other diagonal, every sign sector in both orders of |uL| and |uR|, and 24 random."""
    pairs = [(1, 0), (0, 1), (-1, 0), (0, -1), (0, 0), (1, -1), (-1, 1), (1, 2), (2, 1), (-1, -2), (-2, -1), (1, -2),
             (2, -1), (-1, 2), (-2, 1), (5, 1), (1, 5), (-5, -1), (-1, -5), (5, -1), (-5, 1), (1, -5), (-1, 5)]
    rng = random.Random("unseen-fluxes states")
    pairs += [(Q(rng.randint(-40, 40), rng.randint(1, 9)), Q(rng.randint(-40, 40), rng.randint(1, 9))) for _ in range(24)]
    return [(Q(a), Q(b)) for a, b in pairs] + [(u, u) for u in DIAGONAL if u]


STATES = states()


# ---------------------------------------------------------------- 1. the tool's answer

def run_tool(flux, pkgs: Path, work: Path, limit: int = LIMIT) -> dict:
    """The frozen command on a spec file with this flux. `peak_mb` is the largest process among the command and its
    children that ended; for a run we stopped, Lean may not be counted."""
    spec, out = work / "spec.json", work / "out.txt"
    spec.write_text(json.dumps({"name": "unseen flux", "pde": {"flux": "u^2/2"}, "scheme": {"numerical_flux": flux}}))
    start, stopped = time.monotonic(), False
    with out.open("w") as f:
        p = subprocess.Popen([sys.executable, "-m", "physverify", str(spec), "--json", f"--lean-packages={pkgs}"], cwd=ROOT,
                             stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        while not (done := os.wait4(p.pid, os.WNOHANG))[0]:
            if not stopped and time.monotonic() - start > limit:
                os.killpg(p.pid, signal.SIGKILL)
                stopped = True
            time.sleep(0.05)
    _, status, usage = done
    p.returncode = os.waitstatus_to_exitcode(status)
    (tool.OUT / f"Question{p.pid}.lean").unlink(missing_ok=True)
    cost = {"exit": p.returncode, "seconds": round(time.monotonic() - start, 1), "peak_mb": usage.ru_maxrss // 1024}
    if stopped:
        return {"outcome": "timeout", "reason": f"stopped after {limit} s"} | cost
    return classify(p.returncode, out.read_text(errors="replace")) | cost


def classify(code: int, output: str) -> dict:
    """The command's output as one outcome with a reason, and R if it is certified."""
    if code == 3 and re.match(r"(MALFORMED|NOT CHECKED): ", output):
        kind, _, reason = output.strip().split(": ", 2)
        return {"outcome": kind.lower(), "reason": reason[:300]}
    try:
        sharp = json.loads(output)["sharp_cfl_bound"]
    except (ValueError, KeyError):
        return {"outcome": "crash", "reason": output.strip()[-300:]}
    if "error" in sharp:
        return {"outcome": "disagreement", "reason": sharp["error"]}
    if "sharp_bound" in sharp:
        return {"outcome": "certified", "R": sharp["sharp_bound"], "reason": sharp["decided_by"]}
    why = sharp["lean"]
    for part, outcome in (("not consistent", "inconsistent"), ("does not support this form", "unsupported"),
                          ("outside what the Lean program handles", "refused"), ("could not read the file", "refused")):
        if part in why:
            return {"outcome": outcome, "reason": why}
    return {"outcome": "no usable answer", "reason": why[:300]}


def lean_trees(fluxes: list, pkgs: Path) -> list[str]:
    """Lean's reading of each string, "read TREE" or "refused REASON", by the parser the tool uses, in one Lean call."""
    texts = [f if isinstance(f, str) else "" for f in fluxes]
    source = parsers.question(texts)
    assert source.count('["x", "y"]') == 1
    run = tool.lean(pkgs, f"Trees{os.getpid()}", source.replace('["x", "y"]', '["uL", "uR"]'), limit=1200)
    (tool.OUT / f"Trees{os.getpid()}.lean").unlink()
    return parsers.answers(run["output"], len(texts))


# ---------------------------------------------------------------- 2. to 5. the attempt to contradict it

def python_decides(flux: str, c: Q) -> str:
    """Exact Python on "monotone at the CFL number c", in its own process: verified, refuted, undecided or timeout."""
    try:
        p = subprocess.run([sys.executable, __file__, "decide", str(c)], input=flux, capture_output=True, text=True,
                           timeout=LIMIT, cwd=ROOT)
    except subprocess.TimeoutExpired:
        return "timeout"
    return p.stdout.strip() if p.returncode == 0 else "undecided"


def decide(flux: str, c: str) -> str:
    spec = {"name": "unseen flux", "pde": {"flux": "u^2/2"}, "scheme": {"numerical_flux": flux}, "claims": {"monotone_cfl": c}}
    return {checks.VERIFIED: "verified", checks.REFUTED: "refuted"}.get(checks.monotonicity(spec)["status"], "undecided")


def or_none(evaluate, tree, state):
    try:
        return evaluate(tree, state)
    except ArithmeticError:
        return None


def third(flux) -> tuple[tuple | None, str | None]:
    try:
        return third_reader.read(flux), None
    except third_reader.Refused as ex:
        return None, str(ex)


def readings(flux: str, lean_answer: str) -> tuple[dict, list[str]]:
    """The values of the three readings at STATES. Where the third reader has no value the other two are still compared."""
    if not lean_answer.startswith("read "):
        return {"lean": lean_answer}, ["the tool read the flux, but its parser alone refuses it"]
    lean, bad = parsers.lean_tree(lean_answer.removeprefix("read ")), []
    ours = expr.substitute(expr.parse(flux), {"uL": expr.var("x"), "uR": expr.var("y")})
    other, refusal = third(flux)
    compared = 0
    for s in STATES:
        a, b = parsers.lean_value(lean, s), or_none(parsers.python_value, ours, s)
        c = or_none(third_reader.value, other, s) if other else None
        compared += c is not None
        if a != b or c is not None and a != c:
            bad.append(f"readings differ at (uL, uR) = ({s[0]}, {s[1]}): Lean {a}, physverify {b}, third reader {c}")
            break
    return {"third_reader": f"refuses: {refusal}" if refusal else f"compared at {compared} of {len(STATES)} states"}, bad


def examine(row: dict, answer: dict, lean_answer: str, python=python_decides) -> dict:
    """Everything the judge does with one answer of the tool. The plants change `answer` or `lean_answer` and nothing else."""
    flux, outcome, kind = row["flux"], answer["outcome"], row.get("kind")
    out, bad = {}, []
    if outcome == "disagreement":
        bad.append(answer["reason"])
    if outcome in ("certified", "inconsistent", "unsupported"):
        out["readings"], more = readings(flux, lean_answer)
        bad += more
    if outcome in ("certified", "inconsistent"):
        tree, _ = third(flux)
        pairs = [(u, or_none(third_reader.value, tree, (u, u))) for u in DIAGONAL] if tree else []
        pairs = [(u, v) for u, v in pairs if v is not None]
        fails = next((u for u, v in pairs if v != u * u / 2), None)
        out["consistency"] = "not tested" if not pairs else "holds at the tested u" if fails is None else f"fails at u = {fails}"
        if pairs and outcome == "inconsistent" and fails is None:
            bad.append("called inconsistent, but F(u, u) = u^2/2 at every tested u")
        if outcome == "certified" and fails is not None:
            bad.append(f"called consistent, but F(u, u) != u^2/2 at u = {fails}")
        if kind in MONOTONE and outcome == "inconsistent":
            bad.append("called inconsistent, but consistent by construction")
    if outcome == "certified":
        R = Q(answer["R"])
        if kind in MONOTONE and R == 0:
            bad.append("R = 0, but monotone by construction, so R > 0")
        if kind == "I":
            bad.append("a certified bound on a flux that is inconsistent by construction")
        out["python"], more = sharpness(flux, R, python)
        bad += more
    return out | {"contradictions": bad}


def decreasing_pair(tree: tuple, c: Q, n: int = 24) -> str | None:
    """Two states with |u| <= c, lam = 1, between which H(um1, u0, up1) = u0 - F(u0, up1) + F(um1, u0) decreases though
    one argument grows, with the third reader's exact values; or None. Such a pair refutes monotonicity at the CFL number
    c. Finding none proves nothing. The search: a grid of step c/n, then a finer one around the best place."""
    F = functools.cache(lambda a, b: or_none(third_reader.value, tree, (a, b)))
    h, best = c / 1000, None

    def change(new, old):
        return None if new is None or old is None else new - old

    def look(centre: Q, around_l: Q, around_r: Q, step: Q) -> str | None:
        nonlocal best
        near = lambda x: [y for k in range(-n, n + 1) if abs(y := x + k * step) <= c]           # noqa: E731
        for lo in [v for u in near(centre) for v in (u - h, u) if -c <= v and v + h <= c]:
            hi = lo + h
            left = [(d, a) for a in near(around_l) if (d := change(F(a, hi), F(a, lo))) is not None]
            right = [(-d, b) for b in near(around_r) if (d := change(F(hi, b), F(lo, b))) is not None]
            if not left or not right:
                continue
            for d, x in left:
                if d > 0:
                    return f"up1 from {lo} to {hi}, u0 = {x}: H changes by {-d}"
            for d, x in right:
                if d > 0:
                    return f"um1 from {lo} to {hi}, u0 = {x}: H changes by {-d}"
            (dl, a), (dr, b) = min(left), min(right)
            if best is None or h + dl + dr < best[0]:
                best = h + dl + dr, lo, a, b
            if h + dl + dr < 0:
                return f"u0 from {lo} to {hi}, um1 = {a}, up1 = {b}: H changes by {h + dl + dr}"
        return None

    return look(Q(0), Q(0), Q(0), c / n) or (best and look(*best[1:], c / n ** 2))


def sharpness(flux: str, R: Q, python) -> tuple[dict, list[str]]:
    """Exact Python at R and above it. "confirmed" needs a certificate at R (R > 0) and a decreasing pair above R. Where
    Python is undecided we search a pair ourselves. That is recorded apart and never turns into Python's agreement."""
    asked, pairs, bad, refuted = {}, {}, [], None
    tree, _ = third(flux)

    def ask(name: str, c: Q) -> str:
        asked[name] = python(flux, c)
        if asked[name] in ("undecided", "timeout") and tree:
            pairs[name] = decreasing_pair(tree, c)
        return asked[name]

    if R > 0:
        if ask("at R", R) == "refuted":
            bad.append(f"exact Python refutes the bound R = {R}")
        if pairs.get("at R"):
            bad.append(f"a decreasing pair at the bound R = {R}: {pairs['at R']}")
    for name, c in [(f"{k} R", k * R) for k in STEPS] if R > 0 else [(str(FIRST), FIRST)]:
        answer = ask(name, c)
        if answer == "verified":
            bad.append(f"exact Python certifies {c}, above the sharp bound R = {R}")
        if answer == "refuted":
            refuted = name
            break
    good = refuted and asked.get("at R", "verified") == "verified"
    own = next((k for k, v in pairs.items() if v and k != "at R"), None)
    return {"asked": asked, "own_pairs": pairs, "result": "contradiction" if bad else f"confirmed at {refuted}" if good else
            "not decided by Python, " + (f"our own pair at {own}" if own else "no pair of our own")}, bad


# ---------------------------------------------------------------- the runner

def identity() -> str:
    """What was judged: the tool, its Lean modules and physverify, as one hash. Results of two versions are not mixed."""
    files = [ROOT / "tools/sharp_bound.py", *sorted((ROOT / "physverify").rglob("*.py"))]
    return hashlib.sha256(b"".join(hashlib.sha256(f.read_bytes()).digest() for f in files)
                          + json.dumps(tool.stamps()).encode()).hexdigest()


def path_of(out: Path, i: int) -> Path:
    return out / "results" / f"{i:04}.json"


def save(path: Path, record: dict) -> None:
    part = path.with_suffix(".part")
    part.write_text(json.dumps(record, indent=1) + "\n")
    part.replace(path)


def recorded(out: Path, rows: list[dict]) -> list[dict | None]:
    found = [json.loads(p.read_text()) if (p := path_of(out, i)).exists() else None for i in range(len(rows))]
    for i, (r, row) in enumerate(zip(found, rows)):
        if r and r["row"] != row:
            sys.exit(f"{path_of(out, i)} is about another string than the input has at this place")
    return found


def run(rows: list[dict], out: Path, pkgs: Path) -> None:
    problem = tool.not_ready(pkgs)
    if problem:
        sys.exit(f"the Lean program cannot be asked: {problem}")
    (out / "results").mkdir(parents=True, exist_ok=True)
    records, now = recorded(out, rows), identity()
    if any(r and r["tool"] != now for r in records):
        sys.exit(f"{out} has results of another version of the tool")
    for i, row in enumerate(rows):
        if records[i] is None:
            records[i] = {"row": row, "tool": now, "answer": run_tool(row["flux"], pkgs, out)}
            save(path_of(out, i), records[i])
            print(i + 1, "of", len(rows), row["name"], json.dumps(records[i]["answer"]), flush=True)
    (out / "spec.json").unlink(missing_ok=True)
    (out / "out.txt").unlink(missing_ok=True)
    todo = [i for i, r in enumerate(records) if "lean_tree" not in r]
    for k in range(0, len(todo), BATCH):
        part = todo[k:k + BATCH]
        for i, tree in zip(part, lean_trees([rows[i]["flux"] for i in part], pkgs)):
            records[i]["lean_tree"] = tree
            save(path_of(out, i), records[i])
    def judge(i: int) -> None:
        start, r = time.monotonic(), records[i]
        judged = examine(r["row"], r["answer"], r["lean_tree"])
        r["judged"] = judged | {"seconds": round(time.monotonic() - start, 1)}
        save(path_of(out, i), r)
        print("judged", i + 1, r["row"]["name"], json.dumps(r["judged"]), flush=True)

    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(judge, [i for i, r in enumerate(records) if "judged" not in r]))


# ---------------------------------------------------------------- the summary

def names_in(flux) -> set[str]:
    """The names in a string that are not followed by a bracket."""
    return set(re.findall(r"[A-Za-z_]\w*\b(?!\s*\()", flux)) if isinstance(flux, str) else {"not a string"}


@functools.cache
def function(flux) -> tuple | None:
    """The values at STATES by the third reader. Two strings with the same ones are "tested equal"."""
    tree, _ = third(flux)
    return tuple(or_none(third_reader.value, tree, s) for s in STATES) if tree else None


def spread(values: list) -> str:
    return f"median {statistics.median(values)}, largest {max(values)}" if values else "none"


def size_of(row: dict) -> str:
    if row.get("size"):
        return f"size {row['size']:2}"
    if "size" in row:
        return "set I"
    n = len(str(row["flux"]))
    return next((f"up to {k:3} characters" for k in (50, 100, 200, 400) if n <= k), "over 400 characters")


def summary(rows: list[dict], records: list[dict | None], which: str) -> str:
    done = [r for r in records if r and "judged" in r]
    missing = [row["name"] for row, r in zip(rows, records) if not (r and "judged" in r)]
    bad = [(r["row"], c) for r in done for c in r["judged"]["contradictions"]]
    lines = [f"FAIL: {len(bad)} contradictions" if bad else "NOT FINISHED" if missing else "NO CONTRADICTION FOUND"]
    say = lines.append
    for row, c in bad:
        say(f"  {row['name']}: {c}\n    {row['flux']}")
    say(f"{len(done)} of {len(rows)} strings judged" + (f"; missing: {', '.join(missing)}" if missing else ""))
    if not done:
        return "\n".join(lines) + "\n"

    def table(title: str, values) -> None:
        say(f"{title}:")
        for k, n in sorted(collections.Counter(values).items(), key=lambda kn: (-kn[1], str(kn[0]))):
            say(f"  {n:4}  {k}")

    def share(some: list) -> str:
        answered = sum(r["answer"]["outcome"] in ("certified", "inconsistent") for r in some)
        return f"{answered} of {len(some)}"

    certified = [r for r in done if r["answer"]["outcome"] == "certified"]
    table("outcomes", ["certified, R " + ("= 0" if r["answer"]["R"] == "0" else "> 0") if r in certified
                       else r["answer"]["outcome"] for r in done])
    table("reasons where there is no answer",
          [r["answer"]["reason"] for r in done if r["answer"]["outcome"] not in ("certified", "inconsistent")])
    if any("kind" in r["row"] for r in done):
        table("by kind", [f"{r['row'].get('kind')}: {r['answer']['outcome']}"
                          + (", R = 0" if r["answer"].get("R") == "0" else "") for r in done])
    say("distribution of R:")
    for R, n in sorted(collections.Counter(Q(r["answer"]["R"]) for r in certified).items()):
        say(f"  {n:4}  {R}")
    table("exact Python on the certified bounds", [r["judged"]["python"]["result"] for r in certified])
    unsure = [r for r in certified if r["judged"]["python"]["result"].startswith("not decided")]
    if unsure:
        table("not decided by Python, by kind and size", [f"kind {r['row'].get('kind', '-')}, {size_of(r['row'])}: "
                                                         f"{r['judged']['python']['asked']}" for r in unsure])
    table("third reader, where the tool's reading was compared", [
        r["judged"]["readings"].get("third_reader", "Lean's parser alone refuses") for r in done if "readings" in r["judged"]])
    say("time and memory of the command, by size:")
    for size in sorted({size_of(r["row"]) for r in done}):
        some = [r for r in done if size_of(r["row"]) == size]
        say(f"  {size}: {len(some)} strings; seconds {spread([r['answer']['seconds'] for r in some])}; MB "
            f"{spread([r['answer']['peak_mb'] for r in some])}; judge's seconds {spread([r['judged']['seconds'] for r in some])}")
    fluxes = [r["row"]["flux"] for r in done if isinstance(r["row"]["flux"], str)]
    functions = [f for f in map(function, fluxes) if f]
    say(f"distinct strings: {len(set(fluxes))}; distinct functions (tested equal at {len(STATES)} states): "
        f"{len(set(functions))} among the {len(functions)} strings the third reader takes")
    ours = [s["numerical_flux"] for s in json.loads((HERE.parent / "spec-to-bound/runs.json").read_text())["coverage"]["strings"]]
    known = {function(f) for f in ours} - {None}
    say(f"repeats of the {len(ours)} development strings: {sum(f in ours for f in fluxes)} as strings, "
        f"{sum(f in known for f in functions)} as functions (tested equal)")
    if which == "A":
        alone = [r for r in done if names_in(r["row"]["flux"]) <= {"uL", "uR"}]
        say(f"coverage (certified or inconsistent; a timeout counts as no answer): {share(done)} strings; "
            f"{share(alone)} of those in uL and uR alone")
        for author in sorted({str(r["row"].get("author")) for r in done}):
            say(f"  {author}: {share([r for r in done if str(r['row'].get('author')) == author])}; in uL and uR alone "
                f"{share([r for r in alone if str(r['row'].get('author')) == author])}")
    else:
        say(f"answer rate: {share(done)}. This is no evidence of coverage: we wrote the generator.")
    return "\n".join(lines) + "\n"


def main() -> None:
    if sys.argv[1:2] == ["decide"]:
        print(decide(sys.stdin.read(), sys.argv[2]))
        return
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("command", choices=["run", "summary"])
    p.add_argument("input", type=Path)
    p.add_argument("--set", required=True, choices=["A", "B"], dest="which")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--lean-packages", default=None)
    a = p.parse_args()
    rows, out = json.loads(a.input.read_text()), a.out.resolve()
    if a.command == "run":
        run(rows, out, tool.packages([f"--lean-packages={a.lean_packages}"] if a.lean_packages else []))
    text = summary(rows, recorded(out, rows), a.which)
    (out / "summary.txt").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
