# SVG Construction

Coordinates are in viewBox units. Use a viewBox width of 1120; the height follows the content plus
24 units of padding. `(x, y)` is the top-left corner of a box, `w`/`h` its size.

## Paint Order

Layers → edges → flow dots → nodes → edge labels → step badges. Later elements paint on top.

## Layer

```svg
<g class="layer layer-brain">
  <rect class="layer-box" x="X" y="Y" width="W" height="H" rx="12"/>
  <text class="layer-label" x="X+16" y="Y+22">Brain</text>
</g>
```

Nodes inside a layer start 36 units below its top edge and keep 16 units from its sides.

## Node

`L` is the number of subtitle lines (0–3). Height: visual-only `h = 56 + 16·L` (48 when `L = 0`);
interactive `h = 84 + 16·L`. Standard width 168–232; a hero node is at most 320. Keep 32 or more
units between nodes in a row and 48 or more between rows that carry edge labels.

Interactive node (has a detail panel):

```svg
<g class="svg-node" data-node="ID" tabindex="0" role="button" aria-expanded="false"
   aria-controls="detail-ID" aria-label="TITLE: Show details">
  <rect class="node-box" x="X" y="Y" width="W" height="H" rx="8"/>
  <rect class="icon-well" x="X+12" y="Y+12" width="24" height="24" rx="6"/>
  <use class="icon" href="#i-server" x="X+16" y="Y+16" width="16" height="16"/>
  <text class="node-title" x="X+44" y="Y+29">TITLE</text>
  <text class="node-sub" x="X+12" y="Y+56">Subtitle line 1</text>
  <line class="node-sep" x1="X+12" y1="Y+H-28" x2="X+W-12" y2="Y+H-28"/>
  <text class="node-cta" x="X+12" y="Y+H-11">Show details ↓</text>
</g>
```

A visual-only node is the same `<g>` with no `class="svg-node"`, `data-node`, `tabindex`, `role`,
`aria-*`, separator or CTA. Its well uses `class="icon-well is-static"`. Each additional subtitle
line is another `node-sub` text 16 units lower.

Icons available in `<defs>`: `i-user`, `i-server`, `i-database`, `i-file`, `i-cloud`, `i-shield`,
`i-cpu` (model / AI / Brain), `i-link` (API / integration). Pick by meaning; omit the well and icon
when none fits, and then start the title at `X+12`.

## Text Fitting

Estimate widths: node title ≈ 8.0 per character, 12px text ≈ 6.6 per character. A title fits when
`44 + 8.0·chars + 12 ≤ W`; a subtitle line fits when `24 + 6.6·chars ≤ W`. Wrap subtitles at word
boundaries. Past 3 lines, shorten the wording and keep the full text for the panel only when it is
sourced.

## Edge

```svg
<path id="e-FROM-TO" class="edge edge-primary" d="M x0 y0 C x1 y1, x2 y2, x3 y3"
      marker-end="url(#arrow-primary)"/>
```

- Start and end on box borders, centred on the facing side. Straight segments for aligned boxes;
  cubic curves otherwise. Dashed source edges use `edge-optional` and `#arrow-optional`.
- Bidirectional flows are one path with `marker-start="url(#arrow-…-start)"` and `marker-end`.

## Edge Label

```svg
<g class="edge-tag edge-tag-primary">
  <rect class="edge-label-bg" x="MX-LW/2" y="MY-10" width="LW" height="20" rx="10"/>
  <circle class="edge-label-dot" cx="MX-LW/2+10" cy="MY" r="3"/>
  <text class="edge-label" x="MX-LW/2+18" y="MY+4">Label</text>
</g>
```

- `LW = 26 + 6.6·chars`. `(MX, MY)` is the path midpoint. For a cubic curve, take
  `B(0.5) = (P0 + 3·P1 + 3·P2 + P3) / 8`, not the midpoint of the endpoints.
- Expand every node box by 6 units. When the label box intersects one, move the label along the
  path (`t = 0.35` or `0.65`) or 12 units perpendicular to it, then check again.

## Step Badge

```svg
<g class="step-badge"><circle cx="CX" cy="CY" r="9"/><text x="CX" y="CY+4">1</text></g>
```

## Flow Dot

One per edge, same suffix as the edge class, `begin` staggered by 0.4s across edges:

```svg
<circle class="flow-dot dot-primary" r="3">
  <animateMotion dur="2.4s" repeatCount="indefinite" begin="0s"><mpath href="#e-FROM-TO"/></animateMotion>
  <animate attributeName="opacity" values="0;1;1;0" dur="2.4s" repeatCount="indefinite" begin="0s"/>
</circle>
```

The template script removes flow dots when the reader prefers reduced motion.
