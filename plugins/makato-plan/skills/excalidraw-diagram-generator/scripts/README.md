# Excalidraw Library Tools

Load this guide for a request that requires icons or integration of supplied icon
assets. Shape-only diagrams do not need library discovery, setup, or these helpers.

Resolve `SKILL_DIR` to the installed `excalidraw-diagram-generator` directory and
`DIAGRAM` to the output file's absolute path; commands below must not depend on the
caller's working directory. Python 3 and the standard library are sufficient.

## Select or Set Up a Library

1. Find the requested library under `libraries/` inside `SKILL_DIR`. Read only that
   library's `reference.md` lookup table to select exact icon names.
2. If the library is missing, explain the gap. Ask whether to set it up from a supplied
   `.excalidrawlib` or use labeled shapes; do not silently substitute required icons.
3. For setup, obtain the chosen library from the user or
   [Excalidraw Libraries](https://libraries.excalidraw.com). Availability/names can change;
   verify them rather than claiming a particular cloud library is bundled.
4. Check its license before reuse/redistribution. Place exactly one `.excalidrawlib`
   in `"$SKILL_DIR/libraries/<library-name>/"`, then split it:

```bash
python3 "$SKILL_DIR/scripts/split-excalidraw-library.py" "$LIBRARY_DIR"
```

`LIBRARY_DIR` is the chosen directory's absolute path. The splitter keeps the source and
creates `reference.md` plus `icons/*.json`. If setup fails, report the actual error;
do not claim the required icons were installed.

## Integrate Selected Icons

Create the base `.excalidraw` with its layout first, then use the existing helpers:

```bash
python3 "$SKILL_DIR/scripts/add-icon-to-diagram.py" \
  "$DIAGRAM" "$ICON_NAME" 400 300 --library-path "$LIBRARY_DIR" --label "Web Server"
python3 "$SKILL_DIR/scripts/add-arrow.py" \
  "$DIAGRAM" 500 350 700 350 --label "HTTPS" --style solid --color "#1e1e1e"
```

Set `ICON_NAME` from the chosen lookup table. The icon helper handles translation and
ID/group remapping without loading large icon JSON into the assistant's context.
Use `--library-path` explicitly rather than relying on the AWS default for other sets.
Arrow options are `--label`, `--style solid|dashed|dotted`, and `--color`.

Both helpers default to a temporary `.excalidraw.edit` file and restore the original
filename on success. Run writes sequentially. If a command fails or an `.edit` file
already exists, inspect the reported state before retrying; do not overwrite either
file blindly. `--no-use-edit-suffix` disables that protection and is not the default.

Before delivery, normalize copied/helper text to the skill's Excalifont and size rules,
and validate the completed diagram. Imported icons can contain many drawing primitives;
the readability limit concerns logical nodes, not raw icon-element count.

## Manual Fallback

Use only when the helpers cannot run. Load just the selected icon files, calculate their
bounding boxes, and translate all elements consistently. Assign fresh element and group
IDs and remap internal bindings/references before adding links and labels.
Preserve the selected library's license obligations. Manual integration does not waive
JSON, ID, binding, layout, or text validation.
