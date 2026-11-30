#!/usr/bin/env python3
"""Export OMP plugin roots, or install their Linux system shell initializer.

Reads only the current user's OMP registries. Explicit roots are never replaced;
resolution completes before any shell exports are printed. Requires Python 3.10+.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import stat
import sys
import tempfile
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path

ROOTS = {
    "MAKATO_BUILD_ROOT": ("makato-build", "shared/review_loop.py"),
    "MAKATO_ORCHESTRATE_ROOT": ("makato-orchestrate", "shared/progress-comment.sh"),
}
SHARED = "MAKATO_ORCHESTRATE_SHARED"


def _plugins(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("plugins"), dict):
        raise ValueError(f"invalid plugin registry: {path}")
    return data["plugins"]


def resolve_environment(home: Path, environment: Mapping[str, str]) -> dict[str, str]:
    """Return missing exports atomically; an absent OMP registry is harmless."""
    missing = [name for name in ROOTS if not environment.get(name)]
    result: dict[str, str] = {}
    if missing:
        registry = home / ".omp/plugins/installed_plugins.json"
        installed = _plugins(registry) if registry.exists() else {}
        if any(f"{ROOTS[variable][0]}@makato-suite" in installed for variable in missing):
            enabled = _plugins(registry.with_name("omp-plugins.lock.json"))
            for variable in missing:
                plugin, required = ROOTS[variable]
                config = enabled.get(plugin)
                if not isinstance(config, dict) or config.get("enabled") is not True:
                    raise ValueError(f"{plugin} is not enabled in OMP")
                entries = installed.get(f"{plugin}@makato-suite")
                if not isinstance(entries, list) or not all(isinstance(item, dict) for item in entries):
                    raise ValueError(f"invalid installation entries for {plugin}")
                entries = [item for item in entries if item.get("scope") == "user" and item.get("enabled", True) is True]
                if len(entries) != 1:
                    raise ValueError(f"expected one enabled user installation of {plugin}")
                location = entries[0].get("installPath")
                if not isinstance(location, str) or not Path(location).is_absolute():
                    raise ValueError(f"invalid installation path for {plugin}")
                root = Path(location).resolve(strict=True)
                manifest = json.loads((root / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
                if not isinstance(manifest, dict) or manifest.get("name") != plugin or not (root / required).is_file():
                    raise ValueError(f"installation does not match {plugin}: {root}")
                result[variable] = str(root)
    if not environment.get(SHARED):
        orchestrate = result.get("MAKATO_ORCHESTRATE_ROOT") or environment.get("MAKATO_ORCHESTRATE_ROOT")
        if orchestrate:
            shared = Path(orchestrate) / "shared"
            if not shared.is_dir():
                raise ValueError(f"orchestrate shared directory is missing: {shared}")
            result[SHARED] = str(shared)
    return result


def _install(root: Path) -> int:
    """Install outside plugin caches, preserving unrelated system configuration."""
    profile = root / "etc/profile.d/makato-roots.sh"
    resolver = root / "usr/local/libexec/makato-plugin-environment.py"
    managed = (profile, resolver)
    bashrc = root / "etc/bash.bashrc"
    environment = root / "etc/environment"
    hook = f". {shlex.quote(str(profile))}"
    profile_text = f"""# Installed by makato-oss scripts/plugin-environment.py --install.
if [ -z "${{BASH_ENV:-}}" ]; then
    export BASH_ENV={shlex.quote(str(profile))}
fi
if [ -z "${{MAKATO_BUILD_ROOT:-}}" ] || [ -z "${{MAKATO_ORCHESTRATE_ROOT:-}}" ] || [ -z "${{MAKATO_ORCHESTRATE_SHARED:-}}" ]; then
    if _makato_exports="$(/usr/bin/python3 -I {shlex.quote(str(resolver))})"; then
        eval "$_makato_exports"
    fi
    unset _makato_exports
fi
"""
    paths = (profile, resolver, bashrc, environment)
    existing = {}
    for path in paths:
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
            raise ValueError(f"refusing non-regular or aliased configuration: {path}")
        existing[path] = path.read_text(encoding="utf-8") if path.exists() else ""
    bash_env_values = [line.partition("=")[2] for line in existing[environment].splitlines() if line.partition("=")[0].strip().removeprefix("export ").strip() == "BASH_ENV"]
    for value in bash_env_values:
        if shlex.split(value, comments=True) != [str(profile)]:
            raise ValueError("BASH_ENV is already configured; keep its initializer and source the Makato profile from it")
    updates = {profile: profile_text, resolver: Path(__file__).read_text(encoding="utf-8")}
    if not any(line.strip() == hook for line in existing[bashrc].splitlines()):
        updates[bashrc] = existing[bashrc] + f"\n# Makato plugin environment.\n{hook}\n"
    if not bash_env_values:
        updates[environment] = existing[environment] + f"\nBASH_ENV={json.dumps(str(profile))}\n"
    updates = {
        path: text
        for path, text in updates.items()
        if text != existing[path] or (path in managed and path.exists() and (path.stat().st_uid != os.geteuid() or stat.S_IMODE(path.stat().st_mode) != 0o644))
    }
    backup = root / "var/backups/makato-plugin-environment" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    for path in updates:
        if path.exists():
            backup.mkdir(mode=0o700, parents=True, exist_ok=True)
            destination = backup / path.relative_to(root)
            destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
            destination.chmod(0o600)
    for path, text in updates.items():
        mask = os.umask(0o022)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
        finally:
            os.umask(mask)
        descriptor, temporary = tempfile.mkstemp(dir=path.parent)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(text)
                if path.exists() and path not in managed:
                    metadata = path.stat()
                    os.fchown(handle.fileno(), metadata.st_uid, metadata.st_gid)
                    os.fchmod(handle.fileno(), stat.S_IMODE(metadata.st_mode))
                else:
                    os.fchmod(handle.fileno(), 0o644)
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)
    return len(updates)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install", action="store_true", help="install the Linux system shell initializer (requires root)")
    args = parser.parse_args()
    try:
        if args.install:
            if not sys.platform.startswith("linux") or os.geteuid() != 0:
                raise ValueError("--install requires Linux and root (sudo)")
            changed = _install(Path("/"))
            print(f"Makato plugin environment installed; {changed} files changed. Start a new login session.")
        else:
            for name, value in resolve_environment(Path.home(), os.environ).items():
                print(f"export {name}={shlex.quote(value)}")
    except (OSError, ValueError) as error:
        print(f"makato-roots: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
