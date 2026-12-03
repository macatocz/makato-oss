---
name: visualize-diagram
description: Turn an existing Sagibeast/CMAI architecture diagram (screenshot or image file) into an interactive single-file HTML visualization in the Sagibeast design language, with animated flows, clickable nodes, and detail panels sourced only from provided documentation. Use for visualize diagram, interactive architecture diagram, diagram to HTML, explorable architecture review.
version: "1.0.0"
argument-hint: "[diagram-image-path] [documentation-path ...]"
allowed-tools: Read Write Glob Bash AskUserQuestion
compatibility: "Python 3.10+ with the playwright package and its Chromium for the Step 6 browser check."
metadata:
  Authors: makato contributors
  last_updated: "2026-12-03"
---

# Visualize Diagram

Turn an existing architecture diagram into one standalone `.html` page that a Sagibeast reviewer can
explore: the same nodes, layers and flows, animated connections, and a detail panel per component
written from that component's own documentation. The page follows the Sagibeast dashboard design
language: near-white canvas, white hairline cards on a dotted canvas, one flat indigo accent,
IBM Plex Sans.

## When to Use

- A diagram exists (attached screenshot, PNG, JPG, SVG or exported image) of CMAI architecture, a
  module flow, a deployment model or a contract workflow, and it needs an explorable version for a
  review, onboarding or a spec.
- Documentation describing the components is available (pasted text, markdown, ADR, `design.md`).
  It is optional, but without it every node stays visual-only.

When NOT to use:

- No diagram exists yet. Draw one first; this skill visualizes a diagram and never derives
  architecture from prose alone.
- An editable diagram file (`.excalidraw`, `.drawio`) is wanted. The output is HTML only.
- A product screen is wanted. That is a prototype, not a diagram.

## Quality Rules

These hold at every step:

1. **Panels summarize the documentation.** A panel gives the key points of the component's
   documentation in short lines of your own, not copied passages. Everything it states must come
   from the documentation the user provided: no facts, names, numbers or capabilities the
   documentation does not contain. A visual-only node is always better than an invented panel.
2. **Exhaustive mapping.** Read all provided documentation, not only the caption near the diagram.
   Components are usually described in surrounding prose, lists or separate sections.
3. **Interactive whenever sourced.** A node with sourced content gets a panel, even when the text
   names it slightly differently ("MCP Registry" section → "MCP Registry" node).
4. **Faithful topology.** Keep every node, edge direction, edge label and dashed/solid distinction of
   the source. Simplify layout (alignment, routing), never meaning; merging nodes needs confirmation
   in Step 3.
5. **Sagibeast design language.** Light canvas, no gradients, no emoji, accent only for what is
   interactive, selected or current. State colours only for edges or nodes that denote actual state.
6. **Accessible output.** Nodes work with the keyboard, focus is visible, reduced motion stops the
   flow animation, text meets WCAG AA.

Step 6 verifies every rule in a real browser with Playwright. Rule ids in its report: `R1`–`R6` are
the rules above, `S5` the build requirements of Step 5, `S6` the layout requirements.

## Audit

Emit one JSON object per line to stdout, or to the active workflow's JSONL log when one exists, at
session start, after each workflow step, and at session end (also on halt or cancellation). Allowed
fields: `event`, `status`, `nodes`, `interactive`, `file`, `reason`, `failures`, `warnings`. Never log
documentation text, image content or panel copy.

```jsonl
{"event":"visualize-diagram.start","status":"started"}
{"event":"visualize-diagram.inputs","status":"ok"}
{"event":"visualize-diagram.analysis","status":"confirmed","nodes":9}
{"event":"visualize-diagram.mapping","status":"ok","nodes":9,"interactive":7}
{"event":"visualize-diagram.build","status":"written","file":"cmai-brain-body.html"}
{"event":"visualize-diagram.self_check","status":"passed","failures":0,"warnings":1}
{"event":"visualize-diagram.end","status":"completed","nodes":9,"interactive":7}
```

These are examples, not claimed results.

## Workflow

### Step 1: Collect Inputs

Emit the start entry. Resolve from the arguments and the conversation:

1. **Diagram**: an attached image or a file path. Read it. When none is available, ask for an
   attachment or path and stop until it arrives. Headless (`MAKATO_HEADLESS=1`): halt with
   `MISSING_INPUT: diagram-image`.
2. **Documentation**: pasted text and/or file paths. Read every file completely.
3. **Title and subtitle**: take them from the documentation heading or diagram caption; the user may
   override them.
4. **Output path**: default `./<kebab-case-title>.html`.

Use `AskUserQuestion` with selectable options for choices:

- The image contains several diagrams → which one to visualize (one option per diagram, by caption
  or position).
- No documentation was provided → "Continue visual-only" or "I will provide documentation". State
  that without documentation no node gets a detail panel.
- The output file exists → "Overwrite" or "Write next to it as `<name>-2.html`".

### Step 2: Read the Diagram and the Documentation

Load @references/sagibeast-context.md.

From the image, inventory:

- every **node** with its exact label and any subtitle;
- every **edge**: direction, label text, colour, solid or dashed (dashed = optional, future or
  indirect);
- **layers** and grouping regions with their labels;
- **numbered flow steps**, if present.

Use the Sagibeast context to recognise components (Brain, Body, modules, surfaces, deployment
models) and to keep Czech domain terms verbatim. The context drives naming, grouping and layer tint
only. It is never panel content. When the diagram contradicts a Sagibeast invariant (for example a
direct Brain→Body database link), draw it as the source shows it and list it as an observation in
the report.

### Step 3: Confirm the Analysis

Present: "N nodes across X layers: … . Y connections: … ." Add any proposed layout simplification
(straightened routing, merged duplicates). Ask with `AskUserQuestion`: "Correct, build it" or "Needs
corrections" (the user types the corrections). Apply the corrections and present again until
confirmed. Headless: proceed and list every interpretation as an assumption in the report.

### Step 4: Map Documentation to Nodes

For each node, search the whole documentation by name, synonym and described role. Pick only the
key points and summarize each in one short line:

- **What it does**: main responsibilities, inputs and outputs, interactions.
- **Why it matters**: purpose, guarantees, constraints, value.

Write panel copy in the documentation's language. For Czech sources the headings are "Co dělá" and
"Proč je důležitý". Record each node as interactive (with sourced content) or visual-only (with the
reason: no matching text found).

### Step 5: Build the HTML

Load @references/sagibeast-visual-tokens.md and @references/svg-construction.md. Start from
@templates/visualization.html and fill every `<placeholder>`:

- Keep the template's `:root` tokens, CSS classes, icon symbols, arrow markers and interaction
  script unchanged. Colour SVG elements through the template classes, never through inline hex
  values.
- Lay out nodes on a grid that mirrors the source's reading direction. Size each node to its
  content and wrap or shorten subtitles to fit the box. Never stretch a box to fill space.
- Put a pill background behind every edge label, at the path midpoint, clear of every node box.
- Add one animated dot per edge, in the edge's class, staggering `begin` by 0.4s.
- Add one detail panel per interactive node, with the id `detail-<node-id>`.

Write the file to the output path.

### Step 6: Verify in the Browser

Run @scripts/check_visualization.py. It opens the page in headless Chromium and checks every rule:

| Rule | Checked in the browser |
| ---- | ---------------------- |
| R1 documentation | Panels exist only when documentation is given. A panel number (count, size, percentage, version) absent from the documentation becomes a warning. Whether each line is a faithful summary is your review in item 4 below. |
| R3 interactive when sourced | Visual-only nodes named in the documentation become warnings. |
| R4 topology | Rendered node and edge counts equal the counts confirmed in Step 3. |
| R5 design language | No gradient element, emoji, off-palette colour, inline colour outside `:root`, CTA on a visual-only node, or accent on a non-interactive element. |
| R6 accessibility | Node ARIA attributes, Tab reachability, accent focus outline, Enter/Space open, Escape closes and returns focus, click and close button, WCAG AA contrast of every text, no flow dots under reduced motion. |
| S5 build | No unreplaced placeholder; one flow dot per edge. |
| S6 layout | Node ↔ panel 1:1, no overlapping nodes or edge labels, no edge label over a node, no text outside its box, everything inside the canvas, all marker/`use`/`mpath` references resolve, no console errors. |

1. Save pasted documentation to a temporary file so it can be passed as `--source`.
2. Run:

   ```bash
   python3 <skill-dir>/scripts/check_visualization.py <output.html> --source <doc> [--source <doc> ...] \
     --nodes <confirmed-node-count> --edges <confirmed-edge-count> --screenshots <tmp-dir>
   ```

   Exit 0 passed, 1 rule failures, 2 the check could not run. On exit 2 with `playwright-missing`
   or a missing browser executable, ask with `AskUserQuestion`: "Install Playwright and Chromium"
   (run `python3 -m pip install playwright` and `python3 -m playwright install chromium`, or
   prefix the check with `uv run --no-project --with playwright` when `uv` exists) or "Skip the
   browser check". Skipping leaves the page unverified; say so in the report. Headless: halt with
   `MISSING_INPUT: playwright`.
3. Fix every failure in the HTML and run again until the status is `passed`. After three rounds
   with the same failure, stop and report it as blocking.
4. Review every panel against the documentation: each line must summarize something the
   documentation states. Rewrite or remove any line that adds a fact it does not contain. Resolve
   every warning: correct the node, or keep it and give the reason in the report.
5. Read `overview.png` and `panel.png` and compare them with the source image. Fix missing,
   swapped or misdirected nodes and edges; the script cannot see the source image.

Emit the self-check entry with the final `status` and the `failures` and `warnings` counts.

### Step 7: Report

Tell the user:

1. the file path;
2. the total node count, how many are interactive and how many visual-only;
3. each visual-only node with its reason;
4. the browser check status, with each kept warning and its reason, or that the check was skipped;
5. layout or mapping assumptions and any Sagibeast-invariant observations;
6. that every element has its own `x`/`y` (left/right is `x`, up/down is `y`): name the element that
   looks off and it gets adjusted.

Emit the end entry.
