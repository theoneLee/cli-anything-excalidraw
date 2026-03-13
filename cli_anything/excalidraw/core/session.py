"""Session state for Excalidraw CLI."""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional, Tuple

from cli_anything.excalidraw.core import project as project_mod


class Session:
    def __init__(self) -> None:
        self.project_path: Optional[str] = None
        self.project: Optional[Dict[str, Any]] = None
        self._undo: List[Tuple[str, Dict[str, Any]]] = []
        self._redo: List[Tuple[str, Dict[str, Any]]] = []
        self.is_modified: bool = False

    @property
    def is_open(self) -> bool:
        return self.project is not None

    def _snapshot(self) -> Dict[str, Any]:
        if self.project is None:
            raise RuntimeError("No project is open")
        return copy.deepcopy(self.project)

    def checkpoint(self, label: str = "change") -> None:
        if self.project is None:
            raise RuntimeError("No project is open")
        self._undo.append((label, self._snapshot()))
        self._redo.clear()
        self.is_modified = True

    def new_project(self, name: Optional[str] = None, background: str = "#ffffff") -> Dict[str, Any]:
        self.project = project_mod.new_project(name=name, background=background)
        self.project_path = None
        self._undo.clear()
        self._redo.clear()
        self.is_modified = True
        return self.project

    def open_project(self, path: str) -> Dict[str, Any]:
        self.project = project_mod.load_project(path)
        self.project_path = path
        self._undo.clear()
        self._redo.clear()
        self.is_modified = False
        return self.project

    def save_project(self, path: Optional[str] = None) -> Dict[str, Any]:
        if self.project is None:
            raise RuntimeError("No project is open")
        if path is None:
            if not self.project_path:
                raise RuntimeError("No project path specified")
            path = self.project_path
        result = project_mod.save_project(self.project, path)
        self.project_path = path
        self.is_modified = False
        return result

    def undo(self) -> Dict[str, Any]:
        if not self._undo:
            raise RuntimeError("Nothing to undo")
        if self.project is None:
            raise RuntimeError("No project is open")
        label, snapshot = self._undo.pop()
        self._redo.append((label, self._snapshot()))
        self.project = snapshot
        self.is_modified = True
        return {"status": "ok", "action": label}

    def redo(self) -> Dict[str, Any]:
        if not self._redo:
            raise RuntimeError("Nothing to redo")
        if self.project is None:
            raise RuntimeError("No project is open")
        label, snapshot = self._redo.pop()
        self._undo.append((label, self._snapshot()))
        self.project = snapshot
        self.is_modified = True
        return {"status": "ok", "action": label}

    def status(self) -> Dict[str, Any]:
        return {
            "open": self.is_open,
            "path": self.project_path,
            "modified": self.is_modified,
            "undo": len(self._undo),
            "redo": len(self._redo),
            "elements": len(self.project.get("elements", [])) if self.project else 0,
        }
