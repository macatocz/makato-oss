"""OMP marketplace installs must keep within-plugin symlinks inside the installed plugin."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

PLUGINS = Path(__file__).resolve().parents[1] / "plugins"
LINKED = sorted(p for p in PLUGINS.iterdir() if any(f.is_symlink() for f in p.rglob("*")))
# OMP copies a marketplace plugin into its cache with fs.cp and no verbatimSymlinks.
OMP_COPY = "require('fs').cpSync(process.argv[1], process.argv[2], {recursive: true})"
LOAD_EXTENSION = "(await import(process.argv[1])).default()"


@pytest.mark.skipif(shutil.which("node") is None, reason="node evaluates the OMP extension module")
@pytest.mark.parametrize("plugin", LINKED, ids=lambda p: p.name)
def test_omp_install_restores_relative_plugin_symlinks(plugin: Path, tmp_path: Path) -> None:
    source = tmp_path / "marketplace" / plugin.name
    shutil.copytree(plugin, source, symlinks=True)
    installed = tmp_path / f"makato-suite___{plugin.name}___0.0.0"
    subprocess.run(["node", "-e", OMP_COPY, source, installed], check=True)
    links = [link.relative_to(plugin) for link in plugin.rglob("*") if link.is_symlink()]
    assert all(os.path.isabs(os.readlink(installed / link)) for link in links)

    manifest = installed / "package.json"
    assert manifest.is_file(), f"{plugin.name} ships symlinks; add package.json + omp/repair-symlinks.mjs"
    for entry in json.loads(manifest.read_text(encoding="utf-8"))["omp"]["extensions"]:
        subprocess.run(["node", "--input-type=module", "-e", LOAD_EXTENSION, installed / entry], check=True)
    shutil.rmtree(source)

    for link in links:
        assert os.readlink(installed / link) == os.readlink(plugin / link)
        assert (installed / link).exists()
