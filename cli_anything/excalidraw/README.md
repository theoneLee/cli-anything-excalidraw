# cli-anything-excalidraw

A CLI harness for **Excalidraw** — create, edit, and export `.excalidraw` files
from the command line.

Designed for AI agents and power users who need to generate diagrams
programmatically.

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** (for SVG export)
- Excalidraw export dependencies:

```bash
cd excalidraw/agent-harness
npm install
```

## Installation

```bash
cd excalidraw/agent-harness
pip install -e .
```

## Usage

### One-shot commands

```bash
# Create a new diagram
cli-anything-excalidraw project new -o diagram.excalidraw

# Add elements
cli-anything-excalidraw --project diagram.excalidraw element add-rect --x 100 --y 100 --width 200 --height 120
cli-anything-excalidraw --project diagram.excalidraw element add-text --x 140 --y 140 --text "Hello"

# Export SVG (requires Node + npm deps)
cli-anything-excalidraw --project diagram.excalidraw export svg output.svg
```

### JSON mode (for AI agents)

```bash
cli-anything-excalidraw --json project new -o diagram.excalidraw
cli-anything-excalidraw --json --project diagram.excalidraw element list
```

### Interactive REPL

```bash
cli-anything-excalidraw
# or
cli-anything-excalidraw repl --project diagram.excalidraw
```

## Command Reference

| Group | Command | Description |
|-------|---------|-------------|
| `project` | `new`, `open`, `save`, `info` | Project lifecycle |
| `element` | `add-rect`, `add-ellipse`, `add-text`, `list`, `delete`, `move`, `resize`, `style` | Element operations |
| `export` | `json`, `svg`, `formats` | Export to JSON / SVG |
| `session` | `status`, `undo`, `redo` | Session management |

## Running Tests

```bash
cd excalidraw/agent-harness
python3 -m pytest cli_anything/excalidraw/tests/ -v
```
