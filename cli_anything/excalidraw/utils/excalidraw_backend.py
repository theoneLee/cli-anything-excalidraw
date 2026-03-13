"""Excalidraw backend — invoke Node.js SVG export helper."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import Optional


def _agent_root() -> str:
    # .../excalidraw/agent-harness/cli_anything/excalidraw/utils
    return os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "..")
    )


def find_node() -> str:
    node = shutil.which("node")
    if not node:
        raise RuntimeError(
            "Node.js is not installed. Install Node.js 18+ and retry."
        )
    return node


def _check_node_deps(node: str, cwd: str) -> None:
    _patch_open_color(cwd)
    _patch_roughjs(cwd)
    # Excalidraw's React bundle is heavy and may not be importable in headless
    # Node environments. We allow the JS exporter to fall back to a simple SVG
    # renderer when the full bundle cannot be loaded.
    return


def _patch_open_color(cwd: str) -> None:
    """Work around Node JSON import assertions for open-color."""
    pkg_path = os.path.join(cwd, "node_modules", "open-color", "package.json")
    if not os.path.exists(pkg_path):
        return
    try:
        with open(pkg_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return

    main = data.get("main")
    if main == "open-color.json":
        data["main"] = "open-color.js"
        try:
            with open(pkg_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            return


def _patch_roughjs(cwd: str) -> None:
    """Create extensionless roughjs entry for Node ESM resolution."""
    try:
        bin_dir = os.path.join(cwd, "node_modules", "roughjs", "bin")
        if not os.path.isdir(bin_dir):
            return
        for root, _dirs, files in os.walk(bin_dir):
            for name in files:
                if not name.endswith(".js"):
                    continue
                base = name[:-3]
                stub_path = os.path.join(root, base)
                target = f"./{name}"
                has_default = False
                try:
                    with open(os.path.join(root, name), "r", encoding="utf-8") as src:
                        content = src.read()
                    has_default = "export default" in content
                except Exception:
                    has_default = False
                with open(stub_path, "w", encoding="utf-8") as f:
                    if has_default:
                        f.write(
                            f'export * from "{target}";\nexport {{ default }} from "{target}";\n'
                        )
                    else:
                        f.write(f'export * from "{target}";\n')
    except Exception:
        return


def export_svg(
    excalidraw_path: str,
    output_path: str,
    padding: int = 10,
    overwrite: bool = False,
    timeout: int = 60,
) -> dict:
    if not os.path.exists(excalidraw_path):
        raise FileNotFoundError(f"Excalidraw file not found: {excalidraw_path}")

    if os.path.exists(output_path) and not overwrite:
        raise FileExistsError(f"Output file exists: {output_path}")

    node = find_node()
    root = _agent_root()
    _check_node_deps(node, root)

    script = os.path.join(
        os.path.dirname(__file__),
        "excalidraw_export.mjs",
    )

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    cmd = [
        node,
        "--experimental-specifier-resolution=node",
        script,
        "--input",
        excalidraw_path,
        "--output",
        output_path,
        "--padding",
        str(padding),
    ]

    result = subprocess.run(
        cmd,
        cwd=root,
        capture_output=True,
        text=True,
        timeout=timeout,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Excalidraw SVG export failed (exit {result.returncode}).\n"
            f"stderr: {result.stderr[-500:]}"
        )

    if not os.path.exists(output_path):
        raise RuntimeError("Excalidraw export produced no output file.")

    return {
        "output": os.path.abspath(output_path),
        "format": "svg",
        "method": "excalidraw-node",
        "file_size": os.path.getsize(output_path),
    }
