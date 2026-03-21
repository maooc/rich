import io
import json
import os
import tempfile

import pytest

from rich.style import Style
from rich.theme import Theme, ThemeStack, ThemeStackError


def test_inherit():
    theme = Theme({"warning": "red"})
    assert theme.styles["warning"] == Style(color="red")
    assert theme.styles["dim"] == Style(dim=True)


def test_config():
    theme = Theme({"warning": "red"})
    config = theme.config
    assert "warning = red\n" in config


def test_from_file():
    theme = Theme({"warning": "red"})
    text_file = io.StringIO()
    text_file.write(theme.config)
    text_file.seek(0)

    load_theme = Theme.from_file(text_file)
    assert theme.styles == load_theme.styles


def test_read():
    theme = Theme({"warning": "red"})
    with tempfile.TemporaryDirectory("richtheme") as name:
        filename = os.path.join(name, "theme.cfg")
        with open(filename, "wt") as write_theme:
            write_theme.write(theme.config)
        load_theme = Theme.read(filename)
        assert theme.styles == load_theme.styles


def test_theme_stack():
    theme = Theme({"warning": "red"})
    stack = ThemeStack(theme)
    assert stack.get("warning") == Style.parse("red")
    new_theme = Theme({"warning": "bold yellow"})
    stack.push_theme(new_theme)
    assert stack.get("warning") == Style.parse("bold yellow")
    stack.pop_theme()
    assert stack.get("warning") == Style.parse("red")
    with pytest.raises(ThemeStackError):
        stack.pop_theme()


# Tests for new JSON/YAML import/export functionality


def test_to_dict():
    theme = Theme({"warning": "red", "error": "bold red"})
    theme_dict = theme.to_dict()
    assert "warning" in theme_dict
    assert "error" in theme_dict
    assert theme_dict["warning"] == "red"
    assert theme_dict["error"] == "bold red"


def test_to_json():
    theme = Theme({"warning": "red", "error": "bold red"})
    json_str = theme.to_json()
    data = json.loads(json_str)
    assert data["warning"] == "red"
    assert data["error"] == "bold red"


def test_to_yaml():
    theme = Theme({"warning": "red", "info": "blue"})
    yaml_str = theme.to_yaml()
    assert "warning: red" in yaml_str
    assert "info: blue" in yaml_str


def test_from_dict():
    data = {"warning": "red", "error": "bold red"}
    theme = Theme.from_dict(data)
    assert theme.styles["warning"] == Style.parse("red")
    assert theme.styles["error"] == Style.parse("bold red")


def test_from_dict_with_base_theme():
    base_theme = Theme({"warning": "yellow", "info": "blue"})
    data = {"warning": "red"}  # Override warning
    theme = Theme.from_dict(data, base_theme=base_theme)
    # Should inherit from base_theme
    assert theme.styles["warning"] == Style.parse("red")  # Overridden
    assert theme.styles["info"] == Style.parse("blue")  # Inherited


def test_from_json():
    json_str = '{"warning": "red", "error": "bold red"}'
    theme = Theme.from_json(json_str)
    assert theme.styles["warning"] == Style.parse("red")
    assert theme.styles["error"] == Style.parse("bold red")


def test_from_yaml():
    yaml_str = "warning: red\nerror: bold red\n"
    theme = Theme.from_yaml(yaml_str)
    assert theme.styles["warning"] == Style.parse("red")
    assert theme.styles["error"] == Style.parse("bold red")


def test_read_json():
    theme = Theme({"warning": "red", "error": "bold red"})
    with tempfile.TemporaryDirectory() as tmpdir:
        filename = os.path.join(tmpdir, "theme.json")
        with open(filename, "w") as f:
            f.write(theme.to_json())
        loaded_theme = Theme.read_json(filename)
        assert loaded_theme.to_dict() == theme.to_dict()


def test_read_yaml():
    theme = Theme({"warning": "red", "error": "bold red"})
    with tempfile.TemporaryDirectory() as tmpdir:
        filename = os.path.join(tmpdir, "theme.yaml")
        with open(filename, "w") as f:
            f.write(theme.to_yaml())
        loaded_theme = Theme.read_yaml(filename)
        assert loaded_theme.styles["warning"] == Style.parse("red")
        assert loaded_theme.styles["error"] == Style.parse("bold red")


def test_extend():
    base_theme = Theme({"warning": "yellow", "info": "blue"})
    extended = base_theme.extend({"warning": "red", "error": "bold red"})
    # Original theme should be unchanged
    assert base_theme.styles["warning"] == Style.parse("yellow")
    # Extended theme should have overrides and additions
    assert extended.styles["warning"] == Style.parse("red")
    assert extended.styles["info"] == Style.parse("blue")
    assert extended.styles["error"] == Style.parse("bold red")
