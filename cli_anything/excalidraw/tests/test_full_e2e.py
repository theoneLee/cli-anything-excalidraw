import json
import os
import subprocess
import sys

from cli_anything.excalidraw.core import project as project_mod
from cli_anything.excalidraw.core import elements as elements_mod
from cli_anything.excalidraw.core import export as export_mod


def _resolve_cli(name: str):
    import shutil
    force = os.environ.get("CLI_ANYTHING_FORCE_INSTALLED", "").strip() == "1"
    path = shutil.which(name)
    if path:
        return [path]
    if force:
        raise RuntimeError(f"{name} not found in PATH. Install with: pip install -e .")
    module = name.replace("cli-anything-", "cli_anything.") + ".excalidraw_cli"
    return [sys.executable, "-m", module]


class TestFileRoundtrip:
    def test_roundtrip(self, tmp_path):
        doc = project_mod.new_project(name="Demo")
        elements_mod.add_rectangle(doc, 10, 10, 100, 50)
        path = tmp_path / "demo.excalidraw"
        project_mod.save_project(doc, str(path))
        loaded = project_mod.load_project(str(path))
        assert len(loaded["elements"]) == 1


class TestSvgExport:
    def test_svg_export(self, tmp_path):
        doc = project_mod.new_project(name="SVG")
        elements_mod.add_rectangle(doc, 10, 10, 100, 50)
        project_path = tmp_path / "diagram.excalidraw"
        project_mod.save_project(doc, str(project_path))

        out_svg = tmp_path / "diagram.svg"
        result = export_mod.export_svg(str(project_path), str(out_svg), overwrite=True)
        assert os.path.exists(result["output"])
        with open(result["output"], "r", encoding="utf-8") as f:
            content = f.read(200)
        assert "<svg" in content


class TestCLISubprocess:
    CLI_BASE = _resolve_cli("cli-anything-excalidraw")

    def _run(self, args, check=True):
        return subprocess.run(
            self.CLI_BASE + args,
            capture_output=True,
            text=True,
            check=check,
        )

    def test_help(self):
        result = self._run(["--help"])
        assert result.returncode == 0

    def test_project_new_json(self, tmp_path):
        out = tmp_path / "test.excalidraw"
        result = self._run(["--json", "project", "new", "-o", str(out)])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert os.path.exists(data["path"])

    def test_element_add_list_json(self, tmp_path):
        out = tmp_path / "test.excalidraw"
        self._run(["--json", "project", "new", "-o", str(out)])
        result = self._run([
            "--json",
            "--project",
            str(out),
            "element",
            "add-rect",
            "--x",
            "10",
            "--y",
            "10",
            "--width",
            "100",
            "--height",
            "60",
        ])
        assert result.returncode == 0

        result = self._run([
            "--json",
            "--project",
            str(out),
            "element",
            "list",
        ])
        items = json.loads(result.stdout)
        assert isinstance(items, list)
        assert len(items) == 1

    def test_export_formats_json(self):
        result = self._run(["--json", "export", "formats"])
        items = json.loads(result.stdout)
        assert "json" in items
        assert "svg" in items
