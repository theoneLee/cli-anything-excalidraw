import os

import pytest

from cli_anything.excalidraw.utils import excalidraw_json
from cli_anything.excalidraw.core import project as project_mod
from cli_anything.excalidraw.core import elements as elements_mod
from cli_anything.excalidraw.core.session import Session


class TestJsonUtils:
    def test_new_document(self):
        doc = excalidraw_json.new_document(name="Test")
        assert doc["type"] == "excalidraw"
        assert isinstance(doc["elements"], list)
        assert "appState" in doc

    def test_validate_document(self):
        doc = excalidraw_json.new_document()
        excalidraw_json.validate_document(doc)

    def test_roundtrip(self, tmp_path):
        doc = excalidraw_json.new_document()
        path = tmp_path / "demo.excalidraw"
        excalidraw_json.dump_document(doc, str(path))
        loaded = excalidraw_json.load_document(str(path))
        assert loaded["type"] == "excalidraw"

    def test_create_elements(self):
        rect = excalidraw_json.create_rectangle(0, 0, 100, 50)
        ell = excalidraw_json.create_ellipse(0, 0, 100, 50)
        txt = excalidraw_json.create_text(0, 0, "Hello")
        assert rect["type"] == "rectangle"
        assert ell["type"] == "ellipse"
        assert txt["type"] == "text"

    def test_apply_style(self):
        rect = excalidraw_json.create_rectangle(0, 0, 100, 50)
        excalidraw_json.apply_style(rect, strokeColor="#ff0000", opacity=50)
        assert rect["strokeColor"] == "#ff0000"
        assert rect["opacity"] == 50


class TestProject:
    def test_project_info(self):
        doc = project_mod.new_project(name="Demo")
        info = project_mod.project_info(doc)
        assert info["name"] == "Demo"
        assert info["elements"] == 0

    def test_save_load(self, tmp_path):
        doc = project_mod.new_project()
        path = tmp_path / "doc.excalidraw"
        project_mod.save_project(doc, str(path))
        loaded = project_mod.load_project(str(path))
        assert loaded["type"] == "excalidraw"


class TestElements:
    def test_add_list_delete(self):
        doc = project_mod.new_project()
        rect = elements_mod.add_rectangle(doc, 10, 10, 100, 50)
        ell = elements_mod.add_ellipse(doc, 0, 0, 20, 20)
        txt = elements_mod.add_text(doc, 5, 5, "Hi")
        items = elements_mod.list_elements(doc)
        assert len(items) == 3
        elements_mod.delete_element(doc, rect["id"])
        items = elements_mod.list_elements(doc)
        assert len(items) == 2
        assert all(el["id"] != rect["id"] for el in items)

    def test_move_resize_style(self):
        doc = project_mod.new_project()
        rect = elements_mod.add_rectangle(doc, 0, 0, 10, 10)
        elements_mod.move_element(doc, rect["id"], 5, 7)
        assert rect["x"] == 5
        assert rect["y"] == 7
        elements_mod.resize_element(doc, rect["id"], 20, 30)
        assert rect["width"] == 20
        assert rect["height"] == 30
        elements_mod.style_element(doc, rect["id"], stroke="#123", opacity=80)
        assert rect["strokeColor"] == "#123"
        assert rect["opacity"] == 80


class TestSession:
    def test_new_session_status(self):
        s = Session()
        status = s.status()
        assert status["open"] is False

    def test_new_project_and_undo(self):
        s = Session()
        s.new_project(name="Demo")
        s.checkpoint("add")
        elements_mod.add_rectangle(s.project, 0, 0, 10, 10)
        assert len(elements_mod.list_elements(s.project)) == 1
        s.undo()
        assert len(elements_mod.list_elements(s.project)) == 0
        s.redo()
        assert len(elements_mod.list_elements(s.project)) == 1

    def test_save_open_roundtrip(self, tmp_path):
        s = Session()
        s.new_project(name="Roundtrip")
        elements_mod.add_text(s.project, 0, 0, "Hello")
        path = tmp_path / "round.excalidraw"
        s.save_project(str(path))
        s2 = Session()
        s2.open_project(str(path))
        assert len(elements_mod.list_elements(s2.project)) == 1
