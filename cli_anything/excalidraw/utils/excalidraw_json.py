"""Helpers for Excalidraw JSON documents."""

from __future__ import annotations

import json
import time
import uuid
from typing import Any, Dict, List, Optional


DEFAULT_BACKGROUND = "#ffffff"
DEFAULT_STROKE = "#1e1e1e"
DEFAULT_FILL = "transparent"
DEFAULT_STROKE_WIDTH = 1
DEFAULT_ROUGHNESS = 1
DEFAULT_OPACITY = 100


def _now_ms() -> int:
    return int(time.time() * 1000)


def _new_id() -> str:
    return uuid.uuid4().hex


def new_document(
    name: Optional[str] = None,
    background: str = DEFAULT_BACKGROUND,
) -> Dict[str, Any]:
    return {
        "type": "excalidraw",
        "version": 2,
        "source": "cli-anything",
        "elements": [],
        "appState": {
            "name": name,
            "theme": "light",
            "viewBackgroundColor": background,
            "exportBackground": True,
            "exportScale": 1,
            "exportEmbedScene": False,
            "exportWithDarkMode": False,
            "gridSize": 20,
            "gridStep": 5,
        },
        "files": {},
    }


def validate_document(doc: Dict[str, Any]) -> None:
    if not isinstance(doc, dict):
        raise ValueError("Document must be a JSON object")
    if doc.get("type") != "excalidraw":
        raise ValueError("Invalid Excalidraw document type")
    if "elements" not in doc or not isinstance(doc["elements"], list):
        raise ValueError("Invalid elements list")
    if "appState" not in doc or not isinstance(doc["appState"], dict):
        raise ValueError("Invalid appState")


def _base_element(
    element_type: str,
    x: float,
    y: float,
    width: float,
    height: float,
    stroke: str = DEFAULT_STROKE,
    background: str = DEFAULT_FILL,
    opacity: int = DEFAULT_OPACITY,
) -> Dict[str, Any]:
    return {
        "id": _new_id(),
        "type": element_type,
        "x": float(x),
        "y": float(y),
        "width": float(width),
        "height": float(height),
        "angle": 0,
        "strokeColor": stroke,
        "backgroundColor": background,
        "fillStyle": "hachure",
        "strokeWidth": DEFAULT_STROKE_WIDTH,
        "strokeStyle": "solid",
        "roughness": DEFAULT_ROUGHNESS,
        "opacity": opacity,
        "groupIds": [],
        "roundness": {"type": 3},
        "seed": int(uuid.uuid4().int % (2 ** 31)),
        "version": 1,
        "versionNonce": int(uuid.uuid4().int % (2 ** 31)),
        "isDeleted": False,
        "boundElements": [],
        "updated": _now_ms(),
        "link": None,
        "locked": False,
        "frameId": None,
    }


def create_rectangle(
    x: float,
    y: float,
    width: float,
    height: float,
    stroke: str = DEFAULT_STROKE,
    background: str = DEFAULT_FILL,
) -> Dict[str, Any]:
    return _base_element("rectangle", x, y, width, height, stroke, background)


def create_ellipse(
    x: float,
    y: float,
    width: float,
    height: float,
    stroke: str = DEFAULT_STROKE,
    background: str = DEFAULT_FILL,
) -> Dict[str, Any]:
    return _base_element("ellipse", x, y, width, height, stroke, background)


def create_text(
    x: float,
    y: float,
    text: str,
    font_size: int = 20,
    stroke: str = DEFAULT_STROKE,
) -> Dict[str, Any]:
    # rough width/height estimation; Excalidraw will reflow on open
    width = max(10.0, len(text) * font_size * 0.6)
    height = max(10.0, font_size * 1.4)
    base = _base_element("text", x, y, width, height, stroke, "transparent")
    base.update(
        {
            "text": text,
            "fontSize": font_size,
            "fontFamily": 1,
            "textAlign": "left",
            "verticalAlign": "top",
            "baseline": int(font_size * 0.8),
            "lineHeight": 1.2,
            "originalText": text,
        }
    )
    return base


def dump_document(doc: Dict[str, Any], path: str) -> None:
    validate_document(doc)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)


def load_document(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        doc = json.load(f)
    validate_document(doc)
    return doc


def apply_style(element: Dict[str, Any], **kwargs: Any) -> None:
    for key, value in kwargs.items():
        if value is None:
            continue
        if key == "strokeColor":
            element["strokeColor"] = value
        elif key == "backgroundColor":
            element["backgroundColor"] = value
        elif key == "strokeWidth":
            element["strokeWidth"] = float(value)
        elif key == "roughness":
            element["roughness"] = int(value)
        elif key == "opacity":
            element["opacity"] = int(value)
    element["updated"] = _now_ms()


def list_non_deleted(elements: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [el for el in elements if not el.get("isDeleted")]
