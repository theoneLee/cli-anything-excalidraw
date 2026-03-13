"""Element operations for Excalidraw documents."""

from __future__ import annotations

from typing import Dict, Any, List, Optional

from cli_anything.excalidraw.utils import excalidraw_json


def list_elements(project: Dict[str, Any]) -> List[Dict[str, Any]]:
    excalidraw_json.validate_document(project)
    return excalidraw_json.list_non_deleted(project.get("elements", []))


def get_element(project: Dict[str, Any], element_id: str) -> Dict[str, Any]:
    for el in project.get("elements", []):
        if el.get("id") == element_id:
            return el
    raise KeyError(f"Element not found: {element_id}")


def add_rectangle(
    project: Dict[str, Any],
    x: float,
    y: float,
    width: float,
    height: float,
    stroke: str = excalidraw_json.DEFAULT_STROKE,
    background: str = excalidraw_json.DEFAULT_FILL,
) -> Dict[str, Any]:
    el = excalidraw_json.create_rectangle(x, y, width, height, stroke, background)
    project["elements"].append(el)
    return el


def add_ellipse(
    project: Dict[str, Any],
    x: float,
    y: float,
    width: float,
    height: float,
    stroke: str = excalidraw_json.DEFAULT_STROKE,
    background: str = excalidraw_json.DEFAULT_FILL,
) -> Dict[str, Any]:
    el = excalidraw_json.create_ellipse(x, y, width, height, stroke, background)
    project["elements"].append(el)
    return el


def add_text(
    project: Dict[str, Any],
    x: float,
    y: float,
    text: str,
    font_size: int = 20,
    stroke: str = excalidraw_json.DEFAULT_STROKE,
) -> Dict[str, Any]:
    el = excalidraw_json.create_text(x, y, text, font_size, stroke)
    project["elements"].append(el)
    return el


def delete_element(project: Dict[str, Any], element_id: str) -> Dict[str, Any]:
    el = get_element(project, element_id)
    el["isDeleted"] = True
    return el


def move_element(project: Dict[str, Any], element_id: str, dx: float, dy: float) -> Dict[str, Any]:
    el = get_element(project, element_id)
    el["x"] = float(el.get("x", 0)) + float(dx)
    el["y"] = float(el.get("y", 0)) + float(dy)
    return el


def resize_element(project: Dict[str, Any], element_id: str, width: float, height: float) -> Dict[str, Any]:
    el = get_element(project, element_id)
    el["width"] = float(width)
    el["height"] = float(height)
    return el


def style_element(
    project: Dict[str, Any],
    element_id: str,
    stroke: Optional[str] = None,
    background: Optional[str] = None,
    stroke_width: Optional[float] = None,
    roughness: Optional[int] = None,
    opacity: Optional[int] = None,
) -> Dict[str, Any]:
    el = get_element(project, element_id)
    excalidraw_json.apply_style(
        el,
        strokeColor=stroke,
        backgroundColor=background,
        strokeWidth=stroke_width,
        roughness=roughness,
        opacity=opacity,
    )
    return el
