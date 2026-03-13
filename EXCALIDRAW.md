# Excalidraw CLI Harness — Architecture Notes

## Backend Engine

Excalidraw is a web-native diagramming application. The core engine lives in
`packages/excalidraw/` and related packages in the monorepo. The rendering
pipeline exposes export helpers (SVG/PNG) through the `@excalidraw/excalidraw`
package, which internally uses the scene export utilities.

For this harness, the backend is a **Node.js export helper** that imports
`@excalidraw/excalidraw` and runs SVG export in a jsdom-backed DOM.

## Data Model

The native file format is a JSON document with the following top-level keys:

- `type`: "excalidraw"
- `version`: schema version
- `source`: exporter identifier
- `elements`: array of element objects
- `appState`: view/app configuration
- `files`: binary assets map

This harness creates and manipulates `.excalidraw` JSON files directly.

## CLI Design

Command groups:

- `project`: create, open, save, info
- `element`: add/list/delete/move/resize/style
- `export`: JSON and SVG export
- `session`: undo/redo/status

Output supports both human-readable and JSON (`--json`) for agent use.

## Export Strategy

- JSON export writes the document as-is
- SVG export invokes the Node helper script:
  `cli_anything/excalidraw/utils/excalidraw_export.mjs`

The helper requires Node.js and the npm dependencies listed in
`excalidraw/agent-harness/package.json`.

## Testing Strategy

- Unit tests validate JSON structure, element operations, session behavior
- E2E tests validate roundtrip save/load and SVG export via the Node backend
- CLI subprocess tests exercise the installed command with `--json`

## Packaging

- Namespace package: `cli_anything.excalidraw`
- Console script: `cli-anything-excalidraw`
- REPL uses shared `ReplSkin`
