"""Prepare worktree-local test dependencies before timing one canary command."""

from __future__ import annotations

import argparse
import json
import os
import shlex
import signal
import subprocess
import sys
from pathlib import Path


def _run(command: str, root: Path, env: dict[str, str], timeout: float) -> tuple[int, bool]:
    with subprocess.Popen(
        ["bash", "-e", "-o", "pipefail", "-c", command],
        cwd=root,
        env=env,
        stdout=sys.stderr,
        stderr=sys.stderr,
        start_new_session=True,
    ) as process:
        try:
            return process.wait(timeout=timeout), False
        except subprocess.TimeoutExpired:
            # Kill the shell's children too; a timed-out test must not outlive the gate.
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            return 124, True


def run_canary(
    worktree: Path,
    command: str,
    setup_command: str = "",
    timeout: float = 30,
    *,
    python_venv: bool = False,
) -> dict[str, str | int | bool]:
    phase = "setup"
    current_command = setup_command
    try:
        root = worktree.resolve(strict=True)
        if not root.is_dir() or not command.strip() or timeout <= 0:
            raise ValueError("worktree must be a directory, command non-empty and timeout positive")
        environment = root / ".venv"
        if environment.exists() and not environment.is_dir():
            raise ValueError("the selected worktree's .venv must be a directory, not an external pointer file")
        candidates = [environment]
        if (root / "pdm.lock").is_file():
            candidates.extend(root / name for name in ("venv", "env"))
        if any(not candidate.resolve().is_relative_to(root) for candidate in candidates):
            raise ValueError("refusing a virtual environment outside the selected worktree")
        env = dict(os.environ)
        for name in (
            "VIRTUAL_ENV",
            "PYTHONHOME",
            "PYTHONPATH",
            "UV_PROJECT",
            "UV_WORKING_DIR",
            "UV_NO_SYNC",
            "UV_ACTIVE",
            "CONDA_PREFIX",
            "CONDA_DEFAULT_ENV",
            "PDM_PROJECT",
            "PDM_PYTHON",
            "PDM_IN_VENV",
            "PIPENV_PIPFILE",
            "PIPENV_ACTIVE",
            "PIP_PREFIX",
            "PIP_TARGET",
            "PIP_USER",
        ):
            env.pop(name, None)
        env["UV_PROJECT_ENVIRONMENT"] = str(environment)
        env["PATH"] = str(environment / "bin") + os.pathsep + env.get("PATH", "")
        env.update(
            POETRY_VIRTUALENVS_CREATE="true",
            POETRY_VIRTUALENVS_IN_PROJECT="true",
            POETRY_VIRTUALENVS_PATH=str(environment),
            PDM_USE_VENV="true",
            PDM_VENV_IN_PROJECT="true",
            PDM_IGNORE_SAVED_PYTHON="1",
            PDM_IGNORE_ACTIVE_VENV="1",
            PIPENV_VENV_IN_PROJECT="1",
            PIPENV_IGNORE_VIRTUALENVS="1",
            PIPENV_DONT_LOAD_ENV="1",
        )
        if python_venv and not (environment / "bin" / "python").is_file():
            bootstrap = f"{shlex.quote(sys.executable)} -m venv {shlex.quote(str(environment))}"
            current_command = f"{bootstrap} && ({setup_command}\n)" if setup_command.strip() else bootstrap
        if current_command.strip():
            code, timed_out = _run(current_command, root, env, 600)
            if code:
                return {
                    "status": "error",
                    "event": "CANARY_SETUP_FAILED",
                    "phase": phase,
                    "command": current_command,
                    "exit_code": code,
                    "timed_out": timed_out,
                }
        phase = "canary"
        current_command = command
        env["UV_NO_SYNC"] = "1"
        code, timed_out = _run(command, root, env, timeout)
        return {
            "status": "ok" if code == 0 else "error",
            "event": "CANARY_PASSED" if code == 0 else "CANARY_FAILED",
            "phase": phase,
            "command": command,
            "exit_code": code,
            "timed_out": timed_out,
        }
    except (OSError, ValueError) as exc:
        return {
            "status": "error",
            "event": "CANARY_SETUP_FAILED" if phase == "setup" else "CANARY_FAILED",
            "phase": phase,
            "command": current_command,
            "exit_code": 2,
            "timed_out": False,
            "error": str(exc),
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worktree", type=Path, required=True)
    parser.add_argument("--setup-command", default="")
    parser.add_argument("--command", required=True)
    parser.add_argument("--python-venv", action="store_true", help="bootstrap an unmanaged Python project's local venv")
    args = parser.parse_args()
    result = run_canary(args.worktree, args.command, args.setup_command, python_venv=args.python_venv)
    print(json.dumps(result))
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
