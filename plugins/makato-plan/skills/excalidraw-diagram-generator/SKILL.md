---
name: excalidraw-diagram-generator
description: 'Generate editable .excalidraw JSON diagrams from natural language: flowcharts, relationships, mind maps, architecture, data flow, swimlanes, class, sequence, and ER diagrams. Use for create a diagram, visualize a process, draw system architecture, or generate an Excalidraw file.'
version: "1.1.0"
---

# Excalidraw Diagram Generator

Produce a complete, editable `.excalidraw` JSON file from the user's entities and
relationships. Use existing templates and scripts; do not invent system components or
data flows to make a diagram look complete.

## Select the Diagram

Extract the entities/steps, relationships, labels, and intended level of detail.
Ask only about missing information that changes what the diagram communicates.

| Intent | Template in `templates/` | Needed structure |
| ------ | ------------------------ | ---------------- |
| Process or architecture flow | `flowchart-template.excalidraw` | Steps/components, decisions, start/end, directed links |
| Connections or dependencies | `relationship-template.excalidraw` | Named nodes, link direction and meaning |
| Concept hierarchy | `mindmap-template.excalidraw` | Central topic, branches, subtopics |
| Data transformation | `data-flow-diagram-template.excalidraw` | Sources, processes, stores, data flows — not process order |
| Cross-functional workflow | `business-flow-swimlane-template.excalidraw` | Actors/lanes, activities, cross-lane handoffs |
| Class model | `class-diagram-template.excalidraw` | Classes, attributes/methods, relationship types, multiplicities |
| Interaction over time | `sequence-diagram-template.excalidraw` | Actors, lifelines, ordered messages, returns/activations |
| Database entities | `er-diagram-template.excalidraw` | Entities, PK/FK, cardinality, junction entities |

Read only the selected template when its structure is needed. Normalize copied text
to `fontFamily: 5` (Excalifont); existing templates may use older font defaults.
Do not load all templates to choose between them.

## Generate the File

- Preserve the format: `type: "excalidraw"`, `version: 2`,
  `source: "https://excalidraw.com"`, `elements`, `appState`, and `files`.
- Use unique element IDs; preserve/remap bindings and group references when copying.
- Text labels must be text elements, with `fontFamily: 5` and readable font size **16+**.
  Do not rely on a shape's ad-hoc `text` property to render a label.
- Arrow/line `points` are relative to that element's `x`,`y`. Keep direction, decision
  labels, relationship cardinality, and message order faithful to the request.
- Use consistent colors and spacing. Start with horizontal gaps of 200–300px and
  vertical gaps of 100–150px; fit boxes to text and route links clear of labels.
- Keep each view readable (about 20 logical nodes or fewer). If detail will not fit,
  propose a split without silently omitting requested entities or relationships.

Minimal file envelope (populate `elements` with the actual diagram before delivery):

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://excalidraw.com",
  "elements": [],
  "appState": {
    "viewBackgroundColor": "#ffffff",
    "gridSize": 20
  },
  "files": {}
}
```

### Load Only Missing Format Evidence

| Resource | Load when | Skip when |
| -------- | --------- | --------- |
| `references/excalidraw-schema.md` | A field, binding, or file-format requirement is unclear | The selected template and current evidence cover it |
| `references/element-types.md` | The chosen element's geometry or layout needs clarification | Its needed properties are already established |
| `scripts/README.md` | The request requires icons or supplied icon assets need integration | Ordinary shape-only diagrams, including cloud diagrams without an icon requirement |

Do not inspect libraries, initialize icon tooling, or fetch icons on the shape-only
path. For an icon request, the script guide covers library selection/setup, integration,
safe edit suffixes, and manual fallback. Read only the chosen library's lookup table,
not all icon JSON. If assets are unavailable, explain that and ask whether to set them
up or use labeled shapes; do not claim a shape-only result satisfies required icons.

## Validate and Deliver

Before delivery, check the generated file rather than repeating the workflow:

- JSON parses and includes the required envelope and requested elements.
- IDs are unique; bindings and groups refer to the intended copied elements.
- Labels are text elements, use Excalifont (`fontFamily: 5`), and remain readable.
- Layout has no unintended overlap; links have the requested direction and meaning.
- Color/line styles are consistent and no requested relationship was lost.

Save as `<descriptive-name>.excalidraw`. Report its path, diagram type, element counts
by type and total, plus how to open it: drag the file into
[Excalidraw](https://excalidraw.com), use Open, or open with the Excalidraw VS Code
extension. State the validation actually performed; do not claim visual inspection
without opening/rendering it.

## Limits

Curves are straight or basic curved lines; roughness defaults to 1. Auto-generation
does not embed images or automatically detect collisions. Complex diagrams may need
multiple views and an actual rendering check.
