"""Browser-free rules of check_visualization.py; the Playwright path is exercised by running the script."""

from __future__ import annotations

import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location("check_visualization", Path(__file__).parents[1] / "scripts" / "check_visualization.py")
assert _SPEC and _SPEC.loader
check = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(check)


def test_contrast_ratio_matches_wcag_reference_values():
    assert round(check.contrast_ratio("#000000", "#ffffff"), 1) == 21.0
    assert check.contrast_ratio("#6f6f6f", "#ffffff") >= 4.5
    assert check.contrast_ratio("#6f6f6f", "#eaf0ff") < 4.5


def test_numbers_flag_invented_figures_but_not_rewording():
    source = check.numbers("Zpracuje až 1,5 milionu stran za 24 hodin na 4 GPU.")
    assert check.numbers("Denně 1.5 milionu stran na 4 GPU") <= source
    assert check.numbers("Škáluje na 16 GPU s dostupností 99,9 %") - source == {"16", "99.9"}


def test_static_findings_ignore_comments_and_root_tokens():
    template = (Path(__file__).parents[1] / "templates" / "visualization.html").read_text(encoding="utf-8")
    rules = {rule for rule, _ in check.static_findings(template)}
    assert rules == {"S5-build"}  # only the unfilled placeholders, no colour or gradient findings
    broken = template.replace("<svg-content>", '<linearGradient id="g"/><rect style="fill: #ff0000"/>')
    details = [detail for _, detail in check.static_findings(broken)]
    assert any("gradient" in d for d in details) and any("colour outside" in d for d in details)


def test_overlap_and_containment_use_tolerance():
    assert not check.overlaps([0, 0, 10, 10], [10, 0, 10, 10])
    assert check.overlaps([0, 0, 10, 10], [5, 5, 10, 10])
    assert check.inside([0.5, 0.5, 10, 10], [0, 0, 10, 10])
    assert not check.inside([0, 0, 12, 10], [0, 0, 10, 10])
