---
name: ui-design-brain
description: Look up interaction, accessibility, and layout patterns for a chosen UI component from the 60+ component catalog. Use for component-pattern questions or missing pattern guidance during implementation; read only relevant entries. Not a general frontend, branding, Penpot, or browser-verification workflow.
license: Complete terms in LICENSE.txt
version: "1.1.0"
---

# UI Design Brain

## Target-stack adaptation (makato-ux)

Output must respect the target repository's existing stack — never introduce a new
framework or utility-CSS system the project does not already use. Discover the stack
before generating and match it. For the sagibeast target that means CSS custom
properties (design tokens) only: no Tailwind, no shadcn/ui, and no edits to
CI-locked token files.

## Audit Emission (MANDATORY)

This skill runs inside the makato-ux plugin, which requires JSONL audit entries at every
major boundary. Emit to the JSONL audit stream (stdout or the active session log file);
these are not written to the project source tree:

- **Session start**: `{"event":"skill_start","skill":"ui-design-brain","step":0}`
- **After each major step**: `{"event":"step_complete","skill":"ui-design-brain","step":<n>}`
- **Session end**: `{"event":"skill_end","skill":"ui-design-brain","outcome":"complete|halted"}`

This skill provides a curated knowledge base of 60+ UI component patterns sourced from [component.gallery](https://component.gallery) and enriched with best practices, layout guidance, and usage rules. It replaces generic guessing with real design-system knowledge when generating interfaces.

Consult this catalog when the chosen component's behavior or pattern needs guidance.
Use the [contents](components.md#contents) to locate its name or alias, then read only that
entry and directly relevant companion entries. Do not load the full catalog before every UI edit.

## When to Use This Skill

Apply when selecting or specifying patterns for components such as:

- Forms, inputs, data tables, and navigation
- Modals, drawers, popovers, and other overlays
- Feedback, loading, empty, and error states

Use `frontend-design` for the overall production-UI implementation, `penpot-uiux-design`
for Penpot files, and `webapp-testing` for runtime verification. An existing component
implementation with adequate guidance does not need another catalog lookup.

## Design Philosophy

The target's approved design system and direction take precedence over catalog style advice.
Preserve its identity; the principles below guide choices the project has left open.

### Core Principles

1. **Restraint over decoration.** Fewer elements, highly refined. White space is a feature.
2. **Typography carries hierarchy.** Pair a distinctive display font with a clean body font. Maximize weight contrast between headings and labels.
3. **One strong color moment.** Neutral palette first (warm off-whites, near-blacks, muted mid-tones). Introduce one confident accent. If it could appear on a poster or book cover, it's probably timeless.
4. **Spacing is structure.** Use an 8 px grid. Tighter gaps group related elements; generous gaps let hero content breathe.
5. **Accessibility is non-negotiable.** WCAG AA contrast minimums. Focus indicators. Semantic HTML. Keyboard navigation.
6. **No generic AI aesthetics.** Avoid: purple-on-white gradients, Inter/Roboto defaults, evenly-spaced card grids, and cookie-cutter layouts. Every interface should feel designed for its specific context.

### Quality Bar

The output should match what you'd expect from a senior product designer at a top SaaS company:
- Clean visual rhythm with intentional asymmetry
- Obvious interactive affordances (hover, focus, active states)
- Graceful edge cases (empty states, loading, error)
- Responsive without breakpoint artifacts

## Workflow

### Step 1 — Identify Components

Identify the component whose pattern is unresolved. Find its name/alias in the
[contents](components.md#contents), then read that component's section rather than the whole file.

Common mappings:
- "navigation" → Header, Navigation, Breadcrumbs, Tabs
- "form" → Form, Text input, Select, Checkbox, Radio button, Button
- "data display" → Table, Card, List, Badge, Avatar
- "feedback" → Alert, Toast, Modal, Spinner, Progress bar, Empty state
- "input" → Text input, Textarea, Select, Combobox, Datepicker, File upload, Slider
- "overlay" → Modal, Drawer, Popover, Tooltip, Dropdown menu

### Step 2 — Apply Best Practices

For each component in the interface, follow its best practices from the reference. Key rules that apply broadly:

**Layout**
- Single-column forms — faster to scan
- Consistent vertical lanes in repeated rows (lists, tables)
- Fixed-width slots for icons and actions, even when empty
- Cards: media → title → meta → action hierarchy

**Interaction**
- Buttons: verb-first labels ("Save changes", not "Submit"), one primary per section
- Modals: always provide X, Cancel, and Escape; trap focus; return focus on close
- Toasts: auto-dismiss 4–6 s, allow manual dismiss, stack newest on top
- Toggles: immediate effect only — use checkboxes in forms that require Save

**Typography & Spacing**
- Strict heading hierarchy (h1 → h2 → h3), one h1 per page
- Minimum 44 px touch targets on mobile
- Labels above inputs (vertical forms) or beside (horizontal)
- Placeholder text as format hint, never as label replacement

**States**
- Empty states: illustration + helpful headline + primary CTA
- Loading: skeleton screens > spinners (show after 300 ms delay)
- Validation: inline on blur, not on every keystroke
- Disabled elements: visually distinct but still readable

### Step 3 — Respect or Choose a Design Direction

Reuse the existing direction. Only choose a style when the user requested one or new creative
direction is in scope; use `impeccable-frontend-design` for missing direction and brand discovery
only for unresolved decisions. The following remain distinct options, not automatic defaults:

For a pattern-only question, report the selected pattern and its relevant interaction,
accessibility, and layout rules, then stop; no brand interview or code generation is needed.
Continue to code only when implementation is part of the task.

#### Modern SaaS

- Neutral palette, one strong accent
- 8 px grid, generous white space
- Clean, professional, spacious

#### Apple-level Minimal

- Near-monochrome, warm grays
- Large type hierarchy, tight tracking on display text
- Abundant white space, micro-interactions (150–250 ms ease-out)

#### Enterprise / Corporate

- Information-dense, well-defined regions
- Compact spacing scale (4/8/12/16/24 px)
- Robust form handling, fully keyboard-navigable

#### Creative / Portfolio

- Bold, expressive, strong visual personality
- Asymmetric layouts, dramatic scale contrast
- Editorial typography, vivid accent colors

#### Data Dashboard

- Data-dense, optimised for scannability
- Consistent vertical alignment across rows
- Clear metric hierarchy: KPI → trend → detail

### Step 4 — Generate Code

Write production-ready code following these rules:

```text
Stack:       Match the repository's existing framework and CSS system
Spacing:     Existing spacing tokens/scale; no new utility system
Colors:      Existing semantic color tokens and approved palette
Typography:  Existing type tokens and font-loading conventions
States:      Applicable hover, focus, active, disabled, and async states
Responsive:  Affected supported layouts and breakpoint boundaries
Accessibility: Semantic HTML, ARIA where needed, keyboard/focus management, WCAG AA contrast
```

For code changes, verify the affected UI in the running app, including keyboard, visible
focus, and contrast. Use `webapp-testing` or the repository's required browser checks;
report missing runtime evidence rather than treating pattern guidance as verification.

## Component Quick Reference

The quick reference can identify the needed entry; load that entry's details only when needed.

| Component | When to use | Key rule |
|-----------|------------|----------|
| **Button** | Trigger actions | Verb-first labels; one primary per section |
| **Card** | Represent an entity | Media → title → meta → action; shadow OR border, not both |
| **Modal** | Focused attention | Trap focus; X + Cancel + Escape to close |
| **Navigation** | Page/section links | 5–7 items max; clear active state |
| **Table** | Structured data | Sticky header; right-align numbers; sortable columns |
| **Tabs** | Switch panels | 2–7 tabs; active indicator; accordion on mobile |
| **Form** | Collect input | Single column; labels above; inline validation on blur |
| **Toast** | Brief confirmation | Auto-dismiss 4–6 s; undo action for destructive ops |
| **Alert** | Important status | Semantic colors + icon; max 2 sentences |
| **Drawer** | Secondary panel | Right for detail, left for nav; 320–480 px desktop |
| **Search input** | Find content | Cmd/Ctrl+K shortcut; debounce 200–300 ms |
| **Empty state** | No data | Illustration + headline + CTA; positive framing |
| **Skeleton** | Loading placeholder | Match actual layout shape; shimmer animation |
| **Badge** | Status/metadata label | 1–2 words; pill shape for status; limited color palette |
| **Dropdown menu** | Action/nav options | 7±2 items; destructive actions last in red |

## Anti-Patterns to Avoid

Never generate these — they signal generic, low-quality UI:

- **Rainbow badges** — every status a different bright color with no semantic meaning
- **Modal inside modal** — use a page or drawer for complex flows
- **Disabled submit with no explanation** — always indicate what's missing
- **Spinner for predictable layouts** — use skeleton screens instead
- **"Click here" links** — link text must describe the destination
- **Hamburger menu on desktop** — use visible navigation when space allows
- **Auto-advancing carousels** — let users control navigation
- **Placeholder-only form fields** — always use visible labels
- **Equal-weight buttons** — establish primary/secondary/tertiary hierarchy
- **Tiny text (< 12 px)** — body text minimum 14 px, prefer 16 px
