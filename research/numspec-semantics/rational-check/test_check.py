"""Focused offline tests. The transcript tests simulate the Lean process."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import check

HALF = Path(__file__).with_name("half.json")


class Inputs(unittest.TestCase):
    def test_bound(self):
        large = "9" * 32
        self.assertEqual(check.parse_bound("1/1"), (1, 1))
        self.assertEqual(check.parse_bound(f"{large}/1"), (int(large), 1))
        self.assertEqual(check.parse_bound(f"1/{large}"), (1, int(large)))
        for bad in ("", "1", "0/1", "1/0", "-1/2", "+1/2", "1/-2", "01/2", "1/02",
                    "2/4", "1/2/3", " 1/2", "1/2\n", "１/2", "1/٢", "1/2\n#eval 0",
                    "1.0/1", "1/1e0", "-0/1", "1/-0", f"{large}9/1", f"1/{large}9"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check.parse_bound(bad)

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "input.json"

    def parse(self, data):
        self.path.write_bytes(data)
        return check.read_certificate(self.path)

    def test_limits(self):
        big = 10**32 - 1
        for n in (1, 64):
            record = [n, [-big, 1], [[0, 1], [1, big], [1, 2]], [[1, 1]] * 3]
            data = json.dumps(record).encode().ljust(4096)
            self.assertEqual(self.parse(data), (n, (-big, 1), ((0, 1), (1, big), (1, 2)),
                                                ((1, 1),) * 3))
            with self.assertRaises(ValueError):
                self.parse(data + b" ")

    def test_ratio_width(self):
        n, _, u, v = json.loads(HALF.read_bytes())
        for big in (10**32, 10**33 - 1):
            for lam in ([big, 1], [-big, 1], [1, big], [-big, big - 1]):
                with self.subTest(lam=lam):
                    data = json.dumps([n, lam, u, v]).encode()
                    self.assertEqual(self.parse(data)[1], tuple(lam))

    def test_state_width(self):
        big = 10**32 - 1
        for group in (2, 3):
            for slot in range(3):
                record = json.loads(HALF.read_bytes())
                for state in ([big, 1], [-big, 1], [1, big]):
                    with self.subTest(group=group, slot=slot, state=state):
                        record[group][slot] = state
                        self.assertEqual(self.parse(json.dumps(record).encode())[group][slot],
                                         tuple(state))
                for state in ([10**32, 1], [-10**32, 1], [1, 10**32]):
                    with self.subTest(group=group, slot=slot, state=state):
                        record[group][slot] = state
                        with self.assertRaises(ValueError):
                            self.parse(json.dumps(record).encode())

    def test_integer_cap_before_conversion(self):
        with patch.object(check, "int", create=True) as convert:
            for token in ("9" * 34, "-" + "9" * 34, "-0"):
                with self.subTest(token=token), self.assertRaises(ValueError):
                    check.parse_integer(token)
            convert.assert_not_called()

    def test_shapes_and_types(self):
        n, lam, u, v = json.loads(HALF.read_bytes())
        bad = [None, {}, "[]", [], [n, lam, u], [n, lam, u, v, {}],
               [n, lam, u[:2], v], [n, lam, u, v + [lam]], [n, lam, u, [1, 2, 3]]]
        bad += [[x, lam, u, v] for x in (True, False, "12", 12.0, 0, -1, 65, 10**32, 10**33)]
        for x in (1, "1/1", {}, [], [1], [1, 2, 3], [0, 2], [2, 4], [-2, 4],
                  [1, 0], [1, -2], [True, 1], [1, True], [None, 1], [1, 1.0],
                  ["1)\n#eval 0", 1], [1.0, 1], [10**33, 1], [-10**33, 1], [1, 10**33]):
            bad.extend(([n, x, u, v], [n, lam, [x, *u[1:]], v], [n, lam, u, [*v[:2], x]]))
        for value in bad:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.parse(json.dumps(value).encode())

    def test_json(self):
        half = HALF.read_bytes()
        bad = [b"", b"\xff", b"[" * 1900 + b"]" * 1900, half + b"[]", half + b"#eval 0"]
        bad.extend(half.replace(b"-1", token, 1) for token in
                   (b"NaN", b"Infinity", b"-Infinity", b"1e0", b"-0", b"01", b"+1"))
        bad.append(half.replace(b"[1,1]", b"[-0,1]", 1))
        for data in bad:
            with self.subTest(data=data[:40]), self.assertRaises(ValueError):
                self.parse(data)

    def test_input_error_precedes_lean(self):
        self.path.write_bytes(b"[]")
        with patch.object(check, "replay") as replay, redirect_stderr(StringIO()):
            for args in ([], ["1/2"], ["1", str(HALF)], ["1/2", str(self.path)],
                         ["1/2", str(self.path.parent)], ["1/2", str(HALF), "extra"]):
                self.assertEqual(check.main(args), 2)
            replay.assert_not_called()


class Environment(unittest.TestCase):
    def test_package_paths_and_pin(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(check.os.environ, clear=True):
            root = Path(tmp).resolve()
            (root / "lean-toolchain").write_text("pinned\n")
            cache = root / ".lake/packages/example/.lake/build/lib/lean"
            with patch.object(check, "LEAN", root), \
                    patch.object(check.shutil, "which", return_value=str(root / "lean")):
                with self.assertRaises(ValueError):
                    check.lean_env()
                cache.mkdir(parents=True)
                self.assertEqual(check.lean_env()["LEAN_PATH"], str(cache))
                check.os.environ.update(LEAN_PATH=str(root), ELAN_TOOLCHAIN="other")
                env = check.lean_env()
                self.assertEqual(env["LEAN_PATH"], str(root))
                self.assertEqual(env["ELAN_TOOLCHAIN"], "pinned")
                for bad in (".", str(root / "missing"), str(root) + check.os.pathsep):
                    check.os.environ["LEAN_PATH"] = bad
                    with self.assertRaises(ValueError):
                        check.lean_env()

    def test_missing_proxy_toolchain(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            lean = root / "lean"
            lean.touch()
            (root / "elan").hardlink_to(lean)
            out, err = StringIO(), StringIO()
            with patch.dict(check.os.environ, ELAN_HOME=str(root), LEAN_PATH=str(root)), \
                    patch.object(check.shutil, "which", return_value=str(lean)), \
                    patch.object(check, "proof_context", return_value=("", b"")), \
                    patch.object(subprocess, "run") as launch, \
                    redirect_stdout(out), redirect_stderr(err):
                status = check.main(["1/2", str(HALF)])
            launch.assert_not_called()
            self.assertEqual((status, out.getvalue(), err.getvalue()),
                             (2, "", "replay error  missing pinned Lean toolchain for offline replay\n"))


class Transcript(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, cls.reports = check.proof_context()

    def setUp(self):
        for target, replacement in (("proof_context", (self.source, self.reports)), ("lean_env", {})):
            mock = patch.object(check, target, return_value=replacement)
            mock.start()
            self.addCleanup(mock.stop)

    def invoke(self, stdout=b"", stderr=b"", error=None, bound="1/2"):
        output, errors = StringIO(), StringIO()
        result = subprocess.CompletedProcess(["lean"], 0, stdout, stderr)
        with patch.object(subprocess, "run", return_value=result, side_effect=error) as run:
            with redirect_stdout(output), redirect_stderr(errors):
                status = check.main([bound, str(HALF)])
            run.assert_called_once()
            self.assertEqual(run.call_args.args[0], ["lean", "-j1", "-DwarningAsError=true", "--stdin"])
            options = run.call_args.kwargs
            self.assertEqual(options["cwd"], check.LEAN)
            self.assertTrue(options["check"])
            self.assertGreater(options["timeout"], 0)
            self.assertFalse(options.get("shell"))
            self.assertEqual(options["input"].count(b"#eval"), 1)
        if status == 2:
            self.assertEqual(output.getvalue(), "")
            self.assertTrue(errors.getvalue())
        return status, output.getvalue(), options["input"]

    def test_one_evaluation(self):
        self.assertEqual(len(self.reports.splitlines()), 112)
        self.assertTrue(self.reports.endswith(
            b"'replay_sound' depends on axioms: [propext, Classical.choice, Quot.sound]\n"))
        status, output, module = self.invoke(self.reports + b"(true, 31)\n")
        self.assertEqual(status, 0)
        self.assertEqual(output, "accepted c=1/2 N=12 checker_calls=31\n")
        self.assertEqual(module.decode().split("#eval")[1],
                         " checkFirstCenter (1/2) 12 ⟨(1/1), ((1/3), (-1/2), (1/3)), "
                         "((1/3), (-1/3), (1/3))⟩\n")
        status, output, module = self.invoke(self.reports + b"(false, 1)\n", bound="1/3")
        self.assertEqual(status, 1)
        self.assertEqual(output, "rejected c=1/3 N=12 checker_calls=1\n")
        self.assertIn(b"#eval checkFirstCenter (1/3) 12 ", module)

    def test_fail_closed(self):
        result = b"(true, 31)\n"
        good = self.reports + result
        bad = [b"", result, self.reports, good + result, good + b"\n", b"warning\n" + good,
               good[:-1], good.replace(b"\n", b"\r\n"), good.replace(b"replay_sound", b"other"),
               good.replace(b"Quot.sound", b"sorryAx", 1), good.split(b"\n", 1)[1]]
        bad.extend(self.reports + tail for tail in
                   (b"(true, 0)\n", b"(true, 031)\n", b"(true, 112)\n", b"(True, 31)\n",
                    b"(false, -1)\n", b"\xff", b"(true, 31)\nwarning\n"))
        for transcript in bad:
            with self.subTest(tail=transcript[-80:]):
                self.assertEqual(self.invoke(transcript)[0], 2)
        self.assertEqual(self.invoke(good, stderr=b"warning\n")[0], 2)
        for error in (OSError(), subprocess.CalledProcessError(1, ["lean"]),
                      subprocess.TimeoutExpired(["lean"], 1)):
            with self.subTest(error=error):
                self.assertEqual(self.invoke(good, error=error)[0], 2)


if __name__ == "__main__":
    unittest.main()
