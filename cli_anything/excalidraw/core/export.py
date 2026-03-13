"""Export helpers for Excalidraw documents."""

from __future__ import annotations

import os
from typing import Dict, Any

from cli_anything.excalidraw.utils import excalidraw_json
from cli_anything.excalidraw.utils import excalidraw_backend


def export_json(project: Dict[str, Any], output_path: str, overwrite: bool = False) -> Dict[str, Any]:
    if os.path.exists(output_path) and not overwrite:
        raise FileExistsError(f"Output file exists: {output_path}")
    excalidraw_json.dump_document(project, output_path)
    return {
        "output": os.path.abspath(output_path),
        "format": "json",
        "method": "json",
        "file_size": os.path.getsize(output_path),
    }


def export_svg(project_path: str, output_path: str, overwrite: bool = False) -> Dict[str, Any]:
    return excalidraw_backend.export_svg(
        excalidraw_path=project_path,
        output_path=output_path,
        overwrite=overwrite,
    )
