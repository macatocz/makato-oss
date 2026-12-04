"""Exercise canary preparation, environment isolation and subprocess deadlines."""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from build_start_canary import run_canary  # noqa: E402


class BuildStartCanaryTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.worktree = self.root / "worktree with spaces"
        self.worktree.mkdir()
        self.python = shlex.quote(sys.executable)

    def command(self, code: str) -> str:
        return f"{self.python} -c {shlex.quote(code)}"

    def test_fresh_environment_is_prepared_before_its_interpreter_runs(self) -> None:
        outside = self.root / "runtime"
        outside.mkdir()
        poison = self.root / "poison"
        poison.mkdir()
        marker = self.root / "inherited-python-ran"
        (poison / "sitecustomize.py").write_text(
            f"from pathlib import Path; Path({str(marker)!r}).touch()\n",
            encoding="utf-8",
        )
        setup = f"{self.python} -m venv --without-pip .venv"
        code = "import os, sys; assert sys.prefix == os.environ['UV_PROJECT_ENVIRONMENT']"
        canary = f'"$UV_PROJECT_ENVIRONMENT/bin/python" -c {shlex.quote(code)}'
        with patch.dict(
            os.environ,
            {
                "UV_PROJECT_ENVIRONMENT": str(outside),
                "VIRTUAL_ENV": str(outside),
                "UV_NO_SYNC": "1",
                "PYTHONPATH": str(poison),
            },
        ):
            result = run_canary(self.worktree, canary, setup)
        self.assertEqual(result["event"], "CANARY_PASSED", result)
        self.assertFalse(marker.exists(), "inherited PYTHONPATH executed outside the worktree")
        self.assertEqual(list(outside.iterdir()), [], "shared runtime was modified")

    def test_external_venv_symlink_is_refused_before_setup(self) -> None:
        outside = self.root / "runtime"
        outside.mkdir()
        (self.worktree / ".venv").symlink_to(outside, target_is_directory=True)
        result = run_canary(self.worktree, "true", "touch .venv/modified")
        self.assertEqual(result["event"], "CANARY_SETUP_FAILED")
        self.assertFalse((outside / "modified").exists())

    def test_failed_setup_does_not_execute_the_canary_or_claim_a_red_test(self) -> None:
        result = run_canary(
            self.worktree,
            "touch should-not-run",
            self.command("raise RuntimeError('setup failed')"),
        )
        self.assertEqual((result["event"], result["phase"]), ("CANARY_SETUP_FAILED", "setup"))
        self.assertFalse((self.worktree / "should-not-run").exists())

    def test_dependency_preparation_does_not_consume_the_test_deadline(self) -> None:
        setup = self.command("import time; from pathlib import Path; time.sleep(0.4); Path('ready').touch()")
        result = run_canary(self.worktree, "test -f ready", setup, timeout=0.1)
        self.assertEqual(result["event"], "CANARY_PASSED", result)

    def test_unmanaged_pip_installs_only_into_the_worktree_environment(self) -> None:
        outside = self.root / "runtime"
        subprocess.run([sys.executable, "-m", "venv", str(outside)], check=True, capture_output=True)
        wheel = self.worktree / "canary_env_probe-1.0-py3-none-any.whl"
        with ZipFile(wheel, "w") as archive:
            archive.writestr("canary_env_probe.py", "VALUE = 'isolated-canary'\n")
            archive.writestr("canary_env_probe-1.0.dist-info/METADATA", "Metadata-Version: 2.1\nName: canary-env-probe\nVersion: 1.0\n")
            archive.writestr("canary_env_probe-1.0.dist-info/WHEEL", "Wheel-Version: 1.0\nGenerator: test\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
            archive.writestr("canary_env_probe-1.0.dist-info/RECORD", "")
        code = "import canary_env_probe, os, sys; assert canary_env_probe.VALUE == 'isolated-canary'; assert sys.prefix == os.environ['UV_PROJECT_ENVIRONMENT']"
        with patch.dict(
            os.environ,
            {
                "PATH": str(outside / "bin") + os.pathsep + os.environ.get("PATH", ""),
                "VIRTUAL_ENV": str(outside),
                "PIP_TARGET": str(outside / "wrong-target"),
            },
        ):
            result = run_canary(
                self.worktree,
                f"python3 -c {shlex.quote(code)}",
                f"python3 -m pip install --no-index --no-deps {shlex.quote(wheel.name)}",
                python_venv=True,
            )
        self.assertEqual(result["event"], "CANARY_PASSED", result)
        self.assertEqual(list(outside.rglob("canary_env_probe.py")), [], "package escaped into the inherited runtime")

    def test_piped_setup_failure_does_not_execute_the_canary(self) -> None:
        result = run_canary(self.worktree, "touch should-not-run", self.command("raise SystemExit(7)") + " | tee setup.log")
        self.assertEqual((result["event"], result["exit_code"]), ("CANARY_SETUP_FAILED", 7))
        self.assertFalse((self.worktree / "should-not-run").exists())

    def test_piped_test_failure_is_not_hidden_by_a_successful_logger(self) -> None:
        result = run_canary(self.worktree, self.command("raise SystemExit(7)") + " | tee canary.log")
        self.assertEqual((result["event"], result["exit_code"]), ("CANARY_FAILED", 7))

    def test_multiline_setup_stops_before_a_successful_trailing_command(self) -> None:
        setup = self.command("raise SystemExit(9)") + "\nprintf 'setup finished\\n'"
        result = run_canary(self.worktree, "touch should-not-run", setup)
        self.assertEqual((result["event"], result["exit_code"]), ("CANARY_SETUP_FAILED", 9))
        self.assertFalse((self.worktree / "should-not-run").exists())

    def test_multiline_canary_failure_is_not_hidden_by_cleanup(self) -> None:
        command = self.command("raise SystemExit(9)") + "\nprintf 'cleanup finished\\n'"
        result = run_canary(self.worktree, command)
        self.assertEqual((result["event"], result["exit_code"]), ("CANARY_FAILED", 9))

    def test_venv_pointer_file_is_refused_before_setup(self) -> None:
        (self.worktree / ".venv").write_text(str(self.root / "runtime"), encoding="utf-8")
        result = run_canary(self.worktree, "true", "touch should-not-run")
        self.assertEqual(result["event"], "CANARY_SETUP_FAILED")
        self.assertFalse((self.worktree / "should-not-run").exists())

    def test_pdm_external_environment_alias_is_refused_before_setup(self) -> None:
        outside = self.root / "runtime"
        outside.mkdir()
        (self.worktree / "pdm.lock").touch()
        (self.worktree / "venv").symlink_to(outside, target_is_directory=True)
        result = run_canary(self.worktree, "true", "touch venv/modified")
        self.assertEqual(result["event"], "CANARY_SETUP_FAILED")
        self.assertFalse((outside / "modified").exists())

    def test_real_assertion_failure_is_not_suppressed(self) -> None:
        result = run_canary(self.worktree, self.command("assert 2 + 2 == 5"))
        self.assertEqual((result["event"], result["phase"], result["exit_code"]), ("CANARY_FAILED", "canary", 1))

    def test_deadline_kills_descendants_instead_of_leaving_a_test_running(self) -> None:
        child = "import time; from pathlib import Path; time.sleep(0.5); Path('orphan-ran').touch()"
        parent = f"import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', {child!r}]); time.sleep(10)"
        result = run_canary(self.worktree, self.command(parent), timeout=0.15)
        self.assertEqual((result["event"], result["timed_out"], result["exit_code"]), ("CANARY_FAILED", True, 124))
        time.sleep(0.6)
        self.assertFalse((self.worktree / "orphan-ran").exists())

    def test_missing_worktree_does_not_run_setup_elsewhere(self) -> None:
        result = run_canary(self.root / "missing", "true", "touch should-not-run")
        self.assertEqual(result["event"], "CANARY_SETUP_FAILED")
        self.assertFalse((self.root / "should-not-run").exists())

    def test_cli_applies_no_unsupported_test_runner_flags(self) -> None:
        script = Path(__file__).with_name("build_start_canary.py")
        # argparse rejects unknown options, just like pytest without pytest-timeout.
        code = "import argparse; from pathlib import Path; argparse.ArgumentParser().parse_args(); Path('executed').touch()"
        process = subprocess.run(
            [sys.executable, str(script), "--worktree", str(self.worktree), "--command", self.command(code)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertTrue((self.worktree / "executed").exists())
        self.assertEqual(json.loads(process.stdout)["event"], "CANARY_PASSED")


if __name__ == "__main__":
    unittest.main()
