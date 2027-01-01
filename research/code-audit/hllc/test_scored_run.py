"""The runner of a scored run (scored_run.py) with a small stand-in for the judge. The kernel log is a file that the stand-in writes.

    uv run --python 3.12 --with pycparser --with sympy==1.13.3 pytest -v research/code-audit/hllc/test_scored_run.py
"""
import json
import os
import signal
import subprocess
import sys
import time

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE]
import clock  # noqa: E402
import scored_run as s  # noqa: E402
sys.path[:] = before

# What the stand-in does is in its mapping: one entry for each attempt, the last one for all later ones.
JUDGE = r'''
import json, os, signal, sys, time
where, out = os.path.dirname(os.path.abspath(sys.argv[1])), sys.argv[2]
with open(sys.argv[1]) as f:
    steps = json.load(f)["steps"]
n = int(out.split(".")[-2])
do = steps[min(n, len(steps)) - 1]
def write(record):
    with open(out, "w") as f:
        json.dump(record, f)
def kernel(text):
    with open(os.path.join(where, "..", "kernel.log"), "a") as f:
        f.write("2026-01-01T00:00:00+0000 host kernel: " + text + "\n")
with open(os.path.join(where, "..", "times"), "a") as f:
    print(os.path.basename(where), n, "begin", os.environ["JUDGE_JOBS"], os.getpid(), time.time(), file=f)
write({"complete": False, "open": ["H1"], **do.get("partial", {})})
print("a line of the judge", flush=True)
if do["do"] == "wait":
    time.sleep(600)
if do["do"] == "exit":
    print("the mapping is wrong: no such field")
    sys.exit(1)
if do["do"] == "die":
    if "kb" in do:
        other = "Out of memory: Killed process 1 (python) total-vm:1kB, anon-rss:1kB, file-rss:0kB, shmem-rss:0kB, UID:1000"
        sizes = ", anon-rss:%dkB, file-rss:1000kB, shmem-rss:24kB" % (do["kb"] - 1024) if do["kb"] else ""
        kernel(other)
        kernel("Out of memory: Killed process %d (python) total-vm:9000000kB%s, UID:1000 pgtables:1kB oom_score_adj:0" % (os.getpid(), sizes))
    os.kill(os.getpid(), signal.SIGKILL)
time.sleep(do.get("seconds", 0.05))
if do["do"] == "half":
    sys.exit(0)
write({"complete": True, "directions": do.get("directions", []), "attempt": n})
with open(os.path.join(where, "..", "times"), "a") as f:
    print(os.path.basename(where), n, "end", os.environ["JUDGE_JOBS"], os.getpid(), time.time(), file=f)
'''
OK = {"do": "end"}


class Place:
    """A checkout with the stand-in, jobs and a kernel log in a temporary directory."""

    def __init__(self, tmp, **jobs):
        self.tmp, self.run = tmp, tmp / "run"
        self.judge = tmp / "repo" / "code-audit"
        (self.judge / "hllc").mkdir(parents=True)
        (self.judge / "hllc" / "judge.py").write_text(JUDGE)
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "--no-verify", "-m", "stand-in")
        self.tree = self.git("rev-parse", "HEAD^{tree}")
        self.log = tmp / "kernel.log"
        self.log.write_text("2026-01-01T00:00:00+0000 host kernel: started\n")
        self.jobs = []
        for name, steps in jobs.items():
            (tmp / name).mkdir()
            (tmp / name / "x.c").write_text("int x;\n")
            (tmp / name / "map.json").write_text(json.dumps({"file": "x.c", "steps": steps if isinstance(steps, list) else [steps]}))
            self.jobs.append({"name": name, "map": str(tmp / name / "map.json")})

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.judge, check=True, capture_output=True, text=True).stdout.strip()

    def runner(self, **more):
        given = {"tree": self.tree, "kernel": lambda since: self.log.read_text(), "swaps": list, "lock": str(self.tmp / "lock"), "patience": 0,
                 "retry": 0.2} | more
        return s.Run(str(self.run), self.jobs, str(self.judge), **given)

    def go(self, **more):
        r = self.runner(**more)
        try:
            return r.go()
        finally:
            if hasattr(r, "handle"):
                r.handle.close()

    def entry(self, name, n=1):
        return json.loads((self.run / "attempts" / f"{name}.{n}.run.json").read_text())

    def record(self, name, n=1):
        return json.loads((self.run / "attempts" / f"{name}.{n}.json").read_text())

    def files(self):
        return json.loads((self.run / "summary.json").read_text())["files"]

    def times(self):
        """[(file, attempt, "begin" or "end", JUDGE_JOBS, pid, time)]"""
        rows = [x.split() for x in (self.tmp / "times").read_text().splitlines()]
        return [(a, int(n), what, jobs, int(pid), float(t)) for a, n, what, jobs, pid, t in rows]

    def attempts(self, name):
        return sorted(p.name for p in (self.run / "attempts").glob(f"{name}.*.run.json"))


def test_the_size_is_the_judges_own_limit():
    assert s.SMALL * 1024 == clock.HARD * clock.GB


def test_a_normal_end(tmp_path):
    p = Place(tmp_path, a01=OK, a02=OK)
    assert p.go() == 0
    a = p.entry("a01")
    assert (a["state"], a["exit code"], a["signal"], a["reason"]) == ("finished", 0, None, None)
    assert a["judge tree"] == p.tree and a["judge commit"] == p.git("rev-parse", "HEAD") and set(a["sha256"]) == {"map.json", "x.c"}
    assert a["peak_resident_kb"] > 1000 and a["begin"] <= a["end"] and len(a["load at begin"]) == len(a["load at end"]) == 3
    assert all(a[k] for k in ("machine", "system", "python", "compiler", "sympy", "pycparser")) and a["swap"] == []
    assert {x[3] for x in p.times()} == {"4"}                   # the record will say how many ran side by side
    assert p.files()["a01"] == {"state": "finished", "attempts": ["1: finished"], "record": "attempts/a01.1.json", s.BLOCKED: {},
                                s.NO_MEMORY: [], s.SAFETY: []}
    assert (p.run / "attempts" / "a01.1.log").read_text() == "a line of the judge\n"
    assert "started" in next((p.run / "kernel").glob("*.log")).read_text()


def test_a_second_start_begins_nothing_that_has_ended(tmp_path):
    p = Place(tmp_path, a01=OK, a02={"do": "exit"}, a03={"do": "die"})
    assert p.go() == 0
    old = {f: f.read_bytes() for f in (p.run / "attempts").iterdir()}
    assert p.go() == 0
    assert {f: f.read_bytes() for f in (p.run / "attempts").iterdir()} == old and len(old) == 9


def test_an_exit_with_1_gives_no_complete_record_and_is_not_run_again(tmp_path):
    p = Place(tmp_path, a01={"do": "exit"}, a02={"do": "half"})
    assert p.go() == 0
    x = p.files()["a01"]
    assert x["state"] == "no complete record" and "exit code 1" in x["why"] and "the mapping is wrong: no such field" in x["why"]
    x = p.files()["a02"]                                        # exit code 0, but the record says that it is not complete
    assert x["state"] == "no complete record" and "exit code 0 and no complete record" in x["why"]
    assert p.attempts("a01") == ["a01.1.run.json"] and p.attempts("a02") == ["a02.1.run.json"]


@pytest.mark.parametrize("kb, why", [(s.SMALL, "not below"), (s.SMALL + 5000, "not below"), (0, "no resident size"), (None, "no out-of-memory kill")])
def test_a_kill_without_a_rerun(tmp_path, kb, why):
    """At or above 6 GB, no size in the kernel's line, no line at all."""
    p = Place(tmp_path, a01=[{"do": "die"} | ({} if kb is None else {"kb": kb}), OK])
    assert p.go() == 0
    x = p.files()["a01"]
    assert x["state"] == "no complete record" and why in x["why"] and p.attempts("a01") == ["a01.1.run.json"]
    assert p.entry("a01")["signal"] == "SIGKILL" and p.record("a01")["complete"] is False
    assert (p.entry("a01")["kernel"] is None) == (kb is None)


def test_a_kill_below_6_gb_has_one_rerun_alone(tmp_path):
    slow = {"do": "end", "seconds": 0.6}
    p = Place(tmp_path, a01=[{"do": "die", "kb": s.SMALL - 1}, OK], a02=[{"do": "die", "kb": 2000}, slow], a03=slow, a04=slow, a05=slow)
    assert p.go() == 0
    for name in ("a01", "a02"):
        assert p.entry(name)["state"] == "killed" and p.record(name)["complete"] is False       # both are kept
        assert p.entry(name, 2)[s.ALONE] and p.record(name, 2)["attempt"] == 2
        x = p.files()[name]
        assert x["state"] == "finished" and x["record"] == f"attempts/{name}.2.json" and "below the" in x["rerun alone"]
    assert p.entry("a01")["kernel"]["resident_kb"] == s.SMALL - 1
    rows = p.times()
    second = [x for x in rows if x[1] == 2]
    assert [x[2] for x in second] == ["begin", "end"] * 2 and {x[3] for x in second} == {"1"}   # one after the other
    assert max(x[5] for x in rows if x[1] == 1) < min(x[5] for x in second)                     # and after all others


def test_the_rerun_stands_also_if_it_is_killed(tmp_path):
    p = Place(tmp_path, a01={"do": "die", "kb": 2000})
    assert p.go() == 0 and p.go() == 0
    assert p.attempts("a01") == ["a01.1.run.json", "a01.2.run.json"]
    assert p.files()["a01"]["state"] == "no complete record" and "rerun alone" in p.files()["a01"]


def test_never_more_than_four(tmp_path):
    p = Place(tmp_path, **{f"a{k:02d}": {"do": "end", "seconds": 0.3} for k in range(9)})
    assert p.go() == 0
    now = most = 0
    for x in sorted(p.times(), key=lambda x: x[5]):
        now += 1 if x[2] == "begin" else -1
        most = max(most, now)
    assert 2 <= most <= 4 and [x["name"] for x in p.jobs] == sorted(p.files())
    with pytest.raises(s.Refused, match="1 to 4"):
        p.go(side_by_side=5)


def test_what_is_refused(tmp_path):
    p = Place(tmp_path, a01=OK)
    with pytest.raises(s.Refused, match="swap is on"):
        p.go(swaps=lambda: ["/swapfile file 1 0 -2"])
    with pytest.raises(s.Refused, match="no word on the swap"):
        p.go(swaps=lambda: s.swap(str(tmp_path / "nothing")))
    with pytest.raises(s.Refused, match="the tree of the judge"):
        p.go(tree="0" * 40)
    with pytest.raises(s.Refused, match="kernel log"):
        p.go(kernel=lambda since: "-- No entries --")
    first = p.runner()
    first.check()
    with pytest.raises(s.Refused, match="another runner"):
        p.go()
    first.handle.close()
    (p.judge / "clock.py").write_text("")
    with pytest.raises(s.Refused, match="does not know"):
        p.go()
    (p.judge / "clock.py").unlink()
    (p.judge / "hllc" / "judge.py").write_text(JUDGE + "\n")
    with pytest.raises(s.Refused, match="has changes"):
        p.go()
    assert not p.run.exists()


def test_the_swap_file_is_read(tmp_path):
    (tmp_path / "swaps").write_text("Filename\tType\tSize\tUsed\tPriority\n")
    assert s.swap(str(tmp_path / "swaps")) == []
    (tmp_path / "swaps").write_text("Filename\tType\tSize\tUsed\tPriority\n/swapfile file 8 0 -2\n")
    assert s.swap(str(tmp_path / "swaps")) == ["/swapfile file 8 0 -2"]


def test_swap_that_appears_stops_new_files_only(tmp_path):
    p = Place(tmp_path, a01=OK, a02=OK)
    answers = [[], []]                                          # the start, and a01 before its begin
    assert p.go(side_by_side=1, swaps=lambda: answers.pop() if answers else ["/swapfile"]) == 3
    assert p.files()["a01"]["state"] == "finished" and p.files()["a02"]["state"] == "not begun"
    assert p.go() == 0 and p.files()["a02"]["state"] == "finished"


def test_swap_that_cannot_be_read_ends_no_judge(tmp_path):
    p = Place(tmp_path, a01={"do": "end", "seconds": 0.5}, a02=OK)
    answers = [[], []]
    assert p.go(swaps=lambda: answers.pop() if answers else s.swap(str(tmp_path / "nothing"))) == 3
    assert p.files()["a01"]["state"] == "finished" and p.files()["a02"]["state"] == "not begun"


class Kernel:
    """The kernel log, which cannot be read at the calls that `fails` names."""

    def __init__(self, p, fails):
        self.p, self.fails, self.calls = p, fails, 0

    def __call__(self, since):
        self.calls += 1
        if self.fails(self.calls):
            raise s.Refused("journalctl: exit 1")
        return self.p.log.read_text()


@pytest.mark.parametrize("call", [2, 3, 4, 5])
def test_a_kernel_log_that_cannot_be_read_once(tmp_path, call):
    """Call 1 is the check at the start. The others are the summaries and the look after the kill, which still finds its line."""
    p = Place(tmp_path, a01=[{"do": "die", "kb": 2000}, OK], a02={"do": "end", "seconds": 0.5})
    kernel = Kernel(p, lambda n: n == call)
    assert p.go(kernel=kernel) == 0 and kernel.calls > call
    assert p.files()["a01"]["attempts"] == ["1: killed", "2: finished"] and p.files()["a02"]["attempts"] == ["1: finished"]
    assert "Killed process" in next((p.run / "kernel").glob("*.log")).read_text()
    assert json.loads((p.run / "summary.json").read_text())["kernel log not saved"] is None


def test_a_kernel_log_that_cannot_be_read_after_the_start(tmp_path):
    p = Place(tmp_path, a01=[{"do": "die", "kb": 2000}, OK], a02={"do": "end", "seconds": 0.5})
    assert p.go(kernel=Kernel(p, lambda n: n > 2)) == 0         # the check and the first summary can read it
    x = p.files()["a01"]
    assert x["state"] == "no complete record" and "the kernel log could not be read" in x["why"] and x["attempts"] == ["1: killed"]
    assert p.files()["a02"]["state"] == "finished"
    assert "started" in next((p.run / "kernel").glob("*.log")).read_text()                      # the last one saved stays
    for name in ("progress", "summary.txt"):
        assert "the kernel log could not be read" in (p.run / name).read_text()
    assert p.go() == 0 and p.attempts("a01") == ["a01.1.run.json"]                              # also later no rerun


def test_words_of_a_command_that_is_not_there():
    with pytest.raises(s.Refused):
        s.words("/nothing/journalctl")


def test_other_inputs_are_refused_at_a_new_start(tmp_path):
    p = Place(tmp_path, a01=OK)
    p.go()
    (tmp_path / "a01" / "x.c").write_text("int y;\n")
    with pytest.raises(s.Refused, match="other inputs"):
        p.go()


def test_a_record_without_an_entry_is_not_overwritten(tmp_path):
    p = Place(tmp_path, a01=OK)
    (p.run / "attempts").mkdir(parents=True)
    (p.run / "attempts" / "a01.1.json").write_text("kept")
    with pytest.raises(s.Refused, match="nothing is overwritten"):
        p.go()
    assert (p.run / "attempts" / "a01.1.json").read_text() == "kept"


def test_the_summary_names_limits_that_were_met(tmp_path):
    row = {"verdict": "UNKNOWN", "reason": "memory limit of 4 GB reached", "scans": [{"scan": "random states", "stopped at time limit": True}]}
    kept = {"verdict": "FAULT", "reason": "beside it a memory limit of 4 GB was reached"}
    p = Place(tmp_path, a01={"do": "end", "directions": [{"direction": 0, "verdicts": {"H1": row, "H2": kept}, "joining": {"(ii-a)": row}}]})
    assert p.go() == 0 and p.go() == 0
    x = p.files()["a01"]
    assert x[s.NO_MEMORY] == ["direction 0 (ii-a)", "direction 0 H1"] and x[s.SAFETY] == ["direction 0 random states"]
    assert p.attempts("a01") == ["a01.1.run.json"] and s.SAFETY in (p.run / "summary.txt").read_text()


def test_the_summary_says_what_blocks_each_direction(tmp_path):
    def file(*why):
        return {"do": "end", "directions": [{"direction": d, "verdicts": {}, **({} if x is None else {"blocked": x})} for d, x in enumerate(why)]}
    path, long = "(ii-a): not hit: path 7", "(ii-d): " + "x" * 500
    p = Place(tmp_path, one=file([], [path]), both=file([path, long], [long]), none=file([], []), refused=file(None), failed={"do": "exit"})
    assert p.go() == 0
    x = p.files()
    assert {k: v.get(s.BLOCKED) for k, v in x.items()} == {
        "one": {"0": [], "1": [path]}, "both": {"0": [path, long], "1": [long]}, "none": {"0": [], "1": []}, "refused": {"0": None}, "failed": None}
    assert {v["state"] for k, v in x.items() if k != "failed"} == {"finished"}            # BLOCKED changes neither the state nor the attempts
    assert all(len(v["attempts"]) == 1 for v in x.values())
    lines = (p.run / "summary.txt").read_text().splitlines()
    after = {k: lines[i + 1] for k in x for i, y in enumerate(lines) if y.startswith(f"{k}: finished")}
    cut = long[:200] + " ..."
    assert after == {"one": f"    BLOCKED: direction 1 by {path}", "both": f"    BLOCKED: direction 0 by {path}; {cut} | direction 1 by {cut}",
                     "none": "    BLOCKED: in no direction", "refused": "    BLOCKED: direction 0 not known, the record has no list of what blocks it"}
    assert sum("BLOCKED" in y for y in lines) == 4              # a file without a complete record has no such line


def gone(pid):
    """Ended, or a zombie that nobody has waited for."""
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[0] == "Z"
    except OSError:
        return True


def cut_in_the_middle(p, name, n=1):
    """The runner as a process of its own, killed while the judge of `name` runs (attempt n) and a01 has ended. The pid of that judge."""
    given = json.dumps([str(p.run), p.jobs, str(p.judge), p.tree, str(p.log), str(p.tmp / "lock")])
    code = ("import json, sys; sys.path.insert(0, sys.argv[1]); import scored_run as s; run, jobs, judge, tree, log, lock = json.loads(sys.argv[2]); "
            "s.Run(run, jobs, judge, tree, kernel=lambda since: open(log).read(), swaps=list, lock=lock, patience=0).go()")
    r = subprocess.Popen([sys.executable, "-c", code, HERE, given], stdout=subprocess.DEVNULL)

    def ready():
        entries = [s.read(str(p.run / "attempts" / f"{x}.run.json")) or {} for x in ("a01.1", f"{name}.{n}")]
        begun = (s.read(str(p.run / "attempts" / f"{name}.{n}.json")) or {}).get("complete") is False
        return entries[0].get("state") == "finished" and "pid" in entries[1] and begun and entries[1]["pid"]
    try:
        until = time.time() + 60
        while not (pid := ready()):
            assert time.time() < until and r.poll() is None
            time.sleep(0.05)
    finally:
        r.send_signal(signal.SIGKILL)
        r.wait()
    until = time.time() + 10
    while not gone(pid):
        assert time.time() < until, "the judge goes on without its runner"
        time.sleep(0.05)
    return pid


def test_a_restart_in_the_middle(tmp_path):
    p = Place(tmp_path, a01=OK, a02=[{"do": "wait"}, OK])
    cut_in_the_middle(p, "a02")
    first = (p.run / "attempts" / "a01.1.json").read_bytes()
    assert p.go() == 0
    assert p.attempts("a01") == ["a01.1.run.json"] and (p.run / "attempts" / "a01.1.json").read_bytes() == first
    assert p.entry("a02")["state"] == "cut off" and p.record("a02")["complete"] is False        # kept, under its own name
    x = p.files()["a02"]
    assert x["state"] == "finished" and x["attempts"] == ["1: cut off", "2: finished"] and len(x[s.CUT_OFF]) == 1
    assert not p.entry("a02", 2)[s.ALONE] and s.CUT_OFF in (p.run / "summary.txt").read_text()
    assert x["partial records"] == ["attempts/a02.1.json"] and s.OTHERWISE not in x             # H1 was still open there


def test_a_second_cut_ends_the_attempts(tmp_path):
    p = Place(tmp_path, a01=OK, a02=[{"do": "wait"}, {"do": "wait"}, OK])
    cut_in_the_middle(p, "a02")
    cut_in_the_middle(p, "a02", 2)
    assert p.go() == 0 and p.go() == 0
    x = p.files()["a02"]
    assert x["state"] == "no complete record" and "cut off 2 times" in x["why"] and x["attempts"] == ["1: cut off", "2: cut off"]
    assert [y.split(",")[0] for y in x[s.CUT_OFF]] == ["attempt 1", "attempt 2"] and all("begun 2" in y and "found 2" in y for y in x[s.CUT_OFF])
    assert x["partial records"] == ["attempts/a02.1.json", "attempts/a02.2.json"]


@pytest.mark.parametrize("steps, states, state", [
    ([{"do": "wait"}, {"do": "die", "kb": 2000}, {"do": "wait"}, OK], ["cut off", "killed", "cut off"], "no complete record"),
    ([{"do": "die", "kb": 2000}, {"do": "wait"}, OK], ["killed", "cut off", "finished"], "finished")])
def test_a_cut_of_the_rerun_alone(tmp_path, steps, states, state):
    """It counts like every other: the second one of a file ends its attempts, the first one does not."""
    p = Place(tmp_path, a01=OK, a02=steps)
    for n, what in enumerate(steps, 1):
        if what["do"] == "wait":
            cut_in_the_middle(p, "a02", n)
    assert p.go() == 0 and p.go() == 0
    x = p.files()["a02"]
    assert x["state"] == state and x["attempts"] == [f"{n}: {y}" for n, y in enumerate(states, 1)]
    assert p.entry("a02", len(states))[s.ALONE] and len(x[s.CUT_OFF]) == states.count("cut off")


def test_a_partial_record_that_differs(tmp_path):
    def rows(key, **v):
        return {k: {key: x} for k, x in v.items()}
    partial = {"finished directions": [{"direction": 0, "verdicts": rows("provisional verdict", H1="VERIFIED", H2="UNKNOWN", H3="TESTED")}],
               "in progress": {"direction": 1, "joining": {"(ii-a)": {"provisional verdict": "TESTED"}}, "verdicts": rows("provisional verdict", H1="FAULT")},
               "open": ["direction 1: H2"]}
    full = [{"direction": 0, "verdicts": rows("verdict", H1="FAULT", H2="VERIFIED", H3="TESTED")},
            {"direction": 1, "joining": {"(ii-a)": {"verdict": "UNKNOWN"}}, "verdicts": rows("verdict", H1="FAULT", H2="FAULT")}]
    p = Place(tmp_path, a01=OK, a02=[{"do": "wait", "partial": partial}, {"do": "end", "directions": full}])
    cut_in_the_middle(p, "a02")
    assert p.go() == 0
    assert p.files()["a02"][s.OTHERWISE] == ["attempt 1, direction 0 H1: VERIFIED in the partial record, FAULT in the full one",
                                             "attempt 1, direction 1 (ii-a): TESTED in the partial record, UNKNOWN in the full one"]
    assert s.OTHERWISE in (p.run / "summary.txt").read_text()


def test_a_restart_is_refused_while_the_kernel_log_cannot_be_read(tmp_path):
    p = Place(tmp_path, a01=OK, a02=[{"do": "wait"}, OK])
    cut_in_the_middle(p, "a02")
    with pytest.raises(s.Refused, match="journalctl"):
        p.go(kernel=Kernel(p, lambda n: n > 1))
    assert p.entry("a02")["state"] == "runs" and p.attempts("a02") == ["a02.1.run.json"]


@pytest.mark.parametrize("kb, state", [(s.SMALL, "no complete record"), (2000, "finished")])
def test_a_restart_after_the_kernel_killed_the_judge(tmp_path, kb, state):
    """Runner and judge both ended, but the kernel log tells that memory ended the judge: the rule for kills, not the one for restarts."""
    p = Place(tmp_path, a01=OK, a02=[{"do": "wait"}, OK])
    pid = cut_in_the_middle(p, "a02")
    with open(p.log, "a") as f:
        f.write(f"2026-01-01T00:00:00+0000 host kernel: Out of memory: Killed process {pid} (python) total-vm:1kB, anon-rss:{kb}kB, file-rss:0kB\n")
    assert p.go() == 0
    x = p.files()["a02"]
    assert p.entry("a02")["state"] == "killed" and x["state"] == state and s.CUT_OFF not in x
    assert len(p.attempts("a02")) == (2 if state == "finished" else 1)


def test_the_command_line(tmp_path):
    p = Place(tmp_path, a01=OK)
    (tmp_path / "jobs.json").write_text(json.dumps(p.jobs))
    r = subprocess.run([sys.executable, os.path.join(HERE, "scored_run.py"), str(p.run), str(tmp_path / "jobs.json"), "--judge", str(p.judge), "--tree", "0"],
                       capture_output=True, text=True)
    assert r.returncode == 2 and r.stderr.startswith("refused: ")
