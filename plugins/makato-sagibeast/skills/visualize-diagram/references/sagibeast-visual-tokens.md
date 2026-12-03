# Sagibeast Visual Tokens for Diagrams

Values come from the Sagibeast dashboard design standard. The template's `:root` already carries
them, so use them through its CSS classes and never retype a hex in SVG markup.

## Palette

| Token | Value | Diagram use |
| ----- | ----- | ----------- |
| `--color-accent` | `#3f4add` | Interactive affordances: CTA text, focus outline, active ring, primary edges |
| `--color-accent-hover` | `#525ce0` | Hover state of links and buttons |
| `--color-accent-2` | `#9095e8` | Secondary edges, flow dots; never text |
| `--color-accent-soft` | `#eaf0ff` | Icon wells of interactive nodes, Brain layer tint, badge background |
| `--color-violet` | `#894ed6` | Body-side edges; never text |
| `--color-violet-soft` | `#f3edfb` | Body layer tint (derived from violet) |
| `--color-canvas` | `#fcfbfc` | Page background |
| `--color-card-bg` | `#ffffff` | Card, node boxes, panels, dotted canvas ground |
| `--color-surface-muted` | `#f6f6f6` | Panel header, neutral layer tint, visual-only icon wells |
| `--color-border` | `#e7e7e7` | Hairlines: card, nodes, panels, edge-label pills |
| `--color-border-input` | `#dedede` | Hovered node hairline, layer dashes, secondary button |
| `--color-text-primary` | `#151515` | Titles, node titles, layer labels, panel text |
| `--color-text-secondary` | `#6f6f6f` | Subtitles, edge labels, descriptions; on white only (below AA on tints) |
| `--color-text-tertiary` | `#8f8f8f` | Decorative only: bullets, optional edges |
| `--color-error` | `#d02c2a` | Only edges whose source meaning is failure or rejection |

Indigo and violet are the only hues besides the error red. No gradients, no hard shadows, no
coloured edge stripes, no emoji. The Step 6 check fails any colour outside this table.

## Role Mapping

| Diagram element | Class |
| --------------- | ----- |
| Brain / orchestration layer | `layer layer-brain` |
| Body / customer-data layer | `layer layer-body` |
| Any other layer (external services, clients, infra) | `layer layer-neutral` |
| Main request or control flow | `edge edge-primary` |
| Supporting or return flow | `edge edge-secondary` |
| Flow into or inside the Body | `edge edge-body` |
| Dashed, optional or future flow | `edge edge-optional` |
| Failure / rejection flow (only when the source says so) | `edge edge-error` |

The arrow marker and dot colour follow the edge class (`arrow-primary`, `dot-primary`, and so on).

## Typography

- IBM Plex Sans for everything people read. IBM Plex Mono only for identifiers and code in panels.
- Page title 24px/32px weight 600, tracking -0.01em. Description 14px.
- Node title 14px weight 600. Node subtitle 12px. CTA 12px weight 500.
- Edge and layer labels 12px weight 500. Panel title 16px weight 500. Panel body 14px, line height 1.6.

## Shapes and Depth

- Card `radius-xl` 12px. Nodes, panels and the dotted canvas `radius-card` 8px. Icon wells and
  buttons `radius-sm` 6px. Pills (badge, edge label) fully rounded.
- Surfaces separate by a 1px hairline and `shadow-sm` (`0 1px 2px 0 rgba(21,21,21,0.06)`). No hover
  lift: hover darkens the hairline.

## Copy

| Element | English | Czech |
| ------- | ------- | ----- |
| Node CTA | Show details ↓ | Zobrazit detail ↓ |
| Panel columns | What it does / Why it matters | Co dělá / Proč je důležitý |
| Close button label | Close details | Zavřít detail |
| Header hint | Select a component to see its details | Vyberte komponentu pro zobrazení detailu |
| Source link | Open source | Otevřít zdroj |
