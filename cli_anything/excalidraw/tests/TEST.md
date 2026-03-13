# Excalidraw CLI — Test Plan & Results

## Test Plan

### Unit Tests (test_core.py)

**JSON Utilities (TestJsonUtils)**
- Create a new document with valid structure
- Validate document schema
- Roundtrip save/load
- Create rectangle/ellipse/text elements
- Apply style updates

**Project Module (TestProject)**
- New project info
- Save and load project

**Elements Module (TestElements)**
- Add rectangle/ellipse/text
- List elements
- Delete element (marks deleted)
- Move element
- Resize element
- Style element

**Session (TestSession)**
- New session status
- New project opens session
- Undo/redo
- Save and open roundtrip

### E2E Tests (test_full_e2e.py)

**File Roundtrip (TestFileRoundtrip)**
- Create project, save, reopen, verify elements

**SVG Export (TestSvgExport)** — requires Node + npm deps
- Export SVG with backend
- Verify SVG output exists and contains <svg

**CLI Subprocess (TestCLISubprocess)**
- --help
- project new --json
- element add-rect --json
- element list --json
- export formats --json

## Test Results

```
Not run yet.
```
