"""Behavioral coverage for update-safe shell exports and system installation."""

from __future__ import annotations

import importlib.util
import json
import os
import shlex
import stat
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/plugin-environment.py"
ROOT_KEYS = ("MAKATO_BUILD_ROOT", "MAKATO_ORCHESTRATE_ROOT", "MAKATO_ORCHESTRATE_SHARED")
READ_ENV = "import json,os; print(json.dumps({key:os.environ.get(key) for key in " + repr(ROOT_KEYS) + "}))"


def _module():
    spec = importlib.util.spec_from_file_location("plugin_environment", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _environment(home: Path, **extra: str) -> dict[str, str]:
    return {"HOME": str(home), "PATH": "/usr/bin:/bin", **extra}


def _registry(home: Path, suffix: str = "old") -> tuple[dict, dict]:
    installed: dict = {"version": 2, "plugins": {}}
    enabled: dict = {"plugins": {}}
    for name, required in (("makato-build", "review_loop.py"), ("makato-orchestrate", "progress-comment.sh")):
        root = home / f"{name} {suffix} $(touch PWNED) ' quoted"
        (root / ".claude-plugin").mkdir(parents=True)
        (root / ".claude-plugin/plugin.json").write_text(json.dumps({"name": name}))
        (root / "shared").mkdir()
        (root / "shared" / required).touch()
        installed["plugins"][f"{name}@makato-suite"] = [{"scope": "user", "installPath": str(root)}]
        enabled["plugins"][name] = {"enabled": True}
    _save_registry(home, installed, enabled)
    return installed, enabled


def _save_registry(home: Path, installed: dict, enabled: dict) -> None:
    directory = home / ".omp/plugins"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "installed_plugins.json").write_text(json.dumps(installed))
    (directory / "omp-plugins.lock.json").write_text(json.dumps(enabled))


def _exports(home: Path, **extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT)], env=_environment(home, **extra), text=True, capture_output=True, timeout=10)


def _shell(home: Path, command: str, shell: str = "bash", **extra: str) -> dict:
    result = subprocess.run(
        [shell, "-c", command + f"; /usr/bin/python3 -c {shlex.quote(READ_ENV)}"],
        env=_environment(home, **extra),
        cwd=home,
        text=True,
        capture_output=True,
        check=True,
        timeout=10,
    )
    assert result.stderr == ""
    return json.loads(result.stdout)


def test_registry_relocation_is_seen_in_fresh_shell_without_code_execution(tmp_path):
    for suffix in ("old", "upgraded"):
        registry, _ = _registry(tmp_path, suffix)
        values = _shell(tmp_path, f'eval "$({shlex.quote(sys.executable)} {shlex.quote(str(SCRIPT))})"')
        assert values[ROOT_KEYS[0]] == registry["plugins"]["makato-build@makato-suite"][0]["installPath"]
        assert values[ROOT_KEYS[1]] == registry["plugins"]["makato-orchestrate@makato-suite"][0]["installPath"]
        assert values[ROOT_KEYS[2]] == values[ROOT_KEYS[1]] + "/shared"
        assert not (tmp_path / "PWNED").exists()


def test_explicit_bindings_are_not_replaced_even_when_registry_is_broken(tmp_path):
    registry, _ = _registry(tmp_path)
    orchestrate = registry["plugins"]["makato-orchestrate@makato-suite"][0]["installPath"]
    (tmp_path / ".omp/plugins/installed_plugins.json").write_text("not JSON")
    explicit = {ROOT_KEYS[0]: "/pinned/build", ROOT_KEYS[1]: orchestrate, ROOT_KEYS[2]: "/pinned/shared"}
    result = _exports(tmp_path, **explicit)
    assert result.returncode == 0 and result.stdout == "" and result.stderr == ""
    del explicit[ROOT_KEYS[2]]
    values = _shell(tmp_path, f'eval "$({shlex.quote(sys.executable)} {shlex.quote(str(SCRIPT))})"', **explicit)
    assert values == {**explicit, ROOT_KEYS[2]: orchestrate + "/shared"}


def test_no_omp_installation_leaves_other_users_shells_alone(tmp_path):
    result = _exports(tmp_path)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


def test_unrelated_omp_installation_is_quiet(tmp_path):
    _save_registry(tmp_path, {"plugins": {"other@suite": []}}, {"plugins": {"other": {"enabled": True}}})
    result = _exports(tmp_path)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


def test_explicit_orchestrate_derives_shared_without_an_omp_registry(tmp_path):
    orchestrate = tmp_path / "explicit-orchestrate"
    (orchestrate / "shared").mkdir(parents=True)
    result = _module().resolve_environment(tmp_path, {"MAKATO_ORCHESTRATE_ROOT": str(orchestrate)})
    assert result == {ROOT_KEYS[2]: str(orchestrate / "shared")}


@pytest.mark.parametrize("failure", ["disabled", "ambiguous", "project-only", "relative", "wrong-plugin", "missing-helper", "malformed", "missing-lock"])
def test_invalid_second_plugin_never_prints_partial_exports(tmp_path, failure):
    registry, enabled = _registry(tmp_path)
    entries = registry["plugins"]["makato-orchestrate@makato-suite"]
    root = Path(entries[0]["installPath"])
    if failure == "disabled":
        enabled["plugins"]["makato-orchestrate"]["enabled"] = False
    elif failure == "ambiguous":
        entries.append(dict(entries[0]))
    elif failure == "project-only":
        entries[0]["scope"] = "project"
    elif failure == "relative":
        entries[0]["installPath"] = "relative/plugin"
    elif failure == "wrong-plugin":
        (root / ".claude-plugin/plugin.json").write_text('{"name":"other"}')
    elif failure == "missing-helper":
        (root / "shared/progress-comment.sh").unlink()
    _save_registry(tmp_path, registry, enabled)
    if failure == "malformed":
        (tmp_path / ".omp/plugins/installed_plugins.json").write_text("[]")
    elif failure == "missing-lock":
        (tmp_path / ".omp/plugins/omp-plugins.lock.json").unlink()
    result = _exports(tmp_path)
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.startswith("makato-roots: ")


def test_installer_preserves_config_and_backups_and_is_idempotent(tmp_path):
    system = tmp_path / "system"
    (system / "etc").mkdir(parents=True)
    environment = system / "etc/environment"
    bashrc = system / "etc/bash.bashrc"
    original_env = 'PATH="/usr/bin:/bin"\nUNRELATED="preserve me"\n'
    original_rc = "# Existing shell configuration.\nexport KEEP_ME=yes\n"
    environment.write_text(original_env)
    environment.chmod(0o600)
    bashrc.write_text(original_rc)
    installer = _module()
    assert installer._install(system) == 4
    after_first = {path: path.read_bytes() for path in system.rglob("*") if path.is_file()}
    assert installer._install(system) == 0
    assert {path: path.read_bytes() for path in system.rglob("*") if path.is_file()} == after_first
    assert environment.read_text().startswith(original_env)
    assert bashrc.read_text().startswith(original_rc)
    assert stat.S_IMODE(environment.stat().st_mode) == 0o600
    backups = system / "var/backups/makato-plugin-environment"
    assert next(backups.glob("*/etc/environment")).read_text() == original_env
    assert next(backups.glob("*/etc/bash.bashrc")).read_text() == original_rc
    assert all(stat.S_IMODE(path.stat().st_mode) == 0o600 for path in backups.rglob("*") if path.is_file())
    assert all(stat.S_IMODE(path.stat().st_mode) == 0o700 for path in backups.glob("*") if path.is_dir())


@pytest.mark.parametrize("conflict", ["bash-env", "export-bash-env", "symlink", "hardlink"])
def test_installer_refuses_conflicting_or_aliased_configuration_without_mutation(tmp_path, conflict):
    system = tmp_path / "system"
    (system / "etc").mkdir(parents=True)
    original = tmp_path / "unrelated"
    original.write_text("UNRELATED=preserved\n")
    environment = system / "etc/environment"
    if conflict == "symlink":
        environment.symlink_to(original)
    elif conflict == "hardlink":
        os.link(original, environment)
    else:
        prefix = "export " if conflict == "export-bash-env" else ""
        environment.write_text(f'{prefix}BASH_ENV="/existing/initializer.sh"\n')
    before = environment.read_bytes()
    with pytest.raises(ValueError):
        _module()._install(system)
    assert environment.read_bytes() == before
    assert original.read_text() == "UNRELATED=preserved\n"
    assert not (system / "etc/profile.d").exists()
    assert not (system / "usr").exists()


@pytest.mark.parametrize("shell", ["bash", "sh"])
def test_installed_profile_and_pam_bash_env_resolve_updated_registry(tmp_path, shell):
    system = tmp_path / "system"
    _module()._install(system)
    profile = system / "etc/profile.d/makato-roots.sh"
    for suffix in ("before-upgrade", "after-upgrade"):
        registry, _ = _registry(tmp_path, suffix)
        values = _shell(tmp_path, f". {shlex.quote(str(profile))}", shell)
        assert values[ROOT_KEYS[0]] == registry["plugins"]["makato-build@makato-suite"][0]["installPath"]
        assert values[ROOT_KEYS[1]] == registry["plugins"]["makato-orchestrate@makato-suite"][0]["installPath"]
        assert values[ROOT_KEYS[2]] == values[ROOT_KEYS[1]] + "/shared"
        if shell == "bash":
            pam_env = dict(line.split("=", 1) for line in (system / "etc/environment").read_text().splitlines() if line)
            assert _shell(tmp_path, ":", BASH_ENV=shlex.split(pam_env["BASH_ENV"])[0]) == values


def test_new_public_directories_ignore_a_restrictive_installer_umask(tmp_path):
    mask = os.umask(0o077)
    try:
        _module()._install(tmp_path / "system")
    finally:
        os.umask(mask)
    assert stat.S_IMODE((tmp_path / "system/usr/local/libexec").stat().st_mode) == 0o755
    assert stat.S_IMODE((tmp_path / "system/etc/profile.d").stat().st_mode) == 0o755


def test_interactive_bash_executes_installed_global_hook_and_preserves_bash_env(tmp_path):
    registry, _ = _registry(tmp_path)
    system = tmp_path / "system"
    bashrc = system / "etc/bash.bashrc"
    bashrc.parent.mkdir(parents=True)
    # Discard any exports from the test host's own global Bash startup.
    bashrc.write_text("unset " + " ".join(ROOT_KEYS) + "\n")
    _module()._install(system)
    result = subprocess.run(
        ["bash", "--noprofile", "--rcfile", str(bashrc), "-i", "-c", "/usr/bin/python3 -c " + shlex.quote(READ_ENV)],
        env=_environment(tmp_path),
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
    )
    values = json.loads(result.stdout)
    assert values[ROOT_KEYS[0]] == registry["plugins"]["makato-build@makato-suite"][0]["installPath"]
    assert values[ROOT_KEYS[1]] == registry["plugins"]["makato-orchestrate@makato-suite"][0]["installPath"]
    assert values[ROOT_KEYS[2]] == values[ROOT_KEYS[1]] + "/shared"
    profile = system / "etc/profile.d/makato-roots.sh"
    result = subprocess.run(
        ["sh", "-c", f'. {shlex.quote(str(profile))}; printf "%s\\n" "$BASH_ENV"'],
        env=_environment(tmp_path, BASH_ENV="/custom/initializer"),
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
    )
    assert result.stdout == "/custom/initializer\n"


@pytest.mark.parametrize("kind,mode", [("profile", 0o600), ("resolver", 0o666)])
def test_reinstall_repairs_managed_file_permissions(tmp_path, kind, mode):
    installer = _module()
    installer._install(tmp_path)
    target = tmp_path / ("etc/profile.d/makato-roots.sh" if kind == "profile" else "usr/local/libexec/makato-plugin-environment.py")
    if kind == "profile":
        target.write_text("# old initializer\n")
    target.chmod(mode)
    assert installer._install(tmp_path) == 1
    assert stat.S_IMODE(target.stat().st_mode) == 0o644
    assert target.stat().st_uid == os.geteuid()
    assert installer._install(tmp_path) == 0


@pytest.mark.skipif(os.geteuid() != 0, reason="foreign ownership reproduction requires root")
def test_reinstall_reclaims_foreign_owned_managed_code_even_when_text_matches(tmp_path):
    installer = _module()
    installer._install(tmp_path)
    resolver = tmp_path / "usr/local/libexec/makato-plugin-environment.py"
    os.chown(resolver, 65534, 65534)
    assert installer._install(tmp_path) == 1
    assert resolver.stat().st_uid == 0
    assert stat.S_IMODE(resolver.stat().st_mode) == 0o644
    assert installer._install(tmp_path) == 0
