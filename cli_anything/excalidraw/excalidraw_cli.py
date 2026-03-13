#!/usr/bin/env python3
"""Excalidraw CLI — create and export .excalidraw documents."""

import json
import os
import sys
import shlex
from typing import Optional

import click

# Add parent to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cli_anything.excalidraw.core import project as project_mod
from cli_anything.excalidraw.core import elements as elements_mod
from cli_anything.excalidraw.core import export as export_mod
from cli_anything.excalidraw.core.session import Session


_json_output = False
_repl_mode = False


def output(data, message: str = ""):
    if _json_output:
        click.echo(json.dumps(data, indent=2, default=str))
    else:
        if message:
            click.echo(message)
        if isinstance(data, dict):
            _print_dict(data)
        elif isinstance(data, list):
            _print_list(data)
        else:
            click.echo(str(data))


def _print_dict(d: dict, indent: int = 0):
    prefix = "  " * indent
    for k, v in d.items():
        if isinstance(v, dict):
            click.echo(f"{prefix}{k}:")
            _print_dict(v, indent + 1)
        elif isinstance(v, list):
            click.echo(f"{prefix}{k}:")
            _print_list(v, indent + 1)
        else:
            click.echo(f"{prefix}{k}: {v}")


def _print_list(items: list, indent: int = 0):
    prefix = "  " * indent
    for i, item in enumerate(items):
        if isinstance(item, dict):
            click.echo(f"{prefix}[{i}]")
            _print_dict(item, indent + 1)
        else:
            click.echo(f"{prefix}- {item}")


def handle_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if _json_output:
                click.echo(json.dumps({"error": str(e), "type": type(e).__name__}))
            else:
                click.echo(f"Error: {e}", err=True)
            if not _repl_mode:
                sys.exit(1)
    wrapper.__name__ = func.__name__
    wrapper.__doc__ = func.__doc__
    return wrapper


# Session handling
_SESSION: Optional[Session] = None


def get_session() -> Session:
    global _SESSION
    if _SESSION is None:
        _SESSION = Session()
    return _SESSION


def _autosave(s: Session) -> None:
    if s.project_path:
        project_mod.save_project(s.project, s.project_path)


@click.group(invoke_without_command=True)
@click.option("--json", "use_json", is_flag=True, help="Output as JSON")
@click.option("--project", "project_path", default=None, help="Project path (.excalidraw)")
@click.pass_context
def cli(ctx, use_json, project_path):
    """Excalidraw CLI — create and export .excalidraw documents."""
    global _json_output
    _json_output = use_json

    s = get_session()
    if project_path:
        s.open_project(project_path)

    if ctx.invoked_subcommand is None:
        ctx.invoke(repl, project_path=project_path)


# Project commands
@cli.group()
def project():
    """Project lifecycle commands."""


@project.command("new")
@click.option("--name", default=None, help="Project name")
@click.option("--background", default="#ffffff", help="Background color")
@click.option("-o", "--output", "output_path", required=True, help="Output .excalidraw path")
@handle_error
def project_new(name, background, output_path):
    s = get_session()
    s.new_project(name=name, background=background)
    result = s.save_project(output_path)
    output_data = {"path": result["path"], "name": name, "background": background}
    output(output_data, f"Created: {result['path']}")


@project.command("open")
@click.argument("path")
@handle_error
def project_open(path):
    s = get_session()
    s.open_project(path)
    output({"path": path}, f"Opened: {path}")


@project.command("save")
@click.option("-o", "--output", default=None, help="Output path")
@handle_error
def project_save(output):
    s = get_session()
    result = s.save_project(output)
    output(result, f"Saved: {result['path']}")


@project.command("info")
@handle_error
def project_info():
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    info = project_mod.project_info(s.project)
    output(info)


# Element commands
@cli.group()
def element():
    """Element operations."""


@element.command("add-rect")
@click.option("--x", type=float, default=0)
@click.option("--y", type=float, default=0)
@click.option("--width", type=float, default=200)
@click.option("--height", type=float, default=120)
@click.option("--stroke", default="#1e1e1e")
@click.option("--background", default="transparent")
@handle_error
def element_add_rect(x, y, width, height, stroke, background):
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    s.checkpoint("add-rect")
    el = elements_mod.add_rectangle(s.project, x, y, width, height, stroke, background)
    _autosave(s)
    output(el, f"Added rectangle: {el['id']}")


@element.command("add-ellipse")
@click.option("--x", type=float, default=0)
@click.option("--y", type=float, default=0)
@click.option("--width", type=float, default=200)
@click.option("--height", type=float, default=120)
@click.option("--stroke", default="#1e1e1e")
@click.option("--background", default="transparent")
@handle_error
def element_add_ellipse(x, y, width, height, stroke, background):
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    s.checkpoint("add-ellipse")
    el = elements_mod.add_ellipse(s.project, x, y, width, height, stroke, background)
    _autosave(s)
    output(el, f"Added ellipse: {el['id']}")


@element.command("add-text")
@click.option("--x", type=float, default=0)
@click.option("--y", type=float, default=0)
@click.option("--text", required=True)
@click.option("--font-size", type=int, default=20)
@click.option("--stroke", default="#1e1e1e")
@handle_error
def element_add_text(x, y, text, font_size, stroke):
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    s.checkpoint("add-text")
    el = elements_mod.add_text(s.project, x, y, text, font_size, stroke)
    _autosave(s)
    output(el, f"Added text: {el['id']}")


@element.command("list")
@handle_error
def element_list():
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    items = elements_mod.list_elements(s.project)
    output(items, f"{len(items)} elements")


@element.command("delete")
@click.argument("element_id")
@handle_error
def element_delete(element_id):
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    s.checkpoint("delete")
    el = elements_mod.delete_element(s.project, element_id)
    _autosave(s)
    output(el, f"Deleted: {element_id}")


@element.command("move")
@click.argument("element_id")
@click.option("--dx", type=float, required=True)
@click.option("--dy", type=float, required=True)
@handle_error
def element_move(element_id, dx, dy):
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    s.checkpoint("move")
    el = elements_mod.move_element(s.project, element_id, dx, dy)
    _autosave(s)
    output(el, f"Moved: {element_id}")


@element.command("resize")
@click.argument("element_id")
@click.option("--width", type=float, required=True)
@click.option("--height", type=float, required=True)
@handle_error
def element_resize(element_id, width, height):
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    s.checkpoint("resize")
    el = elements_mod.resize_element(s.project, element_id, width, height)
    _autosave(s)
    output(el, f"Resized: {element_id}")


@element.command("style")
@click.argument("element_id")
@click.option("--stroke", default=None)
@click.option("--background", default=None)
@click.option("--stroke-width", type=float, default=None)
@click.option("--roughness", type=int, default=None)
@click.option("--opacity", type=int, default=None)
@handle_error
def element_style(element_id, stroke, background, stroke_width, roughness, opacity):
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    s.checkpoint("style")
    el = elements_mod.style_element(
        s.project,
        element_id,
        stroke=stroke,
        background=background,
        stroke_width=stroke_width,
        roughness=roughness,
        opacity=opacity,
    )
    _autosave(s)
    output(el, f"Styled: {element_id}")


# Export commands
@cli.group()
def export():
    """Export commands."""


@export.command("formats")
@handle_error
def export_formats():
    output(["json", "svg"])


@export.command("json")
@click.argument("output_path")
@click.option("--overwrite", is_flag=True)
@handle_error
def export_json(output_path, overwrite):
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    result = export_mod.export_json(s.project, output_path, overwrite=overwrite)
    output(result, f"Exported JSON: {result['output']}")


@export.command("svg")
@click.argument("output_path")
@click.option("--overwrite", is_flag=True)
@handle_error
def export_svg(output_path, overwrite):
    s = get_session()
    if not s.is_open:
        raise RuntimeError("No project is open")
    if not s.project_path:
        # write a temp project file if not saved
        temp_path = os.path.join(os.getcwd(), "_excalidraw_temp.excalidraw")
        project_mod.save_project(s.project, temp_path)
        s.project_path = temp_path
    result = export_mod.export_svg(s.project_path, output_path, overwrite=overwrite)
    output(result, f"Exported SVG: {result['output']}")


# Session commands
@cli.group()
def session():
    """Session commands."""


@session.command("status")
@handle_error
def session_status():
    s = get_session()
    output(s.status())


@session.command("undo")
@handle_error
def session_undo():
    s = get_session()
    output(s.undo())


@session.command("redo")
@handle_error
def session_redo():
    s = get_session()
    output(s.redo())


# REPL
@cli.command()
@click.option("--project", "project_path", default=None, help="Open a project on start")
def repl(project_path):
    global _repl_mode
    _repl_mode = True

    s = get_session()
    if project_path:
        s.open_project(project_path)

    from cli_anything.excalidraw.utils.repl_skin import ReplSkin
    skin = ReplSkin("excalidraw", version="1.0.0")
    skin.print_banner()

    try:
        _run_repl(s, skin)
    except (KeyboardInterrupt, EOFError):
        skin.print_goodbye()

    _repl_mode = False


REPL_COMMANDS = {
    "help": "Show this help",
    "status": "Show session status",
    "new [name]": "Create new project",
    "open <path>": "Open a .excalidraw file",
    "save [path]": "Save the project",
    "info": "Show project info",
    "rect <x> <y> <w> <h>": "Add rectangle",
    "ellipse <x> <y> <w> <h>": "Add ellipse",
    "text <x> <y> <text>": "Add text element",
    "list": "List elements",
    "delete <id>": "Delete element",
    "move <id> <dx> <dy>": "Move element",
    "resize <id> <w> <h>": "Resize element",
    "style <id> <stroke> <background>": "Style element",
    "export <path>": "Export SVG",
    "undo": "Undo last operation",
    "redo": "Redo last undone operation",
    "quit": "Exit the REPL",
}


def _run_repl(s: Session, skin):
    pt_session = skin.create_prompt_session()

    while True:
        proj_name = ""
        if s.project_path:
            proj_name = os.path.basename(s.project_path)
        elif s.is_open:
            proj_name = "(unsaved)"
        modified = s.is_modified

        try:
            line = skin.get_input(pt_session, project_name=proj_name, modified=modified).strip()
        except (KeyboardInterrupt, EOFError):
            skin.print_goodbye()
            break

        if not line:
            continue

        parts = shlex.split(line)
        cmd = parts[0].lower()
        args = parts[1:]

        try:
            if cmd in ("quit", "exit", "q"):
                skin.print_goodbye()
                break
            if cmd == "help":
                skin.help(REPL_COMMANDS)
                continue
            if cmd == "status":
                _print_dict(s.status())
                continue
            if cmd == "new":
                name = args[0] if args else None
                s.new_project(name=name)
                skin.success("Created new project")
                continue
            if cmd == "open":
                if not args:
                    skin.error("Usage: open <path>")
                    continue
                s.open_project(args[0])
                skin.success(f"Opened: {args[0]}")
                continue
            if cmd == "save":
                path = args[0] if args else None
                result = s.save_project(path)
                skin.success(f"Saved: {result['path']}")
                continue
            if cmd == "info":
                if not s.is_open:
                    skin.error("No project is open")
                    continue
                _print_dict(project_mod.project_info(s.project))
                continue
            if cmd == "rect":
                if len(args) < 4:
                    skin.error("Usage: rect <x> <y> <w> <h>")
                    continue
                s.checkpoint("add-rect")
                el = elements_mod.add_rectangle(s.project, float(args[0]), float(args[1]), float(args[2]), float(args[3]))
                skin.success(f"Added rectangle: {el['id']}")
                continue
            if cmd == "ellipse":
                if len(args) < 4:
                    skin.error("Usage: ellipse <x> <y> <w> <h>")
                    continue
                s.checkpoint("add-ellipse")
                el = elements_mod.add_ellipse(s.project, float(args[0]), float(args[1]), float(args[2]), float(args[3]))
                skin.success(f"Added ellipse: {el['id']}")
                continue
            if cmd == "text":
                if len(args) < 3:
                    skin.error("Usage: text <x> <y> <text>")
                    continue
                s.checkpoint("add-text")
                el = elements_mod.add_text(s.project, float(args[0]), float(args[1]), " ".join(args[2:]))
                skin.success(f"Added text: {el['id']}")
                continue
            if cmd == "list":
                items = elements_mod.list_elements(s.project)
                for el in items:
                    click.echo(f"  {el['id']}: {el['type']} ({el.get('x')}, {el.get('y')})")
                skin.info(f"Total: {len(items)} elements")
                continue
            if cmd == "delete":
                if not args:
                    skin.error("Usage: delete <id>")
                    continue
                s.checkpoint("delete")
                elements_mod.delete_element(s.project, args[0])
                skin.success(f"Deleted: {args[0]}")
                continue
            if cmd == "move":
                if len(args) < 3:
                    skin.error("Usage: move <id> <dx> <dy>")
                    continue
                s.checkpoint("move")
                elements_mod.move_element(s.project, args[0], float(args[1]), float(args[2]))
                skin.success(f"Moved: {args[0]}")
                continue
            if cmd == "resize":
                if len(args) < 3:
                    skin.error("Usage: resize <id> <w> <h>")
                    continue
                s.checkpoint("resize")
                elements_mod.resize_element(s.project, args[0], float(args[1]), float(args[2]))
                skin.success(f"Resized: {args[0]}")
                continue
            if cmd == "style":
                if len(args) < 3:
                    skin.error("Usage: style <id> <stroke> <background>")
                    continue
                s.checkpoint("style")
                elements_mod.style_element(s.project, args[0], stroke=args[1], background=args[2])
                skin.success(f"Styled: {args[0]}")
                continue
            if cmd == "export":
                if not args:
                    skin.error("Usage: export <path>")
                    continue
                if not s.project_path:
                    temp_path = os.path.join(os.getcwd(), "_excalidraw_temp.excalidraw")
                    project_mod.save_project(s.project, temp_path)
                    s.project_path = temp_path
                result = export_mod.export_svg(s.project_path, args[0], overwrite=True)
                skin.success(f"Exported SVG: {result['output']}")
                continue
            if cmd == "undo":
                result = s.undo()
                skin.info(f"Undo: {result['action']}")
                continue
            if cmd == "redo":
                result = s.redo()
                skin.info(f"Redo: {result['action']}")
                continue

            skin.error(f"Unknown command: {cmd}")
        except Exception as e:
            skin.error(str(e))


if __name__ == "__main__":
    cli()
