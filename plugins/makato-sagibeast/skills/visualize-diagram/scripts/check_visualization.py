#!/usr/bin/env python3
"""Verify a visualize-diagram HTML page against the skill's rules in a real Chromium via Playwright.

Prints one JSON report to stdout. Exit codes: 0 passed (warnings may remain), 1 rule failures,
2 the check could not run (Playwright or Chromium missing, file unreadable).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PALETTE = {
    "#3f4add", "#525ce0", "#9095e8", "#eaf0ff", "#894ed6", "#f3edfb", "#fcfbfc", "#ffffff",
    "#f6f6f6", "#e7e7e7", "#dedede", "#151515", "#6f6f6f", "#8f8f8f", "#d02c2a",
}  # fmt: skip
ACCENT = "#3f4add"
PLACEHOLDER = re.compile(r"<(?:lang|page-title|section-badge|description|source-url|source-label|hint|svg-height|svg-aria-label|svg-content|detail-panels)>")
COMMENT = re.compile(r"<!--.*?-->", re.S)
ROOT_BLOCK = re.compile(r":root\s*\{[^}]*\}")
INLINE_COLOR = re.compile(r"(?:fill|stroke|color|background(?:-color)?|stop-color)\s*[:=]\s*[\"']?\s*(?:#[0-9a-fA-F]{3,8}\b|rgba?\()", re.I)
GRADIENT = re.compile(r"<(?:linearGradient|radialGradient)\b")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
TOLERANCE = 1.0

INSPECT_JS = r"""
() => {
  const svg = document.getElementById('flow-svg');
  const rect = (el) => { const r = el.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; };
  const hex = (value) => {
    const m = value && value.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(',').map((s) => parseFloat(s));
    if (p.length === 4 && p[3] === 0) return null;
    return '#' + p.slice(0, 3).map((n) => Math.round(n).toString(16).padStart(2, '0')).join('');
  };
  const describe = (el) => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.getAttribute('class') ? '.' + el.getAttribute('class').trim().split(/\s+/).join('.') : '');
  const nodes = [...svg.querySelectorAll('rect.node-box')].map((box) => {
    const g = box.parentElement;
    return {
      id: g.dataset.node || null,
      interactive: g.classList.contains('svg-node'),
      title: (g.querySelector('.node-title') || {}).textContent || '',
      tabindex: g.getAttribute('tabindex'), role: g.getAttribute('role'), ariaLabel: g.getAttribute('aria-label'),
      ariaControls: g.getAttribute('aria-controls'), ariaExpanded: g.getAttribute('aria-expanded'),
      hasCta: !!g.querySelector('.node-cta'),
      box: rect(box),
      texts: [...g.querySelectorAll('text')].map((t) => ({ text: t.textContent, box: rect(t) })),
    };
  });
  const panels = [...document.querySelectorAll('section.detail-panel')].map((p) => ({
    id: p.id, title: (p.querySelector('.detail-title') || {}).textContent || '',
    items: [...p.querySelectorAll('li')].map((li) => li.textContent.trim()),
  }));
  const labels = [...svg.querySelectorAll('.edge-tag')].map((g) => ({
    text: (g.querySelector('.edge-label') || {}).textContent || '',
    bg: rect(g.querySelector('.edge-label-bg')), textBox: rect(g.querySelector('.edge-label')),
  }));
  const missingRefs = [];
  svg.querySelectorAll('*').forEach((el) => {
    ['marker-start', 'marker-end'].forEach((a) => {
      const m = (el.getAttribute(a) || '').match(/url\(#([^)]+)\)/);
      if (m && !document.getElementById(m[1])) missingRefs.push(a + ' → #' + m[1]);
    });
    const href = el.getAttribute('href') || el.getAttribute('xlink:href');
    if ((el.tagName === 'use' || el.tagName === 'mpath') && href && !document.getElementById(href.slice(1))) missingRefs.push(el.tagName + ' → ' + href);
  });
  const colors = []; const accentMisuse = []; const contrast = [];
  const allowedAccent = '.svg-node, .edge-primary, .dot-primary, .edge-tag-primary, .badge, .active-ring, a, button, marker';
  const record = (el, prop, value) => {
    const h = hex(value);
    if (!h) return;
    colors.push({ el: describe(el), prop, value: h });
    if (h === '#3f4add' && !el.closest(allowedAccent)) accentMisuse.push(describe(el) + ' ' + prop);
  };
  const bgOf = (el) => {
    for (let a = el; a && a.nodeType === 1; a = a.parentElement) {
      const h = hex(getComputedStyle(a).backgroundColor);
      if (h) return h;
    }
    return '#ffffff';
  };
  const svgTextBg = (t) => {
    const pick = (sel, scope) => scope && scope.querySelector(sel) ? hex(getComputedStyle(scope.querySelector(sel)).fill) : null;
    if (t.classList.contains('layer-label')) return pick('.layer-box', t.closest('.layer'));
    if (t.classList.contains('edge-label')) return pick('.edge-label-bg', t.closest('.edge-tag'));
    if (t.closest('.step-badge')) return pick('circle', t.closest('.step-badge'));
    const g = t.parentElement;
    if (g && g.querySelector(':scope > rect.node-box')) return pick(':scope > rect.node-box', g);
    return bgOf(svg);
  };
  document.querySelectorAll('body *').forEach((el) => {
    if (el.closest('script, style, defs')) return;
    const cs = getComputedStyle(el);
    const ownText = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
    if (el instanceof SVGElement) {
      if (!['rect', 'circle', 'ellipse', 'path', 'line', 'polyline', 'polygon', 'text', 'use'].includes(el.tagName)) return;
      if (cs.fill !== 'none' && el.tagName !== 'line') record(el, 'fill', cs.fill);
      if (cs.stroke !== 'none') record(el, 'stroke', cs.stroke);
      if (el.tagName === 'text') contrast.push({ text: el.textContent.slice(0, 40), fg: hex(cs.fill), bg: svgTextBg(el), size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight, 10) });
    } else {
      record(el, 'background-color', cs.backgroundColor);
      if (ownText) {
        record(el, 'color', cs.color);
        contrast.push({ text: el.textContent.trim().slice(0, 40), fg: hex(cs.color), bg: bgOf(el), size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight, 10) });
      }
    }
  });
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const emoji = new Set();
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    if (n.parentElement.closest('script, style')) continue;
    (n.textContent.match(/\p{Extended_Pictographic}/gu) || []).forEach((c) => emoji.add(c));
  }
  return {
    nodes, panels, labels, missingRefs, colors, accentMisuse, contrast, emoji: [...emoji],
    svgBox: rect(svg), edges: svg.querySelectorAll('path.edge').length, dots: svg.querySelectorAll('.flow-dot').length,
    fontLoaded: document.fonts.check('14px "IBM Plex Sans"'),
  };
}
"""

STATE_JS = r"""
(id) => {
  const node = document.querySelector('.svg-node[data-node="' + id + '"]');
  const panel = document.getElementById('detail-' + id);
  const box = node.querySelector('.node-box');
  return {
    open: !!panel && panel.classList.contains('is-open') && panel.getBoundingClientRect().height > 0,
    expanded: node.getAttribute('aria-expanded'), ring: !!document.querySelector('.active-ring'),
    focused: document.activeElement === node,
    stroke: getComputedStyle(box).stroke, strokeWidth: getComputedStyle(box).strokeWidth,
  };
}
"""


def relative_luminance(color: str) -> float:
    channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(foreground: str, background: str) -> float:
    light, dark = sorted((relative_luminance(foreground), relative_luminance(background)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def numbers(text: str) -> set[str]:
    """Numbers in the text; decimal comma and point compare equal ("1,5" == "1.5")."""
    return {n.replace(",", ".") for n in NUMBER.findall(text)}


def static_findings(html: str) -> list[tuple[str, str]]:
    body = COMMENT.sub("", html)
    findings = [("S5-build", f"unreplaced placeholder {m}") for m in sorted(set(PLACEHOLDER.findall(body)))]
    findings += [("R5-design", f"gradient element {m}") for m in GRADIENT.findall(body)]
    findings += [("R5-design", f"colour outside :root tokens: {m}") for m in INLINE_COLOR.findall(ROOT_BLOCK.sub("", body, count=1))]
    return findings


def overlaps(a: list[float], b: list[float]) -> bool:
    return a[0] + TOLERANCE < b[0] + b[2] and b[0] + TOLERANCE < a[0] + a[2] and a[1] + TOLERANCE < b[1] + b[3] and b[1] + TOLERANCE < a[1] + a[3]


def inside(inner: list[float], outer: list[float]) -> bool:
    return inner[0] >= outer[0] - TOLERANCE and inner[1] >= outer[1] - TOLERANCE and inner[0] + inner[2] <= outer[0] + outer[2] + TOLERANCE and inner[1] + inner[3] <= outer[1] + outer[3] + TOLERANCE


def evaluate(data: dict[str, Any], sources: str | None, expected_nodes: int | None, expected_edges: int | None) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    fail: list[tuple[str, str]] = []
    warn: list[tuple[str, str]] = []
    nodes, panels = data["nodes"], data["panels"]
    interactive = [n for n in nodes if n["interactive"]]

    if panels and sources is None:
        fail.append(("R1-documentation", "detail panels exist but no --source documentation was given"))
    if sources is not None:
        source_numbers = numbers(sources)
        for panel in panels:
            for item in panel["items"]:
                if invented := sorted(numbers(item) - source_numbers):
                    warn.append(("R1-documentation", f"{panel['id']}: '{item[:60]}' has numbers not in the documentation: {invented}"))
        for node in nodes:
            if not node["interactive"] and node["title"].strip() and node["title"].casefold() in sources.casefold():
                warn.append(("R3-interactive-when-sourced", f"visual-only node '{node['title']}' is named in the documentation"))

    if expected_nodes is not None and len(nodes) != expected_nodes:
        fail.append(("R4-topology", f"{len(nodes)} nodes rendered, {expected_nodes} confirmed"))
    if expected_edges is not None and data["edges"] != expected_edges:
        fail.append(("R4-topology", f"{data['edges']} edges rendered, {expected_edges} confirmed"))

    fail += [("R5-design", f"emoji {c}") for c in data["emoji"]]
    fail += [("R5-design", f"accent outside interactive/selected element: {e}") for e in data["accentMisuse"]]
    fail += [("R5-design", f"off-palette colour {c['value']} on {c['el']} {c['prop']}") for c in data["colors"] if c["value"] not in PALETTE]
    fail += [("R5-design", f"visual-only node '{n['title']}' has a CTA") for n in nodes if not n["interactive"] and n["hasCta"]]

    for n in interactive:
        nid = n["id"]
        if n["tabindex"] != "0" or n["role"] != "button" or not n["ariaLabel"] or n["ariaControls"] != f"detail-{nid}" or n["ariaExpanded"] != "false":
            fail.append(("R6-accessibility", f"node '{nid}' lacks tabindex=0, role=button, aria-label, aria-controls=detail-{nid} or aria-expanded=false"))
    for c in data["contrast"]:
        if not c["fg"] or not c["bg"]:
            continue
        large = c["size"] >= 24 or (c["size"] >= 18.66 and c["weight"] >= 700)
        ratio = contrast_ratio(c["fg"], c["bg"])
        if ratio < (3.0 if large else 4.5):
            fail.append(("R6-accessibility", f"contrast {ratio:.2f} for '{c['text']}' ({c['fg']} on {c['bg']})"))
    if data["dots"] != data["edges"]:
        fail.append(("S5-build", f"{data['dots']} flow dots for {data['edges']} edges"))

    panel_ids = {p["id"] for p in panels}
    node_ids = {f"detail-{n['id']}" for n in interactive}
    fail += [("S6-layout", f"interactive node without panel: {i}") for i in sorted(node_ids - panel_ids)]
    fail += [("S6-layout", f"panel without interactive node: {i}") for i in sorted(panel_ids - node_ids)]
    fail += [("S6-layout", f"broken reference {r}") for r in data["missingRefs"]]
    for i, a in enumerate(nodes):
        fail += [("S6-layout", f"nodes overlap: '{a['title']}' and '{b['title']}'") for b in nodes[i + 1 :] if overlaps(a["box"], b["box"])]
        fail += [("S6-layout", f"text overflows node '{a['title']}': '{t['text'][:40]}'") for t in a["texts"] if not inside(t["box"], a["box"])]
        if not inside(a["box"], data["svgBox"]):
            fail.append(("S6-layout", f"node '{a['title']}' outside the canvas"))
    for i, label in enumerate(data["labels"]):
        fail += [("S6-layout", f"edge label '{label['text']}' covers node '{n['title']}'") for n in nodes if overlaps(label["bg"], n["box"]) or overlaps(label["textBox"], n["box"])]
        fail += [("S6-layout", f"edge labels overlap: '{label['text']}' and '{o['text']}'") for o in data["labels"][i + 1 :] if overlaps(label["bg"], o["bg"])]
        if not inside(label["textBox"], label["bg"]):
            fail.append(("S6-layout", f"edge label text exceeds its pill: '{label['text']}'"))
        if not inside(label["bg"], data["svgBox"]):
            fail.append(("S6-layout", f"edge label '{label['text']}' outside the canvas"))
    if not data["fontLoaded"]:
        warn.append(("S6-layout", "IBM Plex Sans did not load (offline?); text was measured with the fallback font"))
    return fail, warn


def click_blocker(page: Any, selector: str) -> str | None:
    """Click like a user; return why the click could not happen (covered, hidden, missing) or None."""
    from playwright.sync_api import Error as PlaywrightError  # type: ignore[import]  # optional, not in the repo venv

    try:
        page.click(selector, timeout=2000)
    except PlaywrightError as exc:
        return exc.message.splitlines()[0]
    page.wait_for_timeout(400)
    return None


def interact(page: Any, ids: list[str]) -> list[tuple[str, str]]:
    fail: list[tuple[str, str]] = []
    if not ids:
        return fail
    for _ in range(40):
        page.keyboard.press("Tab")
        if page.evaluate("() => !!document.activeElement.dataset.node"):
            break
    first = page.evaluate("() => document.activeElement.dataset.node || null")
    if first is None:
        return [("R6-accessibility", "no interactive node is reachable with Tab")]
    page.wait_for_timeout(200)  # the node hairline transitions its colour over 120ms
    focus = page.evaluate(STATE_JS, first)
    if focus["strokeWidth"] != "2px" or focus["stroke"] != "rgb(63, 74, 221)":
        fail.append(("R6-accessibility", f"no visible accent focus outline on node '{first}' (stroke {focus['stroke']}, width {focus['strokeWidth']})"))
    for nid in ids:
        page.evaluate("(id) => document.querySelector('.svg-node[data-node=\"' + id + '\"]').focus()", nid)
        page.keyboard.press("Enter" if nid != first else " ")
        page.wait_for_timeout(400)
        state = page.evaluate(STATE_JS, nid)
        if not (state["open"] and state["expanded"] == "true" and state["ring"]):
            fail.append(("R6-accessibility", f"keyboard does not open the panel of '{nid}'"))
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        state = page.evaluate(STATE_JS, nid)
        if state["open"] or state["expanded"] != "false" or not state["focused"]:
            fail.append(("R6-accessibility", f"Escape does not close '{nid}' and return focus"))
        blocker = click_blocker(page, f'.svg-node[data-node="{nid}"]')
        if blocker or not page.evaluate(STATE_JS, nid)["open"]:
            fail.append(("R6-accessibility", f"click does not open the panel of '{nid}'{': ' + blocker if blocker else ''}"))
            continue
        blocker = click_blocker(page, f"#detail-{nid} .detail-close")
        if blocker or page.evaluate(STATE_JS, nid)["open"]:
            fail.append(("R6-accessibility", f"close button does not close '{nid}'{': ' + blocker if blocker else ''}"))
    return fail


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("--source", type=Path, action="append", default=[], help="documentation file the panels were written from (repeatable)")
    parser.add_argument("--nodes", type=int, help="node count confirmed in Step 3")
    parser.add_argument("--edges", type=int, help="edge count confirmed in Step 3")
    parser.add_argument("--screenshots", type=Path, help="directory for overview.png and panel.png")
    args = parser.parse_args()

    try:
        from playwright.sync_api import Error as PlaywrightError  # type: ignore[import]  # optional, not in the repo venv
        from playwright.sync_api import sync_playwright  # type: ignore[import]
    except ImportError:
        print(json.dumps({"status": "error", "reason": "playwright-missing"}))
        return 2
    try:
        html = args.html.read_text(encoding="utf-8")
        sources = "\n".join(p.read_text(encoding="utf-8") for p in args.source) if args.source else None
    except OSError as exc:
        print(json.dumps({"status": "error", "reason": f"unreadable-input: {exc.filename}"}))
        return 2

    fail = static_findings(html)
    errors: list[str] = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            # Offline font fetch failures are reported once as a font warning, not as page errors.
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" and "fonts.g" not in msg.location.get("url", "") else None)
            page.goto(args.html.resolve().as_uri())
            page.evaluate("() => Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 5000))])")
            data = page.evaluate(INSPECT_JS)
            rule_fail, warn = evaluate(data, sources, args.nodes, args.edges)
            fail += rule_fail
            if args.screenshots:
                args.screenshots.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(args.screenshots / "overview.png"), full_page=True)
            panel_ids = {p["id"] for p in data["panels"]}
            ids = [n["id"] for n in data["nodes"] if n["interactive"] and f"detail-{n['id']}" in panel_ids]
            fail += interact(page, ids)
            if args.screenshots and ids and click_blocker(page, f'.svg-node[data-node="{ids[0]}"]') is None:
                page.screenshot(path=str(args.screenshots / "panel.png"), full_page=True)
            reduced = browser.new_page(reduced_motion="reduce")
            reduced.goto(args.html.resolve().as_uri())
            if reduced.evaluate("() => document.querySelectorAll('.flow-dot').length"):
                fail.append(("R6-accessibility", "flow dots keep moving under prefers-reduced-motion"))
            browser.close()
    except PlaywrightError as exc:
        print(json.dumps({"status": "error", "reason": f"browser: {exc.message.splitlines()[0]}"}))
        return 2
    fail += [("S6-layout", f"console error: {e[:120]}") for e in errors]

    report = {
        "status": "failed" if fail else "passed",
        "failures": [{"rule": r, "detail": d} for r, d in fail],
        "warnings": [{"rule": r, "detail": d} for r, d in warn],
        "inventory": {
            "nodes": [{"title": n["title"], "interactive": n["interactive"]} for n in data["nodes"]],
            "edges": data["edges"],
            "edge_labels": [label["text"] for label in data["labels"]],
        },
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
