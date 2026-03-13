"""Project management for Excalidraw documents."""

from __future__ import annotations

import os
from typing import Dict, Any, Optional

from cli_anything.excalidraw.utils import excalidraw_json


def new_project(
    name: Optional[str] = None,
    background: str = excalidraw_json.DEFAULT_BACKGROUND,
) -> Dict[str, Any]:
    return excalidraw_json.new_document(name=name, background=background)


def load_project(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Project not found: {path}")
    return excalidraw_json.load_document(path)


def save_project(project: Dict[str, Any], path: str) -> Dict[str, Any]:
    excalidraw_json.dump_document(project, path)
    return {"path": os.path.abspath(path)}


def project_info(project: Dict[str, Any]) -> Dict[str, Any]:
    excalidraw_json.validate_document(project)
    elements = excalidraw_json.list_non_deleted(project.get("elements", []))
    app_state = project.get("appState", {})
    return {
        "name": app_state.get("name"),
        "elements": len(elements),
        "background": app_state.get("viewBackgroundColor"),
        "version": project.get("version"),
    }
